package dev.lastcitadel.gameplay;

import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.Contract.NodeType;
import dev.lastcitadel.api.WorldContentManifest.*;
import dev.lastcitadel.core.RulesFixture;
import dev.lastcitadel.core.instance.Plans;
import java.util.HashSet;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import static org.junit.jupiter.api.Assertions.*;

final class EntryTargetTest {
    private static final Point OFFSET = new Point(-731, 68, 1539);

    @ParameterizedTest
    @EnumSource(value = NodeType.class, names = {"CHEST_BRONZE", "CHEST_SILVER", "CHEST_GOLD", "MERCHANT"})
    void facesThePlacedStationInEveryRotation(NodeType kind) {
        var world = TidewatchLobby.attach(Kingdom.manifest());
        var rules = RulesFixture.defaults();
        var action = kind.chest() ? MarkerType.CHEST : MarkerType.MERCHANT;
        var seen = new HashSet<Integer>();
        for (long seed = 0; seed < 100 && seen.size() < 4; seed++) {
            var plan = Plans.dungeon(world, OFFSET, kind, seed, rules, false);
            var room = plan.rooms().getFirst();
            if (!seen.add(room.rotation())) continue;
            var local = room.template().markers().stream().filter(m -> m.type() == action).findFirst().orElseThrow();
            var expected = OFFSET.plus(Plans.rotate(local.at(), room.template().size(), room.rotation()));
            assertEquals(expected, plan.entryTarget());
            assertNotEquals(plan.spawn(), plan.entryTarget());
            if (room.markers().stream().anyMatch(m -> m.type() == MarkerType.ENEMY)) {
                assertEquals(plan, Plans.approach(world, OFFSET, kind, seed, rules));
            }
        }
        assertEquals(4, seen.size());
    }

    @Test void preservesLobbyAndConnectedRoomTargets() {
        var world = TidewatchLobby.attach(Kingdom.manifest());
        var lobby = Plans.lobby(world, TidewatchLobby.origin());
        assertEquals(new Point(0, 90, -104), lobby.entryTarget());
        var battle = Plans.dungeon(world, OFFSET, NodeType.BATTLE, 42, RulesFixture.defaults(), true);
        assertEquals(battle.rooms().get(1).min(), battle.entryTarget());
    }
}
