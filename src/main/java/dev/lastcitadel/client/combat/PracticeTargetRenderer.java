package dev.lastcitadel.client.combat;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.lastcitadel.gameplay.PracticeTarget;
import net.minecraft.ChatFormatting;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import static dev.lastcitadel.api.Contract.MOD_ID;

/** Only the personal score is drawn here. The solid model and the hall belong to Tidewatch. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class PracticeTargetRenderer extends EntityRenderer<PracticeTarget> {
    @SubscribeEvent public static void register(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(PracticeTarget.TYPE.get(), PracticeTargetRenderer::new);
    }

    private PracticeTargetRenderer(EntityRendererProvider.Context context) { super(context); }

    @Override public ResourceLocation getTextureLocation(PracticeTarget target) {
        return InventoryMenu.BLOCK_ATLAS;
    }

    @Override public void render(PracticeTarget target, float yaw, float partialTick, PoseStack stack,
                                 MultiBufferSource buffers, int packedLight) {
        var mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null || target.board().isEmpty()) return;
        var eye = mc.gameRenderer.getMainCamera().getPosition();
        double distance = eye.distanceTo(target.position().add(0, 2, 0));
        if (distance > 16) return;
        // A small gap at melee range grows to clear the workshop lamps at bow range.
        double height = 2.06 + Math.clamp((distance - 2) * .10, 0, .50);
        var top = target.position().add(0, height, 0);
        var hit = mc.level.clip(new ClipContext(eye, top, ClipContext.Block.COLLIDER,
                ClipContext.Fluid.NONE, mc.player));
        if (hit.getType() != HitResult.Type.MISS && !hit.getBlockPos().equals(target.blockPosition().above())) return;
        String[] rows = target.board().split("\n");
        var font = getFont();
        float unit = Math.clamp((float) distance * .00335f, .005f, .036f);
        stack.pushPose();
        stack.translate(0, height, 0);
        stack.mulPose(entityRenderDispatcher.cameraOrientation());
        stack.scale(unit, -unit, unit);
        // Draw only the glyphs. The last line stays just above the model as the row count changes.
        for (int i = rows.length - 1; i >= 0; i--) {
            int color = i == 0 ? 0xffffdf69 : i == 1 ? 0xffffffff : 0xff9affed;
            float size = i == 0 ? 1.25f : 1f;
            var text = Component.literal(rows[i]);
            if (i < 2) text.withStyle(ChatFormatting.BOLD);
            stack.translate(0, -size * font.lineHeight - 2, 0);
            stack.pushPose();
            stack.scale(size, size, size);
            font.drawInBatch(text, -font.width(text) / 2f, 0, color, false,
                    stack.last().pose(), buffers, Font.DisplayMode.NORMAL, 0, LightTexture.FULL_BRIGHT);
            stack.popPose();
        }
        stack.popPose();
    }
}
