package dev.lastcitadel.client;

/** The approved 1600 × 900 composition and native widgets share this transform, including on resize. */
public record UiViewport(float scale, float left, float top) {
    public static final int WIDTH = 1600, HEIGHT = 900;

    public static UiViewport fit(int width, int height) {
        float s = Math.min(width / (float) WIDTH, height / (float) HEIGHT);
        return new UiViewport(s, (width - WIDTH * s) / 2, (height - HEIGHT * s) / 2);
    }

    public int x(int x) { return Math.round(left + scale * x); }
    public int y(int y) { return Math.round(top + scale * y); }
}
