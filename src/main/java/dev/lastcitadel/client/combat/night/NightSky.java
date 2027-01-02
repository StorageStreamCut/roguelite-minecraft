package dev.lastcitadel.client.combat.night;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;

import static dev.lastcitadel.api.Contract.id;

/** Fixed bearings in the world. The sky has no parallax, clip-space overlay or depth writes. */
final class NightSky {
    private static final ResourceLocation IMAGE = id("textures/environment/tide_night.png");
    private static final int COLUMNS = 96, ROWS = 27;
    private static final Point[] DOME = dome();

    private NightSky() {}

    private record Point(float x, float y, float z, float u, float v) {}

    private static Point[] dome() {
        var grid = new Point[(COLUMNS + 1) * (ROWS + 1)];
        for (int j = 0; j <= ROWS; j++) {
            double v = (double) j / ROWS;
            double altitude = Math.toRadians(90 - 101.25 * v);
            double radius = Math.cos(altitude) * 32;
            for (int i = 0; i <= COLUMNS; i++) {
                double u = (double) i / COLUMNS;
                double longitude = (u - .5) * 2 * Math.PI;
                grid[j * (COLUMNS + 1) + i] = new Point((float) (Math.sin(longitude) * radius),
                        (float) (Math.sin(altitude) * 32), (float) (-Math.cos(longitude) * radius),
                        (float) u, (float) v);
            }
        }
        return grid;
    }

    static void draw(Matrix4f view) {
        var previous = RenderSystem.getShader();
        int texture = RenderSystem.getShaderTexture(0);
        RenderSystem.depthMask(false);
        try {
            RenderSystem.setShader(GameRenderer::getPositionTexShader);
            RenderSystem.setShaderTexture(0, IMAGE);
            var buffer = Tesselator.getInstance().begin(VertexFormat.Mode.TRIANGLE_STRIP, DefaultVertexFormat.POSITION_TEX);
            for (int j = 0; j < ROWS; j++) {
                for (int i = 0; i <= COLUMNS; i++) {
                    int k = j * (COLUMNS + 1) + i;
                    Point a = DOME[k], b = DOME[k + COLUMNS + 1];
                    if (i == 0) buffer.addVertex(view, b.x, b.y, b.z).setUv(b.u, b.v);
                    buffer.addVertex(view, b.x, b.y, b.z).setUv(b.u, b.v);
                    buffer.addVertex(view, a.x, a.y, a.z).setUv(a.u, a.v);
                    if (i == COLUMNS) buffer.addVertex(view, a.x, a.y, a.z).setUv(a.u, a.v);
                }
            }
            BufferUploader.drawWithShader(buffer.buildOrThrow());
        } finally {
            RenderSystem.setShaderTexture(0, texture);
            RenderSystem.setShader(() -> previous);
            RenderSystem.depthMask(true);
        }
    }
}
