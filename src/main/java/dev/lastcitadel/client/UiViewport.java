package dev.lastcitadel.client;

/** The panel, native mouse targets and keyboard focus use the same local pixel coordinates. */
public record UiViewport(int width, int height, float scale, float left, float top) {
    public static UiViewport panel(int guiWidth, int guiHeight, int width, int height) {
        // Default Auto can give just 427×240 GUI units at 720p. Leave the world in view
        // and keep a 2 px / 3 px glyph grid at 720p / 1080p, even after a live resize.
        float s = Math.min(1f, Math.min(guiWidth / 640f, guiHeight / 360f));
        s = Math.min(s, Math.min((guiWidth - 10f) / width, (guiHeight - 10f) / height));
        return new UiViewport(width, height, s, (guiWidth - width * s) / 2, (guiHeight - height * s) / 2);
    }

    /** A stable 16:9 safe area. The gradient extends into the margins at any aspect ratio. */
    public static UiViewport full(int guiWidth, int guiHeight) {
        float scale = Math.min(guiWidth / 640f, guiHeight / 360f);
        return new UiViewport(640, 360, scale, (guiWidth - 640 * scale) / 2, (guiHeight - 360 * scale) / 2);
    }

    /** At 720p and 1080p one HUD pixel is exactly two and three physical pixels respectively. */
    public static UiViewport hud(int guiWidth, int guiHeight) {
        float s = Math.min(guiWidth / 640f, guiHeight / 360f);
        return new UiViewport(Math.round(guiWidth / s), Math.round(guiHeight / s), s, 0, 0);
    }

    public int x(int x) { return Math.round(left + scale * x); }
    public int y(int y) { return Math.round(top + scale * y); }
}
