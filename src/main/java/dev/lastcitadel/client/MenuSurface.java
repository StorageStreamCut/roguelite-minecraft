package dev.lastcitadel.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.Util;
import net.minecraft.client.renderer.RenderType;
import org.joml.Matrix4f;

/** Small, batched colour meshes. The live world remains visible through the centre. */
public final class MenuSurface {
    private MenuSurface() {}
    public enum Style { HALL, MAP, PORTAL, FLOATING, CLEAR }

    public static int alpha(int argb, int a) { return argb & 0x00ffffff | (a & 255) << 24; }

    static final class Paint {
        final VertexConsumer out;
        final Matrix4f matrix;

        Paint(CitadelUi ui) {
            out = ui.g.bufferSource().getBuffer(RenderType.gui());
            matrix = ui.g.pose().last().pose();
        }
        void at(float x, float y, int c) { out.addVertex(matrix, x, y, 0).setColor(c); }
        void band(float x1, float y1, float x2, float y2, int a, int b) {
            at(x2, y2, b); at(x2, y1, b); at(x1, y1, a); at(x1, y2, a);
        }
        void gem(float x, float y, float w, float h, int color) {
            at(x + w, y, color); at(x, y - h, color); at(x - w, y, color); at(x, y + h, color);
        }
        void ring(float x, float y, float rx, float ry, float thickness, int inner, int outer) {
            int steps = Math.clamp((int)(rx * 1.5f), 24, 112);
            float a = 1, b = 0;
            float ix = Math.max(0, rx - thickness), iy = Math.max(0, ry - thickness);
            for (int i = 1; i <= steps; i++) {
                double angle = i * (Math.PI * 2 / steps);
                float c = (float)Math.cos(angle), d = (float)Math.sin(angle);
                at(x + c * rx, y + d * ry, outer); at(x + a * rx, y + b * ry, outer);
                at(x + a * ix, y + b * iy, inner); at(x + c * ix, y + d * iy, inner);
                a = c;
                b = d;
            }
        }
        void glow(float x, float y, float w, float h, int c) {
            ring(x, y, w, h, Math.max(w, h), c, alpha(c, 0));
        }
    }

    public static void wash(CitadelUi ui, int x, int y, int w, int h, int left, int right) {
        if (w <= 0 || h <= 0) return;
        if (right == 0) right = alpha(left, 0);
        if (left == 0) left = alpha(right, 0);
        new Paint(ui).band(x, y, x + w, y + h, left, right);
        ui.g.flush();
    }

    public static void diamond(CitadelUi ui, int x, int y, int r, int color) {
        new Paint(ui).gem(x, y, r, r, color);
        ui.g.flush();
    }

    public static void disc(CitadelUi ui, int cx, int cy, int r, int fill, int edge, boolean lit) {
        var p = new Paint(ui);
        if (lit) p.glow(cx, cy, r * 2, r * 2, alpha(edge, 134));
        p.ring(cx, cy, r, r, r, fill, fill);
        p.ring(cx, cy, r, r, lit ? 1.4f : .8f, edge, edge);
        if (lit) {
            p.ring(cx, cy, r + 3, r + 3, .65f, alpha(edge, 175), alpha(edge, 100));
            p.gem(cx, cy - r - 3, 1.7f, 3, edge);
            p.gem(cx, cy + r + 3, 1.7f, 3, edge);
        }
        ui.g.flush();
    }

    static void backdrop(CitadelUi ui, Style style, int centre, float phase) {
        if (style == Style.CLEAR) return;
        if (style == Style.FLOATING) {
            var p = new Paint(ui);
            p.band(-10, -5, 6, ui.height + 5, 0x00091219, 0xf3091219);
            p.band(6, -5, ui.width - 6, ui.height + 5, 0xf3091219, 0xf3101921);
            p.band(ui.width - 6, -5, ui.width + 10, ui.height + 5, 0xf3101921, 0x00101921);
            ui.g.flush();
            return;
        }
        boolean portal = style == Style.PORTAL, map = style == Style.MAP;
        boolean night = ui.theme == UiTheme.NIGHT;
        int w = ui.width, h = ui.height;
        int l = -ui.extraX, r = w + ui.extraX, t = -ui.extraY, b = h + ui.extraY;
        int deep = night ? 0xff050d1c : 0xff0a1013;
        int tint = night ? 0xff112641 : 0xff1a2929;
        var p = new Paint(ui);
        if (!portal) {
            p.band(l, t, r, b, alpha(deep, map ? 247 : 218), alpha(deep, map ? 247 : 218));
            p.glow(centre, 158, map ? 380 : 230, 242, alpha(tint, map ? 216 : 138));
        }
        int gap = Math.round((1 - phase) * 28);
        int start = centre - gap - (portal ? 100 : 55), end = centre + gap + (portal ? 100 : 55);
        int reach = portal ? 82 : 131;
        int shade = alpha(deep, map ? 60 : portal ? 208 : 212);
        int farther = alpha(deep, map ? 0 : portal ? 241 : 250);
        p.band(l, t, start - reach, b, farther, shade);
        p.band(start - reach, t, start, b, shade, alpha(shade, 0));
        p.band(end, t, end + reach, b, alpha(shade, 0), shade);
        p.band(end + reach, t, r, b, shade, farther);
        if (!portal) {
            p.glow(centre, 145, map ? 320 : 165, map ? 180 : 218, night ? 0x34357198 : 0x2a71928a);
            dust(p, ui.theme.key, map ? 164 : 43, map ? 620 : 238, centre);
        }
        ui.g.flush();
        if (!portal) {
            ui.g.fillGradient(l, t, r, 72, alpha(deep, 176), alpha(deep, 0));
            ui.g.fillGradient(l, h - 90, r, b, alpha(deep, 0), alpha(deep, 232));
        }
    }

    private static void dust(Paint p, int ink, int count, int span, int centre) {
        float now = (Util.getMillis() % 60000) / 1000f;
        for (int i = 1; i <= count; i++) {
            float x = centre - span / 2f + ((i * 1709 + i * i * 19) % 9241) * span / 9241f;
            float y = 40 + (1000 + (i * 173 + i * i * 31) % 281 - now * 5) % 300;
            int a = (int)((78 + 54 * Math.sin(now * (Math.PI / 3) + i * 5.3)) *
                    Math.clamp(Math.min(y - 40, 340 - y) / 47f, 0f, 1f));
            float size = i % 8 == 0 ? 1 : .55f;
            p.gem(x, y, size, size * 1.5f, alpha(ink, a));
        }
    }

    /** Light pool and thin inlaid compass marks under a real figure or suspended weapon. */
    public static void dais(CitadelUi ui, int x, int y, int radius, int color) {
        var p = new Paint(ui);
        p.glow(x, y - 104, radius * 1.55f, 128, alpha(color, 42));
        p.glow(x, y, radius + 24, 21, alpha(color, 83));
        p.glow(x, y + 1, radius * .7f, 9, 0xc5020810);
        p.ring(x, y, radius, 13, .85f, alpha(color, 132), alpha(color, 65));
        p.ring(x, y, radius - 8, 11, .6f, alpha(color, 95), alpha(color, 57));
        p.gem(x, y + 13, 4, 2, alpha(color, 224));
        p.gem(x - radius, y, 3, 2, color);
        p.gem(x + radius, y, 3, 2, color);
        ui.g.flush();
    }

    /** Local contrast for a merchant offer, kept away from the rest of the world view. */
    static void veil(CitadelUi ui, int x, int y, int w, int h) {
        int base = ui.theme == UiTheme.NIGHT ? 0xff081428 : 0xff0a1318;
        var p = new Paint(ui);
        int edge = Math.min(20, w / 4);
        for (int dy = -9; dy < h + 9; dy += 2) {
            float u = Math.clamp(Math.min(dy + 9f, h + 9f - dy) / 17f, 0f, 1f);
            int c = alpha(base, (int)(241 * u));
            float start = x + (1 - u) * 11;
            float end = x + w - (1 - u) * 11;
            p.band(start - edge, y + dy, start + edge, y + dy + 2, alpha(base, 0), c);
            p.band(start + edge, y + dy, end - edge, y + dy + 2, c, c);
            p.band(end - edge, y + dy, end + edge, y + dy + 2, c, alpha(base, 0));
        }
        ui.g.flush();
    }

    static void action(CitadelUi ui, int x, int y, int w, int h, boolean strong, boolean hot) {
        int base = strong ? ui.theme.key : ui.theme.paper;
        int c = alpha(base, strong ? hot ? 246 : 220 : hot ? 42 : 12);
        var p = new Paint(ui);
        int mid = y + h / 2;
        float cut = Math.min(7, h / 3f);
        p.at(x + w, mid, c); p.at(x + w - cut, y, c);
        p.at(x + cut, y, c); p.at(x, mid, c);
        p.at(x, mid, c); p.at(x + cut, y + h, c);
        p.at(x + w - cut, y + h, c); p.at(x + w, mid, c);
        if (!strong) {
            int line = alpha(base, hot ? 164 : 61);
            p.band(x, y + h - 1, x + w / 2f, y + h, alpha(base, 0), line);
            p.band(x + w / 2f, y + h - 1, x + w, y + h, line, alpha(base, 0));
        }
        ui.g.flush();
    }
}
