package dev.lastcitadel.client;

/** Card offsets are relative to the hit area, in scaled GUI pixels. */
record CardLayout(int iconY, int nameY, int textY, int step) {
    private static final CardLayout REGULAR = new CardLayout(22, 40, 57, 11);
    private static final CardLayout COMPACT = new CardLayout(18, 34, 48, 10);

    static CardLayout choose(int height, int lines) {
        return lines <= REGULAR.capacity(height) ? REGULAR : COMPACT;
    }

    int capacity(int height) {
        // Leave four pixels below the last nine-pixel text line.
        return height < textY + 13 ? 0 : 1 + (height - textY - 13) / step;
    }
}
