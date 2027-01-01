package dev.lastcitadel.client.combat;

import com.mojang.blaze3d.systems.RenderSystem;
import java.nio.ByteBuffer;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import org.lwjgl.BufferUtils;
import static org.lwjgl.opengl.GL32C.*;

/**
 * Pick a light or dark foreground independently at each HUD label. Sample a small copy of the
 * world before drawing the overlay. A fence lets us keep the previous colours on a busy GPU.
 */
final class HudContrast implements AutoCloseable {
    private static final int W = 320, H = 180;
    private final ByteBuffer pixels = BufferUtils.createByteBuffer(W * H * 4);
    private int frame, color, buffer;
    private long fence, next;
    private boolean ready;

    void sample() {
        RenderSystem.assertOnRenderThread();
        long now = Util.getMillis();
        if (fence == 0 && now < next) return;
        int previous = glGetInteger(GL_PIXEL_PACK_BUFFER_BINDING);
        try {
            if (fence != 0) {
                int status = glClientWaitSync(fence, 0, 0);
                if (status == GL_TIMEOUT_EXPIRED) return;
                glDeleteSync(fence);
                fence = 0;
                if (status != GL_WAIT_FAILED) {
                    glBindBuffer(GL_PIXEL_PACK_BUFFER, buffer);
                    glGetBufferSubData(GL_PIXEL_PACK_BUFFER, 0, pixels);
                    ready = true;
                }
            }
            if (now < next) return;
            next = now + 50;
            int draw = glGetInteger(GL_DRAW_FRAMEBUFFER_BINDING);
            int read = glGetInteger(GL_READ_FRAMEBUFFER_BINDING);
            try {
                if (frame == 0) init();
                var window = Minecraft.getInstance().getWindow();
                glBindFramebuffer(GL_READ_FRAMEBUFFER, draw);
                glBindFramebuffer(GL_DRAW_FRAMEBUFFER, frame);
                glBlitFramebuffer(0, 0, window.getWidth(), window.getHeight(), 0, H, W, 0,
                        GL_COLOR_BUFFER_BIT, GL_LINEAR);
                glBindFramebuffer(GL_READ_FRAMEBUFFER, frame);
                glBindBuffer(GL_PIXEL_PACK_BUFFER, buffer);
                readPixels();
                fence = glFenceSync(GL_SYNC_GPU_COMMANDS_COMPLETE, 0);
            } finally {
                glBindFramebuffer(GL_READ_FRAMEBUFFER, read);
                glBindFramebuffer(GL_DRAW_FRAMEBUFFER, draw);
            }
        } finally {
            glBindBuffer(GL_PIXEL_PACK_BUFFER, previous);
        }
    }

    private void readPixels() {
        // Other renderers may pack a subregion into a larger texture. Our PBO holds exactly W×H.
        // Each RGBA row is already a multiple of all supported GL_PACK_ALIGNMENT values.
        int rowLength = glGetInteger(GL_PACK_ROW_LENGTH);
        int skipRows = glGetInteger(GL_PACK_SKIP_ROWS);
        int skipPixels = glGetInteger(GL_PACK_SKIP_PIXELS);
        try {
            if (rowLength != 0) glPixelStorei(GL_PACK_ROW_LENGTH, 0);
            if (skipRows != 0) glPixelStorei(GL_PACK_SKIP_ROWS, 0);
            if (skipPixels != 0) glPixelStorei(GL_PACK_SKIP_PIXELS, 0);
            glReadPixels(0, 0, W, H, GL_RGBA, GL_UNSIGNED_BYTE, 0L);
        } finally {
            if (rowLength != 0) glPixelStorei(GL_PACK_ROW_LENGTH, rowLength);
            if (skipRows != 0) glPixelStorei(GL_PACK_SKIP_ROWS, skipRows);
            if (skipPixels != 0) glPixelStorei(GL_PACK_SKIP_PIXELS, skipPixels);
        }
    }

    private void init() {
        int previous = glGetInteger(GL_RENDERBUFFER_BINDING);
        frame = glGenFramebuffers();
        color = glGenRenderbuffers();
        glBindRenderbuffer(GL_RENDERBUFFER, color);
        glRenderbufferStorage(GL_RENDERBUFFER, GL_RGBA8, W, H);
        glBindRenderbuffer(GL_RENDERBUFFER, previous);
        glBindFramebuffer(GL_DRAW_FRAMEBUFFER, frame);
        glFramebufferRenderbuffer(GL_DRAW_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, color);
        buffer = glGenBuffers();
        glBindBuffer(GL_PIXEL_PACK_BUFFER, buffer);
        glBufferData(GL_PIXEL_PACK_BUFFER, pixels.capacity(), GL_STREAM_READ);
    }

    int luma(int x, int y, int width, int height, int span) {
        if (!ready) return 0;
        int row = y * H / height;
        int start = Math.max(0, (x - span / 2) * W / width);
        int end = Math.min(W - 1, (x + (span - 1) / 2) * W / width);
        int luma = 0, count = 0;
        for (int j = Math.max(0, row - 1); j <= Math.min(row + 1, H - 1); j++) {
            for (int i = start; i <= end; i++) {
                int p = (j * W + i) * 4;
                luma += 3 * (pixels.get(p) & 255) + 6 * (pixels.get(p + 1) & 255) + (pixels.get(p + 2) & 255);
                count++;
            }
        }
        return count == 0 ? 0 : luma / (10 * count);
    }

    @Override public void close() {
        if (frame == 0) return;
        if (fence != 0) glDeleteSync(fence);
        glDeleteBuffers(buffer);
        glDeleteRenderbuffers(color);
        glDeleteFramebuffers(frame);
        frame = 0;
        fence = next = 0;
        ready = false;
    }
}
