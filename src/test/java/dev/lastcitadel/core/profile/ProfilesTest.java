package dev.lastcitadel.core.profile;

import dev.lastcitadel.fixture.FixtureGameplay;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import net.minecraft.nbt.CompoundTag;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class ProfilesTest {
    private static final UUID PLAYER = new UUID(2, 1);

    @Test void relicKeeperHidesLockedEntriesInTheSharedWeaponCatalogAndNeverDuplicatesUnlocks() {
        // B's weapon catalog includes the four final drops alongside normal class equipment.
        var content = new FixtureGameplay() {
            @Override public List<WeaponDef> weapons() {
                var all = new ArrayList<WeaponDef>();
                all.add(new WeaponDef(label("test_blade", "Клинок"), TEST_CLASS));
                for (var reward : uniques(KINGDOM).values())
                    all.add(new WeaponDef(reward.display(), reward.classId()));
                return List.copyOf(all);
            }
        };
        var data = new ProfileData();
        var profiles = new Profiles(data, content);
        var basic = profiles.options(PLAYER, KINGDOM, Panel.RELICS, EMPTY);
        assertTrue(basic.isEmpty());
        assertTrue(profiles.options(PLAYER, KINGDOM, Panel.ARMORY, EMPTY).stream()
                .anyMatch(o -> o.id().equals(FixtureGameplay.STARTER)));
        assertFalse(data.isDirty());

        var found = id("test_relic_1");
        profiles.unlock(PLAYER, found, EMPTY);
        var saved = ProfileData.decode(data.save(new CompoundTag(), null));
        var reloaded = new Profiles(saved, content);
        var opened = reloaded.options(PLAYER, KINGDOM, Panel.RELICS, EMPTY);
        assertEquals(List.of(found), opened.stream().map(Option::id).toList());
        assertTrue(opened.stream().noneMatch(Option::enabled));
        assertEquals(basic, reloaded.options(new UUID(2, 2), KINGDOM, Panel.RELICS, EMPTY));
        assertTrue(reloaded.options(PLAYER, KINGDOM, Panel.ARMORY, EMPTY).stream().noneMatch(o -> o.id().equals(found)));
        assertFalse(saved.isDirty());
    }
}
