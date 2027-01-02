package dev.lastcitadel.client;

import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Solid, bevelled parts baked once for inspection. No item renderer, world registration or hitbox. */
final class InspectionModel {
    private static final ResourceLocation WHITE = ResourceLocation.withDefaultNamespace("textures/misc/white.png");
    private record Face(Vector3f a, Vector3f b, Vector3f c, Vector3f d, Vector3f normal, int color) {}
    private final List<Face> faces = new ArrayList<>();
    private final Vector3f centre = new Vector3f();
    private final int yaw, pitch, roll;
    private float radius;

    InspectionModel(int yaw, int pitch, int roll) {
        this.yaw = yaw;
        this.pitch = pitch;
        this.roll = roll;
    }

    private void face(Vector3f a, Vector3f b, Vector3f c, Vector3f d, int color) {
        var n = new Vector3f(b).sub(a).cross(new Vector3f(c).sub(a)).normalize();
        if (!n.isFinite()) throw new IllegalArgumentException("Degenerate inspection face");
        faces.add(new Face(a, b, c, d, n, color | 0xff000000));
    }

    void box(float x, float y, float z, float w, float h, float depth, int color) {
        bar(x, y - h / 2, z, x, y + h / 2, z, w, depth, color);
    }

    void bar(float x, float y, float z, float u, float v, float t, float w, float depth, int color) {
        taper(x, y, z, u, v, t, w, depth, w, depth, color);
    }

    /** Join two octagons along the local Y axis. Actual thickness survives a side-on view. */
    void taper(float x, float y, float z, float u, float v, float t,
               float w, float d, float endW, float endD, int color) {
        var axis = new Vector3f(u - x, v - y, t - z).normalize();
        var rot = new Quaternionf().rotationTo(0, 1, 0, axis.x, axis.y, axis.z);
        var a = ring(x, y, z, w, d, rot);
        var b = ring(u, v, t, endW, endD, rot);
        for (int i = 0; i < 8; i++) {
            int j = (i + 1) % 8;
            face(a[i], b[i], b[j], a[j], color);
        }
        for (int i = 1; i < 7; i += 2) {
            face(a[0], a[i], a[i + 1], a[i + 2], color);
            face(b[0], b[i + 2], b[i + 1], b[i], color);
        }
    }

    private static Vector3f[] ring(float x, float y, float z, float w, float depth, Quaternionf rot) {
        float a = w / 2, b = depth / 2, e = Math.min(a, b) * .46f;
        Vector3f[] points = {new Vector3f(a, 0, b - e), new Vector3f(a - e, 0, b),
                new Vector3f(e - a, 0, b), new Vector3f(-a, 0, b - e),
                new Vector3f(-a, 0, e - b), new Vector3f(e - a, 0, -b),
                new Vector3f(a - e, 0, -b), new Vector3f(a, 0, e - b)};
        for (var point : points) point.rotate(rot).add(x, y, z);
        return points;
    }

    void jewel(float x, float y, float z, float w, float h, int color, int light) {
        taper(x, y - h / 2, z, x, y, z, .13f, .13f, w, w * .78f, color);
        taper(x, y, z, x, y + h / 2, z, w, w * .78f, .15f, .15f, light);
    }

    InspectionModel finish() {
        var min = new Vector3f(Float.POSITIVE_INFINITY);
        var max = new Vector3f(Float.NEGATIVE_INFINITY);
        for (var f : faces) {
            min.min(f.a).min(f.b).min(f.c).min(f.d);
            max.max(f.a).max(f.b).max(f.c).max(f.d);
        }
        centre.set(min).lerp(max, .5f);
        for (var f : faces) {
            for (var p : List.of(f.a, f.b, f.c, f.d)) radius = Math.max(radius, p.distance(centre));
        }
        if (!(radius > 0) || !Float.isFinite(radius) || max.z - min.z < 2)
            throw new IllegalArgumentException("Invalid volume");
        return this;
    }

    void draw(CitadelUi ui, int x, int y, int size, float angle) {
        var stack = ui.g.pose();
        ui.g.flush();
        stack.pushPose();
        try {
            stack.translate(x, y, 190);
            float scale = size / (radius * 2);
            stack.scale(scale, -scale, scale);
            stack.mulPose(Axis.ZP.rotationDegrees(roll));
            stack.mulPose(Axis.XP.rotationDegrees(pitch));
            stack.mulPose(Axis.YP.rotationDegrees(yaw + angle));
            stack.translate(-centre.x, -centre.y, -centre.z);
            Lighting.setupForEntityInInventory();
            var out = ui.g.bufferSource().getBuffer(RenderType.entityCutoutNoCull(WHITE));
            var pose = stack.last();
            for (var face : faces) {
                vertex(out, pose, face.a, face);
                vertex(out, pose, face.b, face);
                vertex(out, pose, face.c, face);
                vertex(out, pose, face.d, face);
            }
            ui.g.flush();
        } finally {
            stack.popPose();
            Lighting.setupFor3DItems();
        }
    }

    private static void vertex(VertexConsumer out, com.mojang.blaze3d.vertex.PoseStack.Pose pose, Vector3f p, Face f) {
        out.addVertex(pose.pose(), p.x, p.y, p.z).setColor(f.color).setUv(.5f, .5f)
                .setOverlay(OverlayTexture.NO_OVERLAY).setLight(LightTexture.FULL_BRIGHT)
                .setNormal(pose, f.normal.x, f.normal.y, f.normal.z);
    }
}
