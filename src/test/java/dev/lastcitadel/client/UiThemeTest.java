package dev.lastcitadel.client;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

final class UiThemeTest {
    @Test void themeIsLocalSurvivesReloadAndFallsBackOnUnknownIds(@TempDir Path home) throws IOException {
        var choice = home.resolve("config/lastcitadel-theme.txt");
        assertEquals(UiTheme.GRAPHITE, UiTheme.read(choice));
        assertFalse(Files.exists(choice));
        UiTheme.read(choice).other().save(choice);
        assertEquals(UiTheme.NIGHT, UiTheme.read(choice));
        UiTheme.read(choice).other().save(choice);
        assertEquals(UiTheme.GRAPHITE, UiTheme.read(choice));
        Files.writeString(choice, "unknown");
        assertEquals(UiTheme.GRAPHITE, UiTheme.read(choice));
        assertEquals("unknown", Files.readString(choice));
    }

    @Test void onlyPolarNightUsesBlueForAllies() {
        for (var theme : UiTheme.values()) {
            assertSame(theme, theme.other().other());
            assertTrue(redDominatesBlue(theme.health));
            assertTrue(redDominatesBlue(theme.healthLight));
            assertEquals(theme == UiTheme.GRAPHITE, redDominatesBlue(theme.ally));
            assertEquals(theme == UiTheme.GRAPHITE, redDominatesBlue(theme.allyLight));
        }
    }

    private boolean redDominatesBlue(int argb) { return (argb >> 16 & 255) > (argb & 255); }
}
