package dev.lastcitadel.core.instance;

import dev.lastcitadel.api.Contract.NodeType;
import dev.lastcitadel.core.RulesFixture;
import dev.lastcitadel.fixture.Fixtures;
import java.util.Set;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class AreaLedgerTest {
    @Test void onlyRememberClaimedBoxesUntilCleanup() {
        var world = Fixtures.manifest();
        var ledger = new AreaLedger();
        var lobby = Plans.lobby(world, AreaLedger.origin(0));
        ledger.claim(0, lobby);
        var plan = Plans.dungeon(world, AreaLedger.origin(1), NodeType.BATTLE, 539, RulesFixture.defaults(), false);
        ledger.claim(1, plan);
        assertThrows(IllegalStateException.class, () -> ledger.claim(1, plan));
        assertThrows(IllegalArgumentException.class, () -> ledger.claim(2, plan));
        assertThrows(IllegalArgumentException.class, () -> AreaLedger.origin(33));
        var loaded = AreaLedger.decode(ledger.save(new CompoundTag(), null));
        assertEquals(ledger.entries(), loaded.entries());
        assertFalse(loaded.isDirty());
        loaded.forget(1);
        assertTrue(loaded.isDirty());
        assertEquals(Set.of(0), loaded.entries().keySet());
        assertTrue(ledger.entries().containsKey(1));
    }

    @Test void corruptedRecoveryCannotEraseANeighbor() {
        var ledger = new AreaLedger();
        ledger.claim(0, Plans.lobby(Fixtures.manifest(), AreaLedger.origin(0)));
        var root = ledger.save(new CompoundTag(), null);
        var box = root.getCompound("areas").getList("0", Tag.TAG_INT_ARRAY).getIntArray(0);
        box[3] = 1024;
        assertThrows(IllegalArgumentException.class, () -> AreaLedger.decode(root));
        root.putInt("version", 10);
        assertThrows(IllegalArgumentException.class, () -> AreaLedger.decode(root));
    }
}
