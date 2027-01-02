package dev.lastcitadel;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

final class TidewatchNightTest {
    private static JsonObject data(String path) throws IOException {
        try (var in = TidewatchNightTest.class.getResourceAsStream("/data/lastcitadel/" + path + ".json")) {
            assertNotNull(in, path);
            return JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
        }
    }

    @Test void onlyTidewatchOptsIntoMidnight() throws IOException {
        assertEquals("lastcitadel:tidewatch", data("dimension/tidewatch").get("type").getAsString());
        var lobby = data("dimension_type/tidewatch");
        assertEquals(18000, lobby.get("fixed_time").getAsLong());
        assertEquals("lastcitadel:tide_night", lobby.get("effects").getAsString());
        assertTrue(lobby.get("has_skylight").getAsBoolean());
        assertFalse(lobby.get("has_ceiling").getAsBoolean());
        assertEquals(0f, lobby.get("ambient_light").getAsFloat());

        assertEquals("lastcitadel:twilight", data("dimension/arena").get("type").getAsString());
        var arena = data("dimension_type/twilight");
        assertEquals(13000, arena.get("fixed_time").getAsLong());
        assertEquals("minecraft:overworld", arena.get("effects").getAsString());
        assertEquals(.1f, arena.get("ambient_light").getAsFloat());
    }

    @Test void darkerSkiesAddNoBiomeSpawns() throws IOException {
        var settings = data("dimension/tidewatch").getAsJsonObject("generator").getAsJsonObject("settings");
        assertEquals("lastcitadel:tidewatch", settings.get("biome").getAsString());
        assertTrue(data("worldgen/biome/tidewatch").getAsJsonObject("spawners").isEmpty());
        assertTrue(settings.getAsJsonArray("structure_overrides").isEmpty());
    }

    @Test void silverSkyIsPackagedVerbatim() throws Exception {
        try (var in = getClass().getResourceAsStream("/assets/lastcitadel/textures/environment/tide_night.png")) {
            assertNotNull(in);
            var digest = MessageDigest.getInstance("SHA-256").digest(in.readAllBytes());
            assertEquals("ea9b2996d37bd98a430175db4ffcf115905db8ffe1511f2248e4353c0576d820",
                    HexFormat.of().formatHex(digest));
        }
    }
}
