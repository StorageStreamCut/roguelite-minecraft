package dev.lastcitadel.client.combat;

import com.mojang.math.Axis;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Court;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.LevelRenderer;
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
    private static BlockPos origin;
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
            return;
        }
        if (mc.player.tickCount % (origin == null ? 5 : 40) != 0) return;
        var seen = new HashSet<BlockPos>();
        for (var hit : mc.level.getEntitiesOfClass(Interaction.class, mc.player.getBoundingBox().inflate(52)))
            seen.add(hit.blockPosition());
        origin = Court.locate(seen).orElse(null);
    }

    @SubscribeEvent public static void hint(RenderGuiEvent.Post event) {
        var mc = Minecraft.getInstance();
        if (origin == null || !lobby(mc) || mc.screen != null || mc.options.hideGui
                || !(mc.hitResult instanceof BlockHitResult hit) || hit.getType() != HitResult.Type.BLOCK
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
        if (origin == null || event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        var mc = Minecraft.getInstance();
        if (!lobby(mc)) return;
        for (var target : Court.TARGETS) {
            var pos = origin.offset(target);
            if (!mc.level.isLoaded(pos) || !mc.level.getBlockState(pos).is(Blocks.TARGET)
                    || !event.getFrustum().isVisible(new AABB(pos).inflate(1.25))) continue;
            draw(event, "dummy", Vec3.atCenterOf(pos), -90, LevelRenderer.getLightColor(mc.level, pos.east()));
        }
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
