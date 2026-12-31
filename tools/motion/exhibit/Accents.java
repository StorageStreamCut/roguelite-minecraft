package dev.lastcitadel.exhibit;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.lastcitadel.client.animation.ClassFigure;
import java.util.ArrayDeque;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Film-only contact cues. They follow actual animated attachment points and never emit game events. */
final class Accents {
    private static final int SUN = 0xffc15a, ARCANE = 0xb682ff;
    private static final double TAU = Math.PI * 2;
    private static final ArrayDeque<Vector3f[]> trail = new ArrayDeque<>();
    private final Matrix4f matrix;
    private final VertexConsumer out;

    private Accents(PoseStack stack, MultiBufferSource buffers) {
        matrix = stack.last().pose();
        out = buffers.getBuffer(RenderType.lightning());
    }

    private static Vector3f anchor(ClassFigure figure, String name, float x, float y, float z) {
        PoseStack local = new PoseStack();
        figure.toBone(local, name);
        return local.last().pose().transformPosition(new Vector3f(x, y, z).div(16));
    }

    private void vertex(Vector3f v, int color, float a) {
        out.addVertex(matrix, v.x, v.y, v.z).setColor(color | (Math.round(255 * a) << 24));
    }

    private void quad(Vector3f a, Vector3f b, Vector3f c, Vector3f d, int rgb, float alpha) {
        vertex(a, rgb, alpha); vertex(b, rgb, alpha); vertex(c, rgb, alpha); vertex(d, rgb, alpha);
        vertex(d, rgb, alpha); vertex(c, rgb, alpha); vertex(b, rgb, alpha); vertex(a, rgb, alpha);
    }

    private void star(Vector3f p, float r, int color) {
        if (r <= .001f) return;
        var top = new Vector3f(p).add(0, r * 1.75f, 0);
        var base = new Vector3f(p).sub(0, r * 1.75f, 0);
        quad(top, new Vector3f(p).add(r, 0, 0), base, new Vector3f(p).sub(r, 0, 0), color, .86f);
        quad(top, new Vector3f(p).add(0, 0, r), base, new Vector3f(p).sub(0, 0, r), color, .82f);
    }

    private static Vector3f offset(Vector3f p, double a, double radius, double y) {
        return new Vector3f(p).add((float) (Math.sin(a) * radius), (float) y, (float) (Math.cos(a) * radius));
    }

    private void sparks(Vector3f origin, double pulse, int color) {
        if (pulse <= 0 || pulse >= 1) return;
        for (int i = 0; i < 17; i++) {
            double dist = pulse * (.38 + .062 * (i % 7));
            var pos = offset(origin, i * 2.4, dist, pulse * (1.21 - (i % 5) * .27) - pulse * pulse * .83);
            star(pos, (float) ((1 - pulse) * (.022 + .008 * (i % 3))), color);
        }
    }

    private void gather(Vector3f origin, double f, int color) {
        if (f <= 0 || f >= 1) return;
        double radius = .045 + .4 * (1 - f);
        for (int i = 0; i < 13; i++) {
            double a = TAU * f + i * 2.4;
            var point = offset(origin, a, radius, Math.sin(2 * a + i) * radius * .66);
            star(point, (float) (Math.sin(Math.PI * f) * (.015 + .009 * (i % 3))), color);
        }
    }

    private void blessing(double f) {
        if (f < 0 || f >= 1) return;
        double glow = Math.sin(Math.PI * f), r = .55 + .88 * Study.rise(f, 0, .61);
        Vector3f floor = new Vector3f(0, .013f, 0);
        for (int i = 0; i < 72; i++) {
            double a = TAU * i / 72 + f * .73;
            double b = a + TAU / 72;
            quad(offset(floor, a, r, 0), offset(floor, b, r, 0),
                    offset(floor, b, r - .039, 0), offset(floor, a, r - .039, 0), SUN, (float) (.87 * glow));
            if (i % 6 == 0) {
                quad(offset(floor, a, r - .04, 0), offset(floor, a + .055, r - .19, 0),
                        offset(floor, a, r - .29, 0), offset(floor, a - .055, r - .19, 0), SUN, (float) (.71 * glow));
            }
        }
        for (int i = 0; i < 28; i++) {
            double u = (f + .137 * i) % 1;
            var p = offset(floor, 2.4 * i + .66 * f, r * (.78 + .09 * (i % 3)), 2.97 * u);
            star(p, (float) (.029 * glow * Math.sin(Math.PI * u)), SUN);
        }
    }

    private void blade(ClassFigure figure, boolean heavy, double t) {
        double f = heavy ? (t - .52) / .20 : (t - .37) / .36;
        if (f < 0 || f >= 1) {
            trail.clear();
            return;
        }
        var near = anchor(figure, "sword_shield", 0, 19, 0);
        var edge = anchor(figure, "sword_shield", 0, 37, 0);
        trail.addFirst(new Vector3f[]{near, edge});
        if (trail.size() > 5) trail.removeLast();
        Vector3f[] last = null;
        float alpha = (float) (.25 * Math.sin(Math.PI * f));
        for (var pair : trail) {
            if (last != null) {
                quad(last[0], last[1], pair[1], pair[0], 0xc3ddeb, alpha);
                alpha *= .62f;
            }
            last = pair;
        }
    }

    static void draw(ClassFigure figure, PoseStack stack, MultiBufferSource.BufferSource buffers, Study.Frame shot) {
        double t = shot.phase();
        if (t <= 0 || t > 1) return;
        Accents a = new Accents(stack, buffers);
        switch (shot.action()) {
            case "sweep", "cleave" -> a.blade(figure, shot.action().equals("cleave"), t);
            case "guard" -> a.sparks(anchor(figure, "shield", 0, 2, -6.5f), (t - .39) / .23, SUN);
            case "staff" -> a.gather(anchor(figure, "staff", 0, 26, 0), (t - .25) / .32, ARCANE);
            case "cast", "invoke" -> {
                boolean mage = shot.action().equals("cast");
                int tint = mage ? ARCANE : SUN;
                var origin = anchor(figure, "palm_l", 0, -2.6f, -1.7f);
                double release = mage ? .65 : .59;
                a.gather(origin, (t - .15) / (release - .15), tint);
                a.sparks(origin, (t - release) / .22, tint);
            }
            case "blessing" -> a.blessing((t - .29) / .69);
        }
        buffers.endBatch(RenderType.lightning());
    }
}
