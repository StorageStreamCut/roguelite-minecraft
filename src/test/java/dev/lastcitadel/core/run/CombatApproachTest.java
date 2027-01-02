package dev.lastcitadel.core.run;

import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.core.route.RouteGraph;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class CombatApproachTest {
    private final EngineHarness h = new EngineHarness(false);
    private final UUID a = h.a, b = h.b;

    private RunContext enter(NodeType target) {
        for (h.seed = 1; h.seed < 1000; h.seed++) {
            if (RouteGraph.generate(h.seed, h.rules).visible(List.of(0)).stream()
                    .anyMatch(n -> n.type() == target && n.available())) break;
        }
        h.start(2);
        assertTrue(h.ctx(a).wallet().credit(UUID.randomUUID(), 20));
        h.clear(a);
        h.open(a, Panel.ROUTE);
        h.choose(a, h.v(a).run().route().stream().filter(n -> n.type() == target).findFirst().orElseThrow().id());
        var battle = h.ctx(a);
        assertEquals(NodeType.BATTLE, battle.type());
        assertEquals("Зачистите область", h.v(a).run().objective().title());
        assertFalse(battle.complete());
        assertFalse(battle.wallet().credit(UUID.randomUUID(), 99));
        assertFalse(battle.wallet().purchase(a, UUID.randomUUID(), 1, () -> fail("Premature grant")));
        assertFalse(battle.rewards().offer(a, UUID.randomUUID(), h.game.rewards(battle, a).subList(0, 1)));
        assertLocked();
        return battle;
    }

    private void assertLocked() {
        for (var panel : List.of(Panel.REWARD, Panel.SHOP, Panel.EVENT, Panel.ROUTE))
            assertEquals(Result.WRONG_PHASE, h.act(a, Verb.OPEN, panel.ordinal()));
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.REWARD, NONE, id("test_reward_1"), 0));
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.BUY, NONE, id("test_offer"), 0));
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.REVIVE, b, id("revive"), 0));
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.EVENT, NONE, id("leave_market"), 0));
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.SELECT_NODE, 2));
        assertEquals(Panel.NONE, h.v(a).panel());
        assertTrue(h.v(a).options().isEmpty());
        assertTrue(h.arenas.getLast().portals.isEmpty());
        assertEquals(20, h.v(a).run().wallet());
        assertEquals(0, h.offerCalls + h.grants + h.restores);
    }

    private Marker station(RunContext node, MarkerType type) {
        return node.rooms().stream().flatMap(r -> r.markers().stream()).filter(m -> m.type() == type)
                .findFirst().orElseThrow();
    }

    @ParameterizedTest
    @EnumSource(value = NodeType.class, names = {"CHEST_BRONZE", "CHEST_SILVER", "CHEST_GOLD"})
    void chestRequiresOwnedDeathsThenOneOpeningAndOneChoiceEach(NodeType type) {
        var battle = enter(type);
        var chest = station(battle, MarkerType.CHEST);
        var room = h.arenas.getLast();
        var enemy = room.mobs().iterator().next();
        var other = UUID.randomUUID();
        room.entities.add(other);
        h.engine.death(UUID.randomUUID(), battle.nodeId(), enemy, a);
        h.engine.death(battle.runId(), 0, enemy, a);
        h.kill(battle, other, a);
        h.engine.interact(a, battle.runId(), battle.nodeId(), chest);
        assertEquals(Result.WRONG_PHASE, h.v(a).result());
        h.tick(220);
        h.engine.disconnect(b);
        h.login(b);
        assertSame(battle, h.ctx(b));
        assertEquals(0, h.v(b).run().objective().progress());
        assertLocked();
        var delayed = h.v(a).intent(Verb.OPEN, NONE, EMPTY, Panel.REWARD.ordinal());
        h.clearApproach(a);
        assertSame(room, h.arenas.getLast());
        assertEquals(type, h.ctx(b).type());
        assertEquals("Сундук доступен", h.v(b).run().objective().title());
        assertEquals(20, h.v(a).run().wallet());
        assertEquals(Result.STALE, h.send(a, delayed));
        assertFalse(battle.complete());
        assertFalse(battle.revivals().lethal(a));
        assertFalse(battle.wallet().credit(enemy, 100));
        assertEquals(1, h.guardCleanup);
        h.engine.interact(b, battle.runId(), battle.nodeId(), chest);
        h.engine.interact(a, battle.runId(), battle.nodeId(), chest);
        h.engine.tick();
        assertEquals(Phase.NODE_CLEARED, h.v(a).run().phase());
        assertEquals(32, h.v(b).run().wallet());
        var choices = h.v(b).options();
        h.engine.disconnect(b);
        h.login(b);
        assertEquals(choices, h.v(b).options());
        var pick = h.v(a).intent(Verb.REWARD, NONE, h.v(a).options().getFirst().id(), 0);
        assertEquals(Result.OK, h.send(a, pick));
        assertEquals(Result.DUPLICATE, h.send(a, pick));
        assertEquals(Result.UNAVAILABLE, h.act(a, Verb.REWARD, NONE, pick.key(), 0));
        h.engine.interact(a, battle.runId(), battle.nodeId(), chest);
        h.engine.tick();
        assertEquals(1, h.grants);
        assertTrue(room.portals.isEmpty());
        assertEquals(Result.OK, h.act(b, Verb.REWARD, NONE, choices.getFirst().id(), 0));
        h.engine.tick();
        assertEquals(2, h.grants);
        assertEquals(32, h.v(a).run().wallet());
        assertEquals(Phase.ROUTE_SELECTION, h.v(a).run().phase());
        assertEquals(Set.of(a, b), room.portals);
        assertEquals(2, h.ctx(a).stage());
    }

    @Test void merchantWaitsForAllGuardsAndPreservesPaidRevivalAcrossTransfer() {
        h.separateRoom = true;
        h.guardCredit = 3;
        var battle = enter(NodeType.MERCHANT);
        var room = h.arenas.getLast();
        int count = room.mobs().size();
        assertTrue(count > 1);
        assertTrue(h.engine.lethal(b));
        var first = room.mobs().iterator().next();
        h.kill(battle, first, a);
        h.kill(battle, first, a);
        h.tick(10);
        assertTrue(h.carriers.isEmpty());
        assertFalse(battle.complete());
        assertFalse(battle.wallet().credit(first, 9));
        assertEquals(1, h.v(a).run().objective().progress());
        assertLocked();
        var old = h.v(a).intent(Verb.BUY, NONE, id("test_offer"), 0);
        h.clearApproach(a);
        assertEquals(Phase.TRANSITION, h.v(a).run().phase());
        h.rejectReserve = true;
        h.tick(2);
        assertEquals(Panel.TRAVEL, h.v(a).panel());
        assertEquals(0, h.offerCalls);
        h.engine.disconnect(a);
        h.login(a);
        h.rejectReserve = false;
        h.engine.tick();
        assertTrue(room.closed);
        assertEquals(battle.runId(), h.ctx(a).runId());
        assertEquals(battle.nodeId(), h.ctx(a).nodeId());
        assertEquals(battle.stage(), h.ctx(a).stage());
        assertEquals(1, h.starts.get(a));
        assertEquals(2, h.offerCalls);
        assertEquals(1, h.guardCleanup);
        assertEquals("Торговец доступен", h.v(a).run().objective().title());
        assertEquals(Result.STALE, h.send(a, old));
        assertFalse(battle.complete());
        int balance = 20 + count * 3;
        assertEquals(balance, h.v(a).run().wallet());
        h.open(a, Panel.SHOP);
        assertTrue(h.v(a).options().stream().anyMatch(o -> o.target().equals(b)));
        var revive = h.v(a).intent(Verb.REVIVE, b, id("revive"), 0);
        assertEquals(Result.OK, h.send(a, revive));
        assertEquals(Result.DUPLICATE, h.send(a, revive));
        assertEquals(Result.UNAVAILABLE, h.act(a, Verb.REVIVE, b, id("revive"), 0));
        assertEquals(1, h.restores);
        assertEquals(Result.OK, h.act(b, Verb.BUY, NONE, id("test_offer"), 0));
        assertEquals(balance - h.rules.revivePrice() - 5, h.v(a).run().wallet());
        assertEquals(Result.FORBIDDEN, h.act(b, Verb.EVENT, NONE, id("leave_market"), 0));
        assertEquals(Result.FORBIDDEN, h.act(a, Verb.EVENT, NONE, id("leave_market"), 0));
        assertEquals(Result.FORBIDDEN, h.routeGate(b));
        assertEquals(Result.OK, h.routeGate(a));
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.BUY, NONE, id("test_offer"), 0));
        h.engine.tick();
        assertEquals(Phase.ROUTE_SELECTION, h.v(a).run().phase());
        assertEquals(1, h.grants);
    }

    @Test void aMissingGuardWithoutADeathCannotUnlockOrPayOut() {
        h.separateRoom = true;
        h.guardCredit = 3;
        var battle = enter(NodeType.CHEST_GOLD);
        var room = h.arenas.getLast();
        var guards = room.mobs().iterator();
        h.kill(battle, guards.next(), a);
        guards.forEachRemaining(room.entities::remove);
        h.engine.tick();
        assertTrue(room.mobs().isEmpty());
        assertFalse(battle.complete());
        assertLocked();
        assertTrue(battle.fail("Противник исчез"));
        h.engine.tick();
        assertEquals(Result.DEFEAT, h.v(a).result());
        assertTrue(room.closed);
        assertEquals(1, h.guardCleanup);
        assertEquals(0, h.offerCalls + h.grants + h.restores);
    }

    @Test void merchantInteractionAndWipeOnLastDeathCannotUnlockTheShop() {
        var battle = enter(NodeType.MERCHANT);
        h.engine.interact(a, battle.runId(), battle.nodeId(), station(battle, MarkerType.MERCHANT));
        assertEquals(Result.WRONG_PHASE, h.v(a).result());
        var room = h.arenas.getLast();
        for (var enemy : room.mobs()) h.kill(battle, enemy, a);
        h.engine.lethal(a);
        h.engine.lethal(b);
        h.engine.tick();
        assertEquals(Result.DEFEAT, h.v(a).result());
        assertTrue(room.closed);
        assertFalse(battle.complete());
        assertEquals(0, h.offerCalls + h.grants + h.restores);
        assertEquals(1, h.guardCleanup);
    }
}
