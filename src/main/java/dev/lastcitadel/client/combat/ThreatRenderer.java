package dev.lastcitadel.client.combat;

import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.lastcitadel.gameplay.Bestiary.Affix;
import dev.lastcitadel.gameplay.Revenant;
import dev.lastcitadel.gameplay.Threat;
import dev.lastcitadel.gameplay.SpellMark;
import dev.lastcitadel.gameplay.Landmark;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;
import static dev.lastcitadel.api.Contract.*;

/** World-space tells remain readable with particles disabled and the caster off screen. */
@EventBusSubscriber(modid=MOD_ID, value=Dist.CLIENT)
public final class ThreatRenderer {
    private ThreatRenderer() {}

    @SubscribeEvent public static void render(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        var mc = Minecraft.getInstance();
        if (mc.level == null || !id("arena").equals(mc.level.dimension().location())) return;
        var camera = event.getCamera().getPosition();
        var buffers = mc.renderBuffers().bufferSource();
        var type = RenderType.debugQuads();
        VertexConsumer out = null;
        long tick = mc.level.getGameTime();
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(false);
        for (var entity : mc.level.entitiesForRendering()) {
            if (entity instanceof Landmark gate && gate.form() == Landmark.Form.BREACH
                    && (gate.state()==Landmark.WAVE_GATE || gate.state()==Landmark.SUMMONING)
                    && gate.distanceToSqr(camera) <= 48*48) {
                if (out == null) out = buffers.getBuffer(type);
                SpellRenderer.summon(out,event.getPoseStack().last().pose(),gate.position().subtract(camera),
                        gate.tickCount+partial);
                continue;
            }
            if (entity instanceof SpellMark mark && mark.isAlive() && mark.distanceToSqr(camera) <= 48*48) {
                if (out == null) out = buffers.getBuffer(type);
                SpellRenderer.draw(out, event.getPoseStack().last().pose(), mark.position().subtract(camera),
                        mark.kind(), mark.radius(), mark.progress(tick, partial),mark.pulse(tick,partial));
                continue;
            }
            if (!(entity instanceof Revenant mob) || !mob.isAlive()
                    || mob.distanceToSqr(camera) > 48*48) continue;
            boolean marked = mc.player != null && mob.markedFor(mc.player.getUUID(), tick);
            boolean controlled = mob.controlled(tick);
            boolean guarding = !controlled && mob.guard() == Revenant.Guard.RAISED && !mob.windingUp();
            if (!mob.windingUp() && mob.affix() == Affix.NONE && !marked && !guarding && !controlled) continue;
            if (out == null) out = buffers.getBuffer(type);
            if (guarding) {
                var look = mob.getLookAngle();
                new Ground(out,event.getPoseStack().last().pose(),camera,0)
                        .shield(mob.getPosition(partial),Math.atan2(look.z,look.x));
            }
            if (mob.affix() != Affix.NONE || marked || controlled) {
                var stack = event.getPoseStack();
                var at = mob.getPosition(partial).subtract(camera);
                stack.pushPose();
                stack.translate(at.x, at.y, at.z);
                EliteAura.draw(out, stack, event.getCamera().rotation(), mob.affix(), mob.tickCount + partial);
                if (marked || controlled) {
                    stack.translate(0, mob.getBbHeight() + .82, 0);
                    stack.mulPose(event.getCamera().rotation());
                    stack.scale(.058f, .058f, .058f);
                    if (controlled) {
                        if (marked) stack.translate(-5,0,0);
                        EliteAura.control(out,stack.last().pose(),mob.frostControl());
                        if (marked) stack.translate(10,0,0);
                    }
                    if (marked) EliteAura.order(out,stack.last().pose());
                }
                stack.popPose();
            }
            if (!mob.windingUp()) continue;
            var area = mob.threat();
            draw(out,event.getPoseStack().last().pose(),camera,area,area.progress(tick,partial));
        }
        if (out != null) buffers.endBatch(type);
    }

    static void draw(VertexConsumer out,Matrix4f pose,Vec3 eye,Threat area,float progress) {
        var canvas = new Ground(out,pose,eye,progress);
        switch (area.shape()) {
            case CIRCLES -> {
                for (var pos : area.points()) canvas.arc(pos, 0, Math.PI, area.radius());
            }
            case SWEEP -> {
                var dir = area.points().getLast();
                canvas.arc(area.points().getFirst(), Math.atan2(dir.z, dir.x), Math.acos(area.cosine()), area.radius());
            }
            case CHARGE -> canvas.lane(area.points().getFirst(),area.points().getLast(),area.radius());
        }
    }

    private record Ground(VertexConsumer out, Matrix4f pose, Vec3 eye, float progress) {
        private int rim() { return progress > .8f ? 0xffffe8a9 : 0xe6ff714d; }
        private int fill() { return (42 + (int)(progress*48)) << 24 | 0xe11b46; }

        private void vertex(Vec3 point, int color) {
            out.addVertex(pose, (float)(point.x-eye.x), (float)(point.y-eye.y+.045), (float)(point.z-eye.z))
                    .setColor(color);
        }

        private void quad(Vec3 a, Vec3 b, Vec3 c, Vec3 d, int color) {
            vertex(a,color); vertex(b,color); vertex(c,color); vertex(d,color);
        }

        // A narrow blue rim leaves the floor visible. Unlike the red sectors it never fills.
        private void shield(Vec3 at,double heading) {
            double span = Math.acos(Revenant.GUARD_COSINE);
            for (int i=0;i<18;i++) {
                Vec3 a = radial(heading + span*(i/9d-1));
                Vec3 b = radial(heading + span*((i+1)/9d-1));
                double inner = i==0 || i==17 || i==8 || i==9 ? .57 : .69;
                quad(at.add(a.scale(inner)),at.add(b.scale(inner)),at.add(b.scale(.77)),
                        at.add(a.scale(.77)),0xe286dcff);
            }
        }

        private void arc(Vec3 at, double angle, double span, double radius) {
            int steps = (int)Math.ceil(12 * span);
            double inner = radius - Math.min(.09,radius*.14);
            double current = inner * progress;
            Vec3 prev = radial(angle - span);
            for (int i=1; i<=steps; i++) {
                Vec3 next = radial(angle - span + 2*span*i/steps);
                Vec3 a = at.add(prev.scale(inner)), b = at.add(next.scale(inner));
                quad(at,b,a,at,fill());
                quad(a,b,at.add(next.scale(radius)),at.add(prev.scale(radius)),rim());
                // The smaller ring meets the outer boundary at impact.
                quad(at.add(prev.scale(current*.94)),at.add(next.scale(current*.94)),
                        at.add(next.scale(current)),at.add(prev.scale(current)),0xd6ffd092);
                if (span < Math.PI/2 + .001 && (i==1 || i==steps))
                    quad(at,b,a,at,rim());
                prev = next;
            }
        }

        private static Vec3 radial(double angle) { return new Vec3(Math.cos(angle),0,Math.sin(angle)); }

        private void lane(Vec3 from, Vec3 to, double radius) {
            Vec3 line = to.subtract(from).multiply(1,0,1);
            if (line.lengthSqr() < .001) { arc(from,0,Math.PI,radius); return; }
            double heading = Math.atan2(line.z,line.x);
            Vec3 side = radial(heading + Math.PI/2);
            Vec3 edge = side.scale(radius), inner = side.scale(radius-.08);
            quad(from.add(inner),to.add(inner),to.subtract(inner),from.subtract(inner),fill());
            quad(from.add(edge),to.add(edge),to.add(inner),from.add(inner),rim());
            quad(from.subtract(inner),to.subtract(inner),to.subtract(edge),from.subtract(edge),rim());
            Vec3 at = from.lerp(to,progress);
            Vec3 end = at.add(line.normalize().scale(.09));
            quad(at.add(inner),end.add(inner),end.subtract(inner),at.subtract(inner),rim());
            arc(from,heading+Math.PI,Math.PI/2,radius);
            arc(to,heading,Math.PI/2,radius);
        }
    }
}
