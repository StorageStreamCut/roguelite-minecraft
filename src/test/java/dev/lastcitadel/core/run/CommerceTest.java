package dev.lastcitadel.core.run;

import dev.lastcitadel.api.Gameplay.*;
import dev.lastcitadel.core.route.RouteGraph;
import dev.lastcitadel.fixture.FixtureGameplay;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class CommerceTest {
    private final EngineHarness h = new EngineHarness(true);
    private final UUID a = h.a, b = h.b;
    @Test void raceAtMerchantAndReconnection() {
        h.start(2);
        assertTrue(h.ctx(a).wallet().credit(UUID.randomUUID(), 5));
        h.progress(a);
        h.open(a, Panel.SHOP);
        h.open(b, Panel.SHOP);
        var offer = id("test_offer");
        assertEquals(Result.NOT_FOUND, h.act(a, Verb.BUY, NONE, id("fake"), 0));
        h.tooFar.add(b);
        assertEquals(Result.TOO_FAR, h.act(b, Verb.BUY, NONE, offer, 0));
        h.tooFar.clear();
        h.rejectGrant = true;
        assertEquals(Result.FAILED, h.act(a, Verb.BUY, NONE, offer, 0));
        assertEquals(5, h.v(a).run().wallet());
        h.rejectGrant = false;
        var earlier = h.v(b).intent(Verb.BUY, NONE, offer, 0);
        assertEquals(Result.OK, h.act(a, Verb.BUY, NONE, offer, -99999));
        assertEquals(Result.STALE, h.engine.request(b, earlier));
        assertEquals(Result.NO_FUNDS, h.act(b, Verb.BUY, NONE, offer, 0));
        h.engine.disconnect(a);
        h.login(a);
        assertEquals(Result.NOT_FOUND, h.act(a, Verb.BUY, NONE, offer, 0));
        assertEquals(0, h.v(b).run().wallet());
        assertEquals(1, h.grants);
    }

    @Test void reviveRollbackAndNoDuplicateSpend() {
        h.start(2);
        assertTrue(h.ctx(a).wallet().credit(UUID.randomUUID(), 17));
        h.engine.lethal(b);
        assertTrue(h.spectators.contains(b));
        h.progress(a);
        h.open(a, Panel.SHOP);
        assertTrue(h.v(a).options().stream().anyMatch(x -> x.target().equals(b) && x.price() == 15));
        h.failRestore = true;
        assertEquals(Result.FAILED, h.act(a, Verb.REVIVE, b, id("revive"), 0));
        assertTrue(h.spectators.contains(b));
        assertEquals(17, h.v(a).run().wallet());
        h.failRestore = false;
        var packet = h.v(a).intent(Verb.REVIVE, b, id("revive"), 0);
        assertEquals(Result.OK, h.engine.request(a, packet));
        assertEquals(Result.DUPLICATE, h.engine.request(a, packet));
        assertEquals(Result.UNAVAILABLE, h.act(a, Verb.REVIVE, b, id("revive"), 0));
        assertFalse(h.spectators.contains(b));
        assertEquals(1, h.restores);
        assertEquals(2, h.v(a).run().wallet());
        assertEquals(10, h.game.snapshot(h.ctx(a), b).hp());
        assertTrue(h.v(a).options().stream().noneMatch(o -> o.target().equals(b)));
    }

    @Test void uniqueCarrierIdentityMissingAndStateRecovery() {
        h.start(3);
        assertTrue(h.game.equip(h.ctx(a), b, id("changed")));
        assertTrue(h.game.upgrade(h.ctx(a), b, id("special")));
        h.engine.lethal(b);
        h.engine.lethal(h.c);
        h.progress(a);
        assertTrue(h.carriers.isEmpty());
        h.progress(a);
        h.engine.tick();
        var ctx = h.ctx(a);
        var old = h.carriers.get(b);
        assertNotNull(old);
        assertNotEquals(old, h.carriers.get(h.c));
        assertFalse(ctx.revivals().carrierKilled(UUID.randomUUID()));
        assertTrue(ctx.revivals().carrierMissing(old));
        assertFalse(ctx.revivals().carrierKilled(old));
        h.tick(h.rules.carrierRetryTicks());
        var carrier = h.carriers.get(b);
        assertNotEquals(old, carrier);
        h.engine.death(UUID.randomUUID(), ctx.nodeId(), carrier, a);
        assertEquals(0, h.restores);
        h.engine.death(ctx.runId(), ctx.nodeId(), carrier, a);
        assertFalse(ctx.revivals().carrierKilled(carrier));
        assertEquals(1, h.restores);
        assertEquals(id("changed"), h.game.snapshot(ctx, b).weaponId());
        assertEquals(List.of(id("special")), h.game.snapshot(ctx, b).effects());
        h.engine.disconnect(h.c);
        assertTrue(ctx.revivals().carrierKilled(h.carriers.get(h.c)));
        h.login(h.c);
        assertEquals(2, h.restores);
        assertTrue(ctx.alive(h.c));
    }

    @ParameterizedTest
    @EnumSource(value = NodeType.class, names = { "CHEST_BRONZE", "CHEST_SILVER", "CHEST_GOLD", "MINIBOSS" })
    void chestOnceAndPersonalChoices(NodeType target) {
        EngineHarness f = new EngineHarness(false);
        for (f.seed = 1; f.seed < 1000; f.seed++) {
            if (RouteGraph.generate(f.seed, f.rules).visible(List.of(0)).stream()
                    .anyMatch(n -> n.type() == target && n.available())) break;
        }
        // A third member misses the initial kit and only returns as this node resolves.
        f.group(List.of(a, b, f.c));
        f.ok(a, Verb.START);
        f.engine.disconnect(f.c);
        f.engine.tick();
        f.clear(a);
        f.open(a, Panel.ROUTE);
        var node = f.v(a).run().route().stream().filter(n -> n.type() == target).findFirst().orElseThrow();
        f.choose(a, node.id());
        assertTrue(f.ctx(a).complete());
        f.login(f.c);
        f.engine.tick();
        assertEquals(Phase.NODE_CLEARED, f.v(a).run().phase());
        assertEquals(Panel.NONE, f.v(f.c).panel());
        assertTrue(f.v(f.c).options().isEmpty());
        assertFalse(f.starts.containsKey(f.c));
        assertEquals(3, f.v(a).options().size());
        assertEquals(3, f.v(b).options().size());
        assertEquals(target.chest() ? 12 : 0, f.v(b).run().wallet());
        assertFalse(f.v(a).options().stream().anyMatch(o -> o.id().getPath().contains("relic")));
        assertEquals(Result.INCOMPATIBLE, f.act(a, Verb.REWARD, NONE, id("test_relic_0"), 0));
        var request = f.v(a).intent(Verb.REWARD, NONE, f.v(a).options().getFirst().id(), 0);
        assertEquals(Result.OK, f.engine.request(a, request));
        assertEquals(Result.DUPLICATE, f.engine.request(a, request));
        assertEquals(Result.UNAVAILABLE, f.act(a, Verb.REWARD, NONE, request.key(), 0));
        assertEquals(1, f.grants);
        f.tick(f.rules.choiceTimeout());
        assertEquals(Phase.ROUTE_SELECTION, f.v(a).run().phase());
        assertEquals(1, f.grants);
    }

    @Test void rewardSourceIsPerPlayerAndUniqueIsGoldOnly() {
        h.start(2);
        var node = h.ctx(a);
        var source = UUID.randomUUID();
        var option = new RewardDef(FixtureGameplay.label("bonus", "Бонус"), EMPTY, Kind.UPGRADE, Tier.RARE, 1);
        assertTrue(node.rewards().offer(a, source, List.of(option)));
        assertFalse(node.rewards().offer(a, source, List.of(option)));
        assertTrue(node.rewards().offer(b, source, List.of(option)));
        var unlocked = h.game.uniques(KINGDOM).get(FixtureGameplay.TEST_CLASS);
        h.write(a, new dev.lastcitadel.api.ProfileStore.Profile(Set.of(unlocked.display().id()), Set.of(), Set.of(), EMPTY));
        assertFalse(node.rewards().offer(a, UUID.randomUUID(), List.of(unlocked)));
    }

    @Test void unknownOfferExpiresAndNoFundsDoNotChangeBalance() {
        h.start(1);
        h.progress(a);
        assertEquals(Result.NO_FUNDS, h.act(a, Verb.BUY, NONE, id("test_offer"), 0));
        h.tick(6001);
        assertEquals(Result.NOT_FOUND, h.act(a, Verb.BUY, NONE, id("test_offer"), 0));
        assertEquals(0, h.ctx(a).wallet().balance());
        assertEquals(0, h.grants);
    }

    @Test void failHandlerStopsAndCleanupRunsOnce() {
        h.start(1);
        h.throwingTick = true;
        h.tick(3);
        assertEquals(Result.FAILED, h.v(a).result());
        assertEquals(1, h.handlerCleanup);
        assertEquals(1, h.cleanups);
        assertTrue(h.arenas.getFirst().closed);
    }
}
