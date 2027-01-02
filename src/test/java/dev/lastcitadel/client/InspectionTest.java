package dev.lastcitadel.client;

import com.google.gson.JsonParser;
import dev.lastcitadel.client.classselect.WeaponPreview;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

final class InspectionTest {
    private static InputStream asset(String name) {
        var stream = InspectionTest.class.getResourceAsStream("/assets/lastcitadel/" + name);
        assertNotNull(stream, name);
        return stream;
    }

    @Test void onlySixApprovedFittingsWithTheirOwnMeshTexturesAndClips() throws IOException {
        var keys = TailorScreen.catalogueKeys();
        assertEquals(6, keys.size());
        assertEquals(Set.of(id("plague_beak_visor"), id("wyrm_ridge_pauldron"), id("astral_quill_tome"),
                id("clockwork_lantern_raven"), id("hearth_ember_trail"), id("eclipse_ascension_spawn")),
                Set.copyOf(keys));
        for (var key : keys) {
            var name = key.getPath();
            try (var in = new InputStreamReader(asset("figures/cosmetics/" + name + ".json"), StandardCharsets.UTF_8)) {
                var json = JsonParser.parseReader(in).getAsJsonObject();
                var nodes = json.getAsJsonObject("nodes");
                assertTrue(nodes.has("root") && nodes.size() > 1, name);
                if (name.equals("eclipse_ascension_spawn"))
                    assertEquals(10, nodes.getAsJsonObject("spawn_ring").getAsJsonArray("boxes").size());
                for (String layer : List.of("texture", "emissive_texture")) {
                    var path = json.get(layer).getAsString();
                    assertTrue(path.startsWith("lastcitadel:textures/entity/cosmetics/" + name), path);
                    try (var image = asset(path.substring("lastcitadel:".length()))) {
                        assertArrayEquals(new byte[]{-119, 80, 78, 71, 13, 10, 26, 10}, image.readNBytes(8), path);
                    }
                }
                boolean animated = !name.equals("plague_beak_visor");
                assertEquals(animated, json.get("animated").getAsBoolean(), name);
                if (animated) {
                    var path = "neoforge/animations/entity/cosmetics/" + name + "/idle.json";
                    try (var anim = new InputStreamReader(asset(path), StandardCharsets.UTF_8)) {
                        assertTrue(JsonParser.parseReader(anim).getAsJsonObject().size() > 0, path);
                    }
                }
            }
        }
    }

    @Test void relicCollectionOnlyShowsGrantedBossItemsAndNeverOffersStartingWeapons() {
        var own = new Option(id("rift"), "Разлом", "Описание", EMPTY, 0, false, NONE);
        var starter = new Option(id("staff"), "Посох", "", EMPTY, 0, true, NONE);
        var slots = GalleryScreen.relics(KINGDOM, List.of(own, starter, own));
        assertEquals(List.of(id("fallen_crown"), id("last_order"), id("rift"), id("redemption")),
                slots.stream().map(GalleryScreen.Slot::key).toList());
        assertEquals(List.of(own), slots.stream().map(GalleryScreen.Slot::item)
                .filter(java.util.Objects::nonNull).toList());
        for (var slot : slots) assertTrue(EquipmentStudies.contains(slot.key()));
        assertTrue(GalleryScreen.relics(id("other"), List.of(own)).isEmpty());
    }

    @Test void startersAreInspectedFromClassRigsAndOtherNamespacesCannotAliasThem() {
        for (String key : List.of("sword_shield", "citadel_shield", "short_bow", "dagger", "staff", "wand")) {
            assertTrue(WeaponPreview.available(id(key)));
            assertFalse(EquipmentStudies.contains(id(key)));
            assertFalse(WeaponPreview.available(net.minecraft.resources.ResourceLocation.withDefaultNamespace(key)));
        }
        assertFalse(WeaponPreview.available(id("revive")));
        assertFalse(WeaponPreview.available(id("dawn_wreath")));
    }
}
