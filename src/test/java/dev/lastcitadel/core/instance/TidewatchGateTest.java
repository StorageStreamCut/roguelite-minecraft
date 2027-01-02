package dev.lastcitadel.core.instance;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import dev.lastcitadel.TidewatchLobby;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.IntTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import static org.junit.jupiter.api.Assertions.*;

final class TidewatchGateTest {
    private static final String REGION = "dimensions/lastcitadel/tidewatch/region";
    @TempDir Path save;

    private JsonObject install() throws IOException {
        var manifest = save.resolve("lastcitadel/tidewatch.json");
        Files.createDirectories(manifest.getParent());
        Files.createDirectories(save.resolve(REGION));
        for (int x = -1; x <= 0; x++) for (int z = -1; z <= 0; z++)
            Files.write(save.resolve(REGION + "/r." + x + "." + z + ".mca"), new byte[12288]);
        try (var reader = new InputStreamReader(getClass().getResourceAsStream(
                "/data/lastcitadel/gameplay/tidewatch.json"), StandardCharsets.UTF_8)) {
            var json = JsonParser.parseReader(reader).getAsJsonObject();
            json.addProperty("dimension", "lastcitadel:tidewatch");
            json.addProperty("storage", REGION);
            json.add("spawnView", JsonParser.parseString("{\"yaw\":180,\"pitch\":-9}"));
            Files.writeString(manifest, json.toString());
            return json;
        }
    }

    @Test void freshSaveAndImportedSaveFollowDifferentPaths() throws IOException {
        assertFalse(TidewatchLobby.external(save));
        install();
        assertTrue(TidewatchLobby.external(save));
        Files.write(save.resolve(REGION + "/r.-1.0.mca"), new byte[8192]);
        assertThrows(IllegalStateException.class, () -> TidewatchLobby.external(save));
    }

    @Test void foreignOrMalformedManifestNeverFallsThroughToTemplatePlacement() throws IOException {
        var json = install();
        var manifest = save.resolve("lastcitadel/tidewatch.json");
        for (String key : new String[]{"dimension", "storage", "worldId", "spawnView", "workshop", "template"}) {
            var changed = json.deepCopy();
            changed.remove(key);
            Files.writeString(manifest, changed.toString());
            assertThrows(IllegalStateException.class, () -> TidewatchLobby.external(save), key);
        }
        json.getAsJsonObject("spawnView").addProperty("yaw", 0);
        Files.writeString(manifest, json.toString());
        assertThrows(IllegalStateException.class, () -> TidewatchLobby.external(save));
        Files.writeString(manifest, "{");
        assertThrows(IllegalStateException.class, () -> TidewatchLobby.external(save));
    }

    private static CompoundTag mosaic() {
        var data = new CompoundTag();
        var palette = new ListTag();
        var blocks = new ListTag();
        for (int i = 0; i < 49; i++) {
            var state = new CompoundTag();
            state.putString("Name", "lastcitadel:tide_kingdom");
            var properties = new CompoundTag();
            properties.putString("tile", Integer.toString(i));
            properties.putString("facing", "south");
            state.put("Properties", properties);
            palette.add(state);
            var block = new CompoundTag();
            var pos = new ListTag();
            for (int c : new int[]{69 + i % 7, 22 - i / 7, 36}) pos.add(IntTag.valueOf(c));
            block.put("pos", pos);
            block.putInt("state", i);
            blocks.add(block);
        }
        data.put("palette", palette);
        data.put("blocks", blocks);
        return data;
    }

    @Test void convertsExactlyTheFortyNineTilesAndKeepsOtherCells() {
        var template = mosaic();
        var blocks = template.getList("blocks", Tag.TAG_COMPOUND);
        var extra = blocks.getCompound(0).copy();
        extra.getList("pos", Tag.TAG_INT).set(2, IntTag.valueOf(35));
        blocks.add(extra.copy());
        TidewatchGate.prepareSeed(template);
        var palette = template.getList("palette", Tag.TAG_COMPOUND);
        assertEquals(51, palette.size());
        for (int i = 0; i < 49; i++) {
            int state = blocks.getCompound(i).getInt("state");
            assertEquals(i == 24 ? "lastcitadel:tide_gate" : "lastcitadel:tide_gate_back",
                    palette.getCompound(state).getString("Name"));
        }
        assertEquals(extra, blocks.getCompound(49));
        assertThrows(IllegalArgumentException.class, () -> TidewatchGate.prepareSeed(template));
    }

    @Test void refusesIncompleteWrongDuplicatedOrOccupiedTile() {
        for (int i = 0; i < 4; i++) {
            var tag = mosaic();
            var blocks = tag.getList("blocks", Tag.TAG_COMPOUND);
            switch (i) {
                case 0 -> blocks.remove(9);
                case 1 -> blocks.getCompound(4).putInt("state", 17);
                case 2 -> blocks.add(blocks.getCompound(0).copy());
                case 3 -> blocks.getCompound(24).put("nbt", new CompoundTag());
            }
            assertThrows(IllegalArgumentException.class, () -> TidewatchGate.prepareSeed(tag));
        }
    }
}
