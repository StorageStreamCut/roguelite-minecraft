package dev.lastcitadel.client.combat;

import com.mojang.math.Axis;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Court;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.FogRenderer.FogMode;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.world.level.material.FogType;
import net.neoforged.neoforge.client.event.RegisterKeyMappingsEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderGuiEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import static dev.lastcitadel.api.Contract.*;

/** Cosmetic only. Nothing here participates in targeting, collisions or station ownership. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class CourtRenderer {
    private static final Residents RESIDENTS = new Residents();
    private static BlockPos origin;
    private static boolean trophy;

    @EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
    public static final class Bindings {
        @SubscribeEvent public static void register(RegisterKeyMappingsEvent event) {
            event.register(Residents.TALK);
        }
    }

    private static final Map<String, ModelPart> MODELS = new HashMap<>();

    private static boolean lobby(Minecraft mc) {
        var v = ClientBridge.current().orElse(null);
        return mc.level != null && mc.player != null && id("arena").equals(mc.level.dimension().location())
                && v != null && v.run().phase().lobby() && NONE.equals(v.run().runId())
                && !NONE.equals(v.party().partyId());
    }

    @SubscribeEvent public static void locate(ClientTickEvent.Post event) {
        var mc = Minecraft.getInstance();
        if (!lobby(mc)) {
            origin = null;
            trophy = false;
        } else {
            var view = ClientBridge.current().orElseThrow();
            if (view.panel() == Panel.RELICS && view.result() == Result.OK) trophy = Court.trophy(view.options());
            if (mc.player.tickCount % (origin == null ? 5 : 40) == 0) {
                var seen = new HashSet<BlockPos>();
                for (var hit : mc.level.getEntitiesOfClass(Interaction.class, mc.player.getBoundingBox().inflate(52)))
                    seen.add(hit.blockPosition());
                origin = Court.locate(seen).orElse(null);
            }
        }
        RESIDENTS.tick(mc, origin);
    }

    @SubscribeEvent public static void mist(ViewportEvent.RenderFog event) {
        if (origin == null || !lobby(Minecraft.getInstance()) || event.getType() != FogType.NONE
                || event.getMode() != FogMode.FOG_TERRAIN || event.getFarPlaneDistance() < 30) return;
        event.setNearPlaneDistance(Math.min(event.getNearPlaneDistance(), 14));
        event.setFarPlaneDistance(Math.min(event.getFarPlaneDistance(), 56));
        event.setCanceled(true);
    }

    @SubscribeEvent public static void twilight(ViewportEvent.ComputeFogColor event) {
        if (origin == null || !lobby(Minecraft.getInstance())
                || event.getCamera().getFluidInCamera() != FogType.NONE) return;
        event.setRed(.12f + event.getRed() * .42f);
        event.setGreen(.10f + event.getGreen() * .42f);
        event.setBlue(.22f + event.getBlue() * .42f);
    }

    @SubscribeEvent public static void hint(RenderGuiEvent.Post event) {
        var mc = Minecraft.getInstance();
        if (mc.screen != null || mc.options.hideGui) return;
        if (mc.level != null && id("tidewatch").equals(mc.level.dimension().location())) {
            dev.lastcitadel.client.combat.tavern.PatronFocus.draw(mc, event.getGuiGraphics());
            return;
        }
        if (origin == null || !lobby(mc)) return;
        RESIDENTS.dialogue(mc, event.getGuiGraphics(), trophy);
        if (!(mc.hitResult instanceof BlockHitResult hit) || hit.getType() != HitResult.Type.BLOCK
                || mc.player.isSpectator() || !mc.player.getMainHandItem().isEmpty()
                || hit.getDirection() != Direction.EAST
                || !Court.TARGETS.contains(hit.getBlockPos().subtract(origin))
                || !mc.level.getBlockState(hit.getBlockPos()).is(Blocks.TARGET)) return;
        var key = mc.options.keyUse.getTranslatedKeyMessage();
        var label = Component.literal("Манекен  ·  ").append(key).append(" — проверить меткость");
        var gui = event.getGuiGraphics();
        int x = gui.guiWidth() / 2;
        int half = mc.font.width(label) / 2 + 8;
        gui.fill(x - half, 10, x + half, 29, 0xd8121023);
        gui.fill(x - half, 28, x + half, 29, 0xffb99252);
        gui.drawCenteredString(mc.font, label, x, 15, 0xffffdc94);
    }

    @SubscribeEvent public static void render(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        var mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null || !id("arena").equals(mc.level.dimension().location())) return;
        var view = ClientBridge.current().orElse(null);
        if (view == null) return;
        // A removes all old stations before opening route gates. Draw only the local, reachable cluster.
        if (view.run().phase() == Phase.ROUTE_SELECTION && !NONE.equals(view.run().runId())) {
            for (var gate : mc.level.getEntitiesOfClass(Interaction.class,mc.player.getBoundingBox().inflate(24)))
                portal(event,mc,gate.position());
            return;
        }
        if (origin == null || !lobby(mc)) return;
        var start = Court.marker(dev.lastcitadel.api.WorldContentManifest.MarkerType.PORTAL);
        portal(event,mc,Vec3.atBottomCenterOf(origin.offset(start)));
        long tick = mc.level.getGameTime();
        float partial = event.getPartialTick().getGameTimeDeltaPartialTick(false);
        for (var m : Court.PEOPLE) {
            Vec3 feet = Court.feet(m, tick, partial).add(Vec3.atLowerCornerOf(origin));
            if (!mc.level.isLoaded(BlockPos.containing(feet))
                    || !event.getFrustum().isVisible(new AABB(feet, feet.add(0, 2.4, 0)).inflate(.95))) continue;
            String name = m.tag().startsWith("guard_") ? "guard" : m.tag();
            var model = MODELS.computeIfAbsent(name, n -> RetinueRenderer.mesh(n).bakeRoot());
            float yaw = Residents.pose(model, m.tag(), tick, partial);
            draw(event, name, feet.add(0, 1.5, 0), yaw, LevelRenderer.getLightColor(mc.level, BlockPos.containing(feet).above()));
        }
        if (trophy) {
            var pos = origin.offset(Court.TROPHY);
            if (mc.level.isLoaded(pos) && mc.level.getBlockState(pos.below()).is(Blocks.RAW_GOLD_BLOCK)
                    && mc.level.isEmptyBlock(pos) && event.getFrustum().isVisible(new AABB(pos).inflate(.5))) {
                draw(event, "circlet", Vec3.atCenterOf(pos), ((tick % 180) + partial) * 2, 0xf000f0);
            }
        }
        for (var target : Court.TARGETS) {
            var pos = origin.offset(target);
            if (!mc.level.isLoaded(pos) || !mc.level.getBlockState(pos).is(Blocks.TARGET)
                    || !event.getFrustum().isVisible(new AABB(pos).inflate(1.25))) continue;
            draw(event, "dummy", Vec3.atCenterOf(pos), -90, LevelRenderer.getLightColor(mc.level, pos.east()));
        }
    }

    private static void portal(RenderLevelStageEvent event, Minecraft mc, Vec3 point) {
        if (!event.getFrustum().isVisible(new AABB(point,point.add(0,2,0)).inflate(.8))) return;
        var model = MODELS.computeIfAbsent("waygate",n -> RetinueRenderer.mesh(n).bakeRoot());
        float age = (mc.level.getGameTime()%3600) + event.getPartialTick().getGameTimeDeltaPartialTick(false);
        var star = model.getChild("star");
        star.zRot = age * .035f;
        star.y = 11 + (float)Math.sin(age*.12);
        draw(event,"waygate",point.add(0,1.5,0),-event.getCamera().getYRot(),0xf000f0);
    }

    private static void draw(RenderLevelStageEvent event, String name, Vec3 point, float yaw, int light) {
        var model = MODELS.computeIfAbsent(name, n -> RetinueRenderer.mesh(n).bakeRoot());
        var type = RenderType.entityCutoutNoCull(id("textures/entity/" + name + ".png"));
        var buffer = Minecraft.getInstance().renderBuffers().bufferSource();
        var stack = event.getPoseStack();
        var relative = point.subtract(event.getCamera().getPosition());
        stack.pushPose();
        stack.translate(relative.x, relative.y, relative.z);
        stack.mulPose(Axis.YP.rotationDegrees(yaw));
        stack.scale(1, -1, 1);
        model.render(stack, buffer.getBuffer(type), light, OverlayTexture.NO_OVERLAY);
        stack.popPose();
    }
}
