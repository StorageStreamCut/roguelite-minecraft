package dev.lastcitadel.core.profile;

import dev.lastcitadel.api.ProfileStore.Profile;
import java.util.Set;
import java.util.UUID;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.StringTag;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class ProfileDataTest {
    private static final UUID PLAYER = new UUID(2, 1);
    private static final Profile OPENED = new Profile(Set.of(id("relic")), Set.of(id("cape")),
            Set.of(Profiles.SURVIVOR), id("cape"));

    @Test void onlyPersistUnlocksAndMarkRealChangesDirty() {
        var data = new ProfileData();
        assertEquals(Profile.NEW, data.read(PLAYER));
        assertFalse(data.isDirty());
        data.write(PLAYER, OPENED);
        assertTrue(data.isDirty());
        var root = data.save(new CompoundTag(), null);
        assertEquals(Set.of("version", "players"), root.getAllKeys());
        assertEquals(Set.of("relics", "cosmetics", "challenges", "worn"),
                root.getCompound("players").getCompound(PLAYER.toString()).getAllKeys());
        var loaded = ProfileData.decode(root);
        assertEquals(OPENED, loaded.read(PLAYER));
        assertEquals(Profile.NEW, loaded.read(UUID.randomUUID()));
        loaded.write(PLAYER, OPENED);
        assertFalse(loaded.isDirty());
        loaded.write(PLAYER, new Profile(OPENED.relics(), OPENED.cosmetics(), OPENED.challenges(), EMPTY));
        assertTrue(loaded.isDirty());
    }

    @Test void refuseUnknownSchemaAndDamagedEntriesWithoutEditingTheInput() {
        var data = new ProfileData();
        data.write(PLAYER, OPENED);
        var root = data.save(new CompoundTag(), null);
        root.putInt("version", 2);
        var original = root.copy();
        assertThrows(IllegalArgumentException.class, () -> ProfileData.decode(root));
        assertEquals(original, root);
        root.putInt("version", 1);
        var p = root.getCompound("players").getCompound(PLAYER.toString());
        p.putString("worn", "lastcitadel:locked");
        assertThrows(IllegalArgumentException.class, () -> ProfileData.decode(root));
        p.putString("worn", EMPTY.toString());
        p.getList("relics", 8).add(StringTag.valueOf("lastcitadel:relic"));
        assertThrows(IllegalArgumentException.class, () -> ProfileData.decode(root));
        p.putString("relics", "bad");
        assertThrows(IllegalArgumentException.class, () -> ProfileData.decode(root));
    }
}
