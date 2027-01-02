package dev.lastcitadel.client;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.GameRenderer;
import static org.lwjgl.opengl.GL11.*;

/**
 * Fade a finished menu as a whole. Cutout armour, emissive accessories and opaque text
 * cannot share a shader alpha. Copy the underlay on the GPU only during a transition,
 * draw all layers normally, then blend the underlay back. Never read pixels to the CPU.
 */
final class MenuFade {
    private static int texture = -1, width, height;

    private MenuFade() {}

    static void release() {
        if (texture != -1) TextureUtil.releaseTextureId(texture);
        texture = -1;
    }

    static void capture(GuiGraphics g) {
        g.flush();
        var target = Minecraft.getInstance().getMainRenderTarget();
        int slot = GlStateManager._getActiveTexture();
        RenderSystem.activeTexture(org.lwjgl.opengl.GL13.GL_TEXTURE0);
        int old = RenderSystem.getShaderTexture(0);
        try {
            if (texture == -1 || width != target.viewWidth || height != target.viewHeight) {
                release();
                width = target.viewWidth;
                height = target.viewHeight;
                texture = TextureUtil.generateTextureId();
                // The scene already includes alpha-blended GUI. Copy RGB, not its residual alpha.
                TextureUtil.prepareImage(NativeImage.InternalGlFormat.RGB, texture, width, height);
                GlStateManager._texParameter(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
                GlStateManager._texParameter(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST);
            }
            RenderSystem.bindTexture(texture);
            GlStateManager._glCopyTexSubImage2D(GL_TEXTURE_2D, 0, 0, 0, 0, 0, width, height);
        } finally {
            RenderSystem.bindTexture(old);
            RenderSystem.activeTexture(slot);
        }
    }

    static void blend(GuiGraphics g, float opacity) {
        var shader = RenderSystem.getShader();
        int old = RenderSystem.getShaderTexture(0);
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        try {
            RenderSystem.setShader(GameRenderer::getPositionTexShader);
            RenderSystem.setShaderTexture(0, texture);
            RenderSystem.setShaderColor(1, 1, 1, 1 - opacity);
            var matrix = g.pose().last().pose();
            var mesh = Tesselator.getInstance().begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
            int w = g.guiWidth(), h = g.guiHeight();
            mesh.addVertex(matrix, 0, 0, 0).setUv(0, 1);
            mesh.addVertex(matrix, 0, h, 0).setUv(0, 0);
            mesh.addVertex(matrix, w, h, 0).setUv(1, 0);
            mesh.addVertex(matrix, w, 0, 0).setUv(1, 1);
            BufferUploader.drawWithShader(mesh.buildOrThrow());
        } finally {
            RenderSystem.setShaderTexture(0, old);
            RenderSystem.setShader(() -> shader);
            RenderSystem.setShaderColor(1, 1, 1, 1);
            RenderSystem.disableBlend();
            RenderSystem.depthMask(true);
            RenderSystem.enableDepthTest();
        }
    }
}
