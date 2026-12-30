package dev.lastcitadel.client.combat;

import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.lastcitadel.gameplay.SpellMark;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Matrix4f;
import static dev.lastcitadel.api.Contract.MOD_ID;

/** Friendly fields share the floor pass with enemy tells. Leave the inside clear for overlapping attacks. */
@EventBusSubscriber(modid=MOD_ID, value=Dist.CLIENT)
public final class SpellRenderer {
    private SpellRenderer() {}

    @SubscribeEvent public static void register(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(SpellMark.TYPE.get(), NoopRenderer::new);
    }

    static void draw(VertexConsumer out, Matrix4f pose, Vec3 relative, SpellMark.Kind kind, float radius, float progress) {
        draw(out,pose,relative,kind,radius,progress,0);
    }

    static void draw(VertexConsumer out, Matrix4f pose, Vec3 relative, SpellMark.Kind kind,
                     float radius, float progress, float pulse) {
        if (radius <= 0 || progress >= 1) return;
        int color = switch (kind) {
            case SANCTUARY -> 0xed49fada;
            case METEOR -> 0xfaffdf77;
            case FIRE -> 0xecff963b;
            case RIFT -> 0xedbb8eff;
        };
        var g = new Ground(out, pose, relative, color);
        g.ring(radius, .08, 1);
        if (kind == SpellMark.Kind.METEOR) {
            g.ring(radius * (1-progress), .12, 1);
        } else {
            g.ring(radius * .91, .05, 1-progress);
            // Short outward ripple on each pulse. Reserve the center for enemy warnings.
            if (pulse > 0 && pulse < .55f) {
                double advance = pulse/.55;
                int alpha = (int)(160*(1-advance));
                new Ground(out,pose,relative,(alpha << 24) | (color & 0x00ffffff))
                        .ring(radius*(.42+.45*advance),.065,1);
            }
        }
        // Repeat the motif so it reads from either side or under a crowd.
        for (int i=0; i<4; i++) {
            double angle = i * Math.PI / 2;
            Vec3 axis = radial(angle), side = radial(angle + Math.PI/2);
            Vec3 at = axis.scale(radius * .72);
            double size = Math.min(.36, radius * .14);
            var a = axis.scale(size);
            var b = side.scale(size);
            switch (kind) {
                case SANCTUARY -> {
                    g.line(at.subtract(a),at.add(a),size*.55);
                    g.line(at.subtract(b),at.add(b),size*.55);
                }
                case METEOR, FIRE -> {
                    Vec3 tip = kind == SpellMark.Kind.FIRE ? a : a.reverse();
                    g.line(at.add(tip),at.subtract(tip).add(b),size*.4);
                    g.line(at.add(tip),at.subtract(tip).subtract(b),size*.4);
                    if (kind == SpellMark.Kind.FIRE) g.line(at,at.subtract(a),size*.45);
                }
                case RIFT -> {
                    var middle = at.add(b.scale(.45));
                    g.line(at.subtract(a).subtract(b),middle,size*.4);
                    g.line(middle,at.subtract(b.scale(.45)),size*.4);
                    g.line(at.subtract(b.scale(.45)),at.add(a).add(b),size*.4);
                }
            }
        }
    }

    /** Inward amber chevrons indicate an incoming spawn, not player damage. */
    static void summon(VertexConsumer out, Matrix4f pose, Vec3 relative, float age) {
        var g = new Ground(out,pose,relative,0xffffb552);
        double r = .96 - .36*((age % 16)/16);
        g.ring(.52,.07,1);
        for (int i=0;i<4;i++) {
            var axis = radial(i*Math.PI/2);
            var side = radial((i+1)*Math.PI/2).scale(.18);
            var tip = axis.scale(r);
            var tail = axis.scale(r+.18);
            g.line(tip,tail.add(side),.085);
            g.line(tip,tail.subtract(side),.085);
        }
    }

    private static Vec3 radial(double angle) { return new Vec3(Math.cos(angle),0,Math.sin(angle)); }

    private record Ground(VertexConsumer out, Matrix4f pose, Vec3 offset, int color) {
        void vertex(Vec3 v) {
            out.addVertex(pose, (float)(offset.x+v.x), (float)(offset.y+.065), (float)(offset.z+v.z)).setColor(color);
        }

        void line(Vec3 from, Vec3 to, double width) {
            var side = to.subtract(from).cross(new Vec3(0,1,0)).normalize().scale(width*.5);
            vertex(from.add(side));
            vertex(to.add(side));
            vertex(to.subtract(side));
            vertex(from.subtract(side));
        }

        void ring(double radius, double width, double fraction) {
            double inner = Math.max(0, radius-width);
            Vec3 prev = radial(-Math.PI/2);
            int steps = (int)Math.ceil(48*fraction);
            for (int i=1; i<=steps; i++) {
                Vec3 next = radial(Math.PI * (2*Math.min(i/48d,fraction)-.5));
                vertex(prev.scale(inner));
                vertex(next.scale(inner));
                vertex(next.scale(radius));
                vertex(prev.scale(radius));
                prev = next;
            }
        }
    }
}
