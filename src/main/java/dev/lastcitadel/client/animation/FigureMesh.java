package dev.lastcitadel.client.animation;

import com.google.gson.JsonArray;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Bake the approved per-face atlas islands and rotated cuboids once, outside the render loop. */
final class FigureMesh {
    static final float RAD = (float) Math.PI / 180;
    private static final String[] FACES = {"north", "south", "east", "west", "up", "down"};
    // Outward direction, U, V. Signed indices 1, 2 and 3 denote X, Y and Z.
    private static final int[][] AXES = {
        {-3, 1, -2}, {3, -1, -2}, {1, 3, -2}, {-1, -3, -2}, {2, 1, -3}, {-2, 1, 3}
    };
    private final float[] data;

    private FigureMesh(int boxes) {
        data = new float[boxes * 6 * 4 * 8];
    }

    static Vector3f vector(JsonArray a) {
        return new Vector3f(a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat());
    }

    private static Vector3f axis(int code, Vector3f half) {
        int i = Math.abs(code) - 1;
        return new Vector3f().setComponent(i, Math.signum(code) * half.get(i));
    }

    static FigureMesh bake(JsonArray boxes, JsonArray atlas) {
        FigureMesh mesh = new FigureMesh(boxes.size());
        float width = atlas.get(0).getAsFloat(), height = atlas.get(1).getAsFloat();
        int i = 0;
        for (var entry : boxes) {
            var box = entry.getAsJsonObject();
            var center = vector(box.getAsJsonArray("center"));
            var half = vector(box.getAsJsonArray("size")).mul(.5f);
            var angles = vector(box.getAsJsonArray("rotation")).mul(RAD);
            var rot = new Quaternionf().rotationZYX(angles.z, angles.y, angles.x);
            for (int face = 0; face < FACES.length; face++) {
                var uv = box.getAsJsonObject("uv").getAsJsonArray(FACES[face]);
                var n = axis(AXES[face][0], half);
                var u = axis(AXES[face][1], half);
                var v = axis(AXES[face][2], half);
                var normal = new Vector3f(n).normalize().rotate(rot);
                for (int j = 0; j < 4; j++) {
                    int a = (j == 1 || j == 2) ? 1 : -1;
                    int b = j >= 2 ? 1 : -1;
                    var pt = new Vector3f(n).fma(a, u).fma(b, v).rotate(rot).add(center).div(16);
                    mesh.data[i++] = pt.x;
                    mesh.data[i++] = pt.y;
                    mesh.data[i++] = pt.z;
                    mesh.data[i++] = uv.get(a > 0 ? 2 : 0).getAsFloat() / width;
                    mesh.data[i++] = uv.get(b > 0 ? 3 : 1).getAsFloat() / height;
                    mesh.data[i++] = normal.x;
                    mesh.data[i++] = normal.y;
                    mesh.data[i++] = normal.z;
                }
            }
        }
        return mesh;
    }

    void draw(PoseStack.Pose pose, VertexConsumer out, int light, int overlay, int color) {
        for (int i = 0; i < data.length; i += 8) {
            out.addVertex(pose.pose(), data[i], data[i + 1], data[i + 2]).setColor(color)
                    .setUv(data[i + 3], data[i + 4]).setOverlay(overlay).setLight(light)
                    .setNormal(pose, data[i + 5], data[i + 6], data[i + 7]);
        }
    }
}
