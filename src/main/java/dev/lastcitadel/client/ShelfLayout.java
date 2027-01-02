package dev.lastcitadel.client;

import org.joml.Matrix4fc;

/** The vertices and the crosshair share these billboard-local coordinates. */
record ShelfLayout(int count) {
    static final int SLOT = 40, GAP = 2, STEP = SLOT + GAP;
    static final double BOTTOM = 2.25;
    record Hit(int slot, float x, float y) {}
    private static final Hit MISS = new Hit(-1, 0, 0);

    ShelfLayout {
        if (count < 1) throw new IllegalArgumentException("Empty shelf");
    }

    int columns() { return count <= 5 ? count : Math.max(5, (int) Math.ceil(Math.sqrt(count))); }
    int rows() { return Math.ceilDiv(count, columns()); }
    int width() { return columns() * STEP + GAP; }
    int height() { return rows() * STEP + GAP; }
    int x(int i) { return GAP + i % columns() * STEP; }
    int y(int i) { return GAP + i / columns() * STEP; }
    float scale() { return Math.min(.012f, 1.15f / height()); }

    /** At the centre of the frame clip X and Y are zero. Solve on the plane Z = 0,
     * including the actual camera rotation, view bob, projection and animated scale. */
    Hit aimed(Matrix4fc clip) {
        float det = clip.m00() * clip.m11() - clip.m10() * clip.m01();
        if (Math.abs(det) < 1e-10f) return MISS;
        float x = (clip.m10() * clip.m31() - clip.m11() * clip.m30()) / det;
        float y = (clip.m01() * clip.m30() - clip.m00() * clip.m31()) / det;
        float w = clip.m03() * x + clip.m13() * y + clip.m33();
        float z = clip.m02() * x + clip.m12() * y + clip.m32();
        if (!(w > Math.abs(z))) return MISS;
        for (int i = 0; i < count; i++) {
            if (x >= x(i) && x < x(i) + SLOT && y >= y(i) && y < y(i) + SLOT) return new Hit(i, x, y);
        }
        return MISS;
    }
}
