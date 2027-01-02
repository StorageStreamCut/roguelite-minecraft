package dev.lastcitadel.client;

import net.minecraft.Util;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

/** Small pixel landscapes for the board. Sky, distant hills and foreground are separate layers. */
final class ChallengeArt {
    private static final int WIDTH = 360;
    private static final int STONE = 0xff202235, SHADE = 0xff141728, PINE = 0xff101924;
    private final MenuSurface.Paint brush;
    private final float time = (Util.getMillis() % 60000) / 1000f;

    private ChallengeArt(CitadelUi ui) { brush = new MenuSurface.Paint(ui); }

    static void draw(CitadelUi ui, ResourceLocation id, int x, int y) {
        boolean road = id.equals(id("no_merchants")), dawn = id.equals(id("no_deaths"));
        var g = ui.g;
        var stack = g.pose();
        stack.pushPose();
        stack.translate(x, y, 0);
        int sky = dawn ? 0xff443b57 : 0xff0c2036;
        g.fillGradient(0, 0, WIDTH, 119, sky, dawn ? 0xffffb576 : road ? 0xff73baba : 0xffad9181);
        g.fillGradient(0, 119, WIDTH, 152, dawn ? 0xff6d4351 : 0xff1a464f, PINE);
        g.flush();
        var scene = new ChallengeArt(ui);
        scene.sky(dawn);
        scene.hills(64, 15, dawn ? 0xc4815763 : 0xbb345a6a);
        scene.hills(81, 11, dawn ? 0xff563e50 : 0xff244357);
        if (!road) scene.fortress();
        scene.hills(109, 6, PINE);
        if (road) scene.camp();
        else scene.swords();
        for (int i = 0; i < 13; i++) {
            int dx = (i * 13 + 19) % 70;
            int base = 136 - (i * 7) % 21;
            scene.pine(10 + dx, base, 23 + (i * 17) % 41, SHADE);
            scene.pine(350 - dx, base + 3, 32 + (i * 13) % 56, SHADE);
        }
        g.flush();
        int dark = ui.theme == UiTheme.NIGHT ? 0xff050d1c : 0xff0a1013;
        MenuSurface.wash(ui, 0, 0, 45, 154, dark, 0);
        MenuSurface.wash(ui, WIDTH - 45, 0, 45, 154, 0, dark);
        g.fillGradient(0, 0, WIDTH, 22, dark, MenuSurface.alpha(dark, 0));
        g.fillGradient(0, 126, WIDTH, 154, MenuSurface.alpha(dark, 0), dark);
        stack.popPose();
    }

    private void rect(int x, int y, int w, int h, int color) {
        brush.band(Math.max(0, x), y, Math.min(WIDTH, x + w), y + h, color, color);
    }

    private void sky(boolean dawn) {
        int cx = dawn ? 204 : 123, r = dawn ? 31 : 21;
        brush.glow(cx, 53, r * 2.4f, 53, dawn ? 0xaaffba78 : 0x9578f7e8);
        for (int y = -r; y < r; y += 2) {
            int w = (int)Math.round(Math.sqrt(r * r - y * y));
            rect(cx - w, 53 + y, w * 2, 2, dawn ? 0xffffdfa1 : 0xffbcf6e8);
        }
        for (int i = 1; i < 60; i++) {
            int a = (int)(125 + 78 * Math.sin(i + time * Math.PI));
            brush.gem(12 + i * 337 % 335, 11 + i * 253 % 53, .65f, i % 4 == 0 ? 1.5f : .65f,
                    MenuSurface.alpha(0xfff4f4df, a));
        }
        for (int i = 0; i < 14; i++)
            rect(38 + i * 179 % 244 + (int)(Math.sin(time * Math.PI / 10 + i) * 7),
                    27 + i * 163 % 42, 22 + i * 11 % 56, 1 + i % 3, 0x35ffe8cd);
        for (int i = 0; i < 4; i++) {
            int x = (int)(76 + 8 * Math.cos(time * Math.PI / 6) + i * 10);
            int y = 41 - i * 3 + i % 2 * 6;
            rect(x, y, 2, 1, STONE);
            rect(x - 2, y - 1, 2, 1, STONE);
            rect(x + 2, y - 1, 2, 1, STONE);
        }
    }

    private void hills(int horizon, int height, int color) {
        for (int x = 0; x < WIDTH; x += 3) {
            int y = horizon + (int)(height * (Math.sin(x * .042 + horizon) + Math.cos(x * .099) * .55))
                    + (x * 31 + horizon) % 5;
            if (horizon == 109) y += 5 - Math.abs(180 - x) / 8;
            rect(x, y, 3, 152 - y, color);
        }
    }

    private void pine(int x, int base, int h, int color) {
        rect(x - 1, base - h, 2, h, color);
        for (int i = 2; i < h - 4; i += 3) {
            int half = Math.max(2, (i + i % 8) / 5);
            rect(x - half, base - h + i, half * 2, 3, color);
        }
    }

    private void tower(int x, int y, int w) {
        rect(x - w, y, w * 2, 111 - y, STONE);
        rect(x - w, y, w - 1, 111 - y, SHADE);
        for (int i = 0; i <= w + 2; i++)
            rect(x - i, y - 2 * (w + 2 - i), 2 * i + 1, 2, SHADE);
        rect(x, y - 2 * w - 10, 1, 10, SHADE);
        rect(x + 1, y - 2 * w - 10, 8, 3, 0xffa14142);
        rect(x + 8, y - 2 * w - 9, 4, 3, 0xff782f41);
        for (int dy = y + 5; dy < 94; dy += 12)
            rect(x + 2, dy, 2, 4, 0xffffc274);
    }

    private void fortress() {
        tower(145, 71, 6);
        tower(208, 68, 7);
        tower(174, 48, 10);
        tower(191, 64, 5);
        rect(128, 85, 100, 25, SHADE);
        for (int x = 128; x < 225; x += 7) rect(x, 81, 4, 4, SHADE);
        tower(133, 86, 5);
        tower(218, 83, 4);
        for (int y = 88; y < 112; y++) {
            int w = Math.min(7, y - 87);
            rect(175 - w, y, w * 2, 1, 0xffffa76a);
        }
        brush.glow(175, 101, 41, 22, 0x83ff925c);
    }

    private void swords() {
        for (int x : new int[]{95, 116, 244, 265}) {
            int y = 90 + x % 14;
            rect(x - 1, y, 3, 33, SHADE);
            rect(x - 5, y + 6, 12, 2, SHADE);
            rect(x + 1, y + 9, 1, 13, 0xffbd9d7e);
        }
    }

    private void camp() {
        for (int i = 0; i < 20; i++) {
            int x = 141 + i * 2 + (int)(Math.sin(i * .3) * 18);
            rect(x - i, 110 + i * 2, 2 * i + 4, 2, 0xff29404a);
        }
        pine(207, 114, 59, PINE);
        pine(273, 112, 78, PINE);
        rect(211, 85, 3, 35, STONE);
        rect(255, 85, 3, 35, STONE);
        for (int i = 0; i <= 30; i++) {
            int y = 69 + i / 2;
            rect(234 - i, y, 1, 92 - y, i / 6 % 2 == 0 ? 0xffb66549 : 0xfff7c373);
            rect(234 + i, y, 1, 92 - y, i / 6 % 2 == 0 ? 0xff7d3b39 : 0xffe09d59);
        }
        rect(209, 107, 50, 12, 0xff533332);
        for (int x = 217; x <= 253; x += 35) {
            rect(x + 1, 92, 1, 7, STONE);
            rect(x, 98, 3, 5, 0xffffdc87);
            brush.glow(x + 1, 101, 19, 20, 0xc9ffab4a);
        }
    }
}
