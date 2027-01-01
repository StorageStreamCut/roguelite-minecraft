package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import java.io.IOException;
import java.nio.file.Path;
import net.neoforged.fml.loading.FMLPaths;

/** Read once on the physical client. Switching never opens a panel or sends an intent. */
final class ThemeSettings {
    private static final Path FILE = FMLPaths.CONFIGDIR.get().resolve("lastcitadel-theme.txt");
    private static UiTheme current = load();

    private ThemeSettings() {}

    private static UiTheme load() {
        try {
            return UiTheme.read(FILE);
        } catch (IOException e) {
            LastCitadel.LOG.warn("Cannot load Last Citadel theme, using Graphite", e);
            return UiTheme.GRAPHITE;
        }
    }

    static UiTheme current() { return current; }

    static void toggle() {
        current = current.other();
        try {
            current.save(FILE);
        } catch (IOException e) {
            LastCitadel.LOG.warn("Cannot save Last Citadel theme, using {} for this session", current.id, e);
        }
    }
}
