package dev.lastcitadel.client;

import dev.lastcitadel.client.CitadelUi.Art;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static dev.lastcitadel.api.Contract.*;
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

    @Test void eventAndWardrobeOptionsUseTheActiveAtlas() {
        var decline = new Option(id("evt_08_decline"), "", "", id("textures/gui/decline.png"), 0, true, NONE);
        assertEquals(Art.LEFT, MenuArt.optionArt(decline));
        for (String code : new String[]{"01", "02", "03", "04", "05", "08", "10", "11", "12"}) {
            var key = id("evt_" + code + "_accept");
            var texture = id("textures/gui/evt_" + code + ".png");
            assertNotNull(MenuArt.optionArt(new Option(key, "", "", texture, 0, true, NONE)), code);
        }
        var forge = new Option(id("evt_03_accept_short_bow"), "", "", id("textures/gui/evt_03.png"), 12, true, NONE);
        assertEquals(Art.HARD, MenuArt.optionArt(forge));
        assertEquals(Art.CROWN, MenuArt.icon(id("dawn_wreath")));
        assertEquals(Art.DASH, MenuArt.icon(id("pilgrim_trail")));
        assertNull(MenuArt.optionArt(new Option(id("custom"), "", "", id("textures/gui/custom.png"), 0, true, NONE)));
    }

    private boolean redDominatesBlue(int argb) { return (argb >> 16 & 255) > (argb & 255); }
}
