package dev.lastcitadel.client;

import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

final class EquipmentStudiesTest {
    @Test void onlyKnownNonStarterEquipmentGetsAnInspectionStudy() {
        for (String key : new String[]{"fallen_crown", "last_order", "rift", "redemption", "arbalest", "battle_axe",
                "greatsword", "swift_bow", "frost_staff", "flame_staff", "holy_sceptre", "light_chain"})
            assertTrue(EquipmentStudies.contains(id(key)), key);
        for (String key : new String[]{"sword_shield", "short_bow", "dagger", "wand", "staff", "revive", "unknown"})
            assertFalse(EquipmentStudies.contains(id(key)), key);
        assertFalse(EquipmentStudies.contains(net.minecraft.resources.ResourceLocation.withDefaultNamespace("rift")));
    }
}
