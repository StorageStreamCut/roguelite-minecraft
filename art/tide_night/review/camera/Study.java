package dev.lastcitadel.client.combat.night;

/** Dev only. Compare the three lightmaps without changing an option, dimension or save between frames. */
public final class Study extends TideNight {
    private static final Palette[] OPTIONS = {
        new Palette(.027f, .074f, 1.28f, .82f, .65f),
        Palette.SILVER,
        new Palette(.060f, .152f, .92f, .81f, .62f)
    };
    public static int sample;

    @Override Palette palette() { return OPTIONS[sample]; }
}
