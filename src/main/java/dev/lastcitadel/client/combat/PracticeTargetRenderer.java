package dev.lastcitadel.client.combat;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.lastcitadel.gameplay.PracticeTarget;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.inventory.InventoryMenu;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import org.joml.Matrix4f;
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
        var top = target.position().add(0, 2.04, 0);
        double distance = eye.distanceTo(top);
        if (distance > 16) return;
        var hit = mc.level.clip(new ClipContext(eye, top, ClipContext.Block.COLLIDER,
                ClipContext.Fluid.NONE, mc.player));
        if (hit.getType() != HitResult.Type.MISS && !hit.getBlockPos().equals(target.blockPosition().above())) return;
        String[] rows = target.board().split("\\n", 4);
        if (rows.length != 4) return;
        var font = getFont();
        float half = 0;
        for (String line : rows) half = Math.max(half, font.width(line) / 2f + 6);
        float unit = Math.clamp((float)distance * .00305f, .006f, .031f);
        stack.pushPose();
        stack.translate(0, 2.06, 0);
        stack.mulPose(entityRenderDispatcher.cameraOrientation());
        stack.scale(unit, -unit, unit);
        var mat = stack.last().pose();
        var bg = buffers.getBuffer(RenderType.textBackground());
        rect(bg, mat, -half, -53, half, -1, 0xe5101a21);
        rect(bg, mat, -half, -53, -half + 1.5f, -1, 0xffd5aa62);
        int[] inks = {0xffffd794, 0xfffbf4e3, 0xffa5e5e3, 0xffcfdaec};
        for (int i = 0; i < rows.length; i++) {
            font.drawInBatch(rows[i], -font.width(rows[i]) / 2f, -49 + i * 12, inks[i], false,
                    mat, buffers, Font.DisplayMode.NORMAL, 0, LightTexture.FULL_BRIGHT);
        }
        stack.popPose();
    }

    private static void rect(VertexConsumer b, Matrix4f mat, float x0, float y0, float x1, float y1, int color) {
        b.addVertex(mat, x0, y0, -.2f).setColor(color).setLight(LightTexture.FULL_BRIGHT);
        b.addVertex(mat, x0, y1, -.2f).setColor(color).setLight(LightTexture.FULL_BRIGHT);
        b.addVertex(mat, x1, y1, -.2f).setColor(color).setLight(LightTexture.FULL_BRIGHT);
        b.addVertex(mat, x1, y0, -.2f).setColor(color).setLight(LightTexture.FULL_BRIGHT);
    }
}
