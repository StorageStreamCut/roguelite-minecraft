package dev.lastcitadel.core.run;

import dev.lastcitadel.api.Gameplay.*;
import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.core.profile.ProfileData;
import dev.lastcitadel.core.profile.ProfileFiles;
import dev.lastcitadel.core.route.RouteGraph;
import dev.lastcitadel.fixture.FixtureGameplay;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.minecraft.resources.ResourceLocation;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.io.TempDir;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import org.junit.jupiter.params.provider.ValueSource;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class CommerceTest {
    private final EngineHarness h = new EngineHarness(true);
    private final UUID a = h.a, b = h.b;
    @Test void shelfFollowsEachLivingViewerWithoutOpeningAMenuOrRevisingTheParty() {
        h.start(2);
        h.progress(a);
        var revision = h.v(a).revision();
        assertEquals(Panel.SHOP, h.v(a).panel());
        assertEquals(List.of(id("test_offer")), h.v(a).options().stream().map(Option::id).toList());
        assertFalse(h.v(a).options().getFirst().enabled());
        assertEquals(Result.NO_FUNDS, h.act(a, Verb.BUY, NONE, id("test_offer"), 0));
        h.tooFar.add(a);
        h.tick(h.rules.broadcastTicks());
        assertEquals(Panel.NONE, h.v(a).panel());
        assertTrue(h.v(a).options().isEmpty());
        assertEquals(Panel.SHOP, h.v(b).panel());
        assertEquals(Result.TOO_FAR, h.act(a, Verb.OPEN, Panel.SHOP.ordinal()));
        assertEquals(Result.TOO_FAR, h.act(a, Verb.BUY, NONE, id("test_offer"), 0));
        h.tooFar.clear();
        h.tick(h.rules.broadcastTicks());
        assertEquals(Panel.SHOP, h.v(a).panel());
        assertEquals(revision, h.v(a).revision());
        assertEquals(2, h.offerCalls);
        assertEquals(0, h.grants);
        h.tick(6000);
        assertTrue(h.v(a).options().isEmpty());
        assertEquals(Result.NOT_FOUND, h.act(a, Verb.BUY, NONE, id("test_offer"), 0));
        assertEquals(Result.OK, h.routeGate(a));
        h.engine.tick();
        assertEquals(Phase.ROUTE_SELECTION, h.v(a).run().phase());
        assertEquals(Panel.ROUTE, h.v(a).panel());
        assertFalse(h.v(a).run().route().isEmpty());
    }

    @Test void onlyAPhysicalLeaderGateCompletesTradingAndOpensTheNormalRouteOnce() {
        h.start(2);
        h.progress(a);
        var before = h.v(a);
        h.ok(a, Verb.CLOSE);
        assertEquals(Phase.ACTIVE_NODE, h.v(a).run().phase());
        assertEquals(before.options(), h.v(a).options());
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.OPEN, Panel.ROUTE.ordinal()));
        assertEquals(Result.FORBIDDEN, h.act(a, Verb.EVENT, before.run().runId(), id("leave_market"), 0));
        assertEquals(Result.FORBIDDEN, h.routeGate(b));
        h.tooFar.add(a);
        assertEquals(Result.TOO_FAR, h.routeGate(a));
        h.tooFar.clear();
        assertTrue(h.v(a).run().route().isEmpty());
        assertEquals(Result.OK, h.routeGate(a));
        assertEquals(Result.WRONG_PHASE, h.routeGate(a));
        assertEquals(Result.WRONG_PHASE, h.act(b, Verb.BUY, NONE, id("test_offer"), 0));
        h.engine.tick();
        assertEquals(Panel.ROUTE, h.v(a).panel());
        assertEquals(Panel.NONE, h.v(b).panel());
        assertTrue(h.v(b).run().route().isEmpty());
        assertEquals(Result.OK, h.routeGate(b));
        assertEquals(h.v(a).run().route(), h.v(b).run().route());
        int next = h.v(a).run().route().stream().filter(RouteNode::available).findFirst().orElseThrow().id();
        assertEquals(Result.FORBIDDEN, h.act(b, Verb.SELECT_NODE, next));
        h.tooFar.add(a);
        assertEquals(Result.TOO_FAR, h.act(a, Verb.SELECT_NODE, next));
        h.tooFar.clear();
        h.choose(a, next);
        assertEquals(NodeType.FINAL_BOSS, h.ctx(a).type());
        assertEquals(0, h.grants);
    }

    @Test void reviveSlotsFollowConnectionAndIdentityWithoutReissuingStock() {
        h.start(3);
        assertTrue(h.ctx(a).wallet().credit(UUID.randomUUID(), 20));
        h.progress(a);
        h.engine.lethal(b);
        h.engine.lethal(h.c);
        h.engine.tick();
        assertEquals(Panel.NONE, h.v(b).panel());
        assertTrue(h.v(h.c).options().isEmpty());
        assertEquals(List.of(NONE, b, h.c), h.v(a).options().stream().map(Option::target).toList());
        var old = h.v(a).intent(Verb.REVIVE, h.c, id("revive"), 0);
        h.engine.disconnect(b);
        assertEquals(List.of(NONE, h.c), h.v(a).options().stream().map(Option::target).toList());
        assertEquals(Result.UNAVAILABLE, h.act(a, Verb.REVIVE, b, id("revive"), 0));
        assertEquals(Result.STALE, h.send(a, old));
        h.login(b);
        assertEquals(List.of(NONE, b, h.c), h.v(a).options().stream().map(Option::target).toList());
        assertEquals(Result.OK, h.act(a, Verb.REVIVE, h.c, id("revive"), 0));
        assertEquals(Result.NO_FUNDS, h.act(a, Verb.REVIVE, b, id("revive"), 0));
        assertTrue(h.spectators.contains(b));
        assertEquals(1, h.restores);
        assertEquals(3, h.offerCalls);
        assertEquals(5, h.v(a).run().wallet());
        assertEquals(5, h.v(h.c).run().wallet());
    }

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

    @Test void cannotOpenEmptyEventOverCombat() {
        h.start(1);
        assertEquals(Result.UNAVAILABLE, h.act(a, Verb.OPEN, Panel.EVENT.ordinal()));
        assertEquals(Panel.NONE, h.v(a).panel());
        assertTrue(h.v(a).options().isEmpty());
    }

    @ParameterizedTest
    @ValueSource(booleans = {true, false})
    void eventClosesForEveryoneWhoseChoicesEnded(boolean group) {
        var f = rewardRoute(NodeType.EVENT);
        var key = id("decide");
        var answered = new HashSet<UUID>();
        f.event = new EventHandler() {
            public void init(RunContext node) {}
            public void tick() {}
            public void cleanup() {}
            public ObjectiveSnapshot snapshot() { return ObjectiveSnapshot.IDLE; }
            public List<Choice> choices(UUID player) {
                if (answered.contains(player) || group && !answered.isEmpty()) return List.of();
                return List.of(new Choice(new Display(key, "Решение", "", EMPTY), 3, group));
            }
            public boolean choose(UUID player, ResourceLocation choice) {
                return key.equals(choice) && answered.add(player);
            }
        };
        f.start(2);
        enterRewardNode(f, NodeType.EVENT);
        f.open(a, Panel.EVENT);
        f.open(b, Panel.EVENT);
        assertEquals(Result.NO_FUNDS, f.act(a, Verb.EVENT, NONE, key, 0));
        assertEquals(Panel.EVENT, f.v(a).panel());
        assertTrue(answered.isEmpty());
        assertTrue(f.ctx(a).wallet().credit(UUID.randomUUID(), 10));
        if (group) assertEquals(Result.FORBIDDEN, f.act(b, Verb.EVENT, NONE, key, 0));
        assertEquals(Result.OK, f.act(a, Verb.EVENT, NONE, key, 0));
        assertEquals(Phase.ACTIVE_NODE, f.v(a).run().phase());
        assertEquals(Panel.NONE, f.v(a).panel());
        assertEquals(group ? Panel.NONE : Panel.EVENT, f.v(b).panel());
        assertEquals(group ? 0 : 1, f.v(b).options().size());
        assertEquals(Result.UNAVAILABLE, f.act(a, Verb.OPEN, Panel.EVENT.ordinal()));
        assertEquals(Result.NOT_FOUND, f.act(a, Verb.EVENT, NONE, key, 0));
        assertEquals(7, f.v(a).run().wallet());
        if (!group) {
            assertEquals(Result.OK, f.act(b, Verb.EVENT, NONE, key, 0));
            assertEquals(Panel.NONE, f.v(b).panel());
            assertEquals(4, f.v(a).run().wallet());
        }
    }

    @Test void dismissedPersonalRewardKeepsItsServerDeadlineAndRevision() {
        h.start(2);
        var reward = new RewardDef(FixtureGameplay.label("gift", "Дар"), EMPTY, Kind.UPGRADE, Tier.RARE, 1);
        assertTrue(h.ctx(a).rewards().offer(a, UUID.randomUUID(), List.of(reward)));
        assertTrue(h.ctx(a).complete());
        h.engine.tick();
        assertEquals(Panel.REWARD, h.v(a).panel());
        assertTrue(h.v(b).message().isBlank());
        h.ok(a, Verb.CLOSE);
        assertEquals(Panel.NONE, h.v(a).panel());
        assertTrue(h.v(a).options().isEmpty());
        var before = h.v(a);
        int seconds = Math.ceilDiv(h.rules.choiceTimeout(), 20);
        assertTrue(before.message().endsWith(seconds + " с"));
        h.tick(20);
        assertTrue(h.v(a).message().endsWith((seconds - 1) + " с"));
        assertEquals(before.revision(), h.v(a).revision());
        h.open(a, Panel.REWARD);
        assertTrue(h.v(a).message().endsWith((seconds - 1) + " с"));
        var pick = h.v(a).intent(Verb.REWARD, NONE, reward.display().id(), 0);
        h.tick(20);
        assertEquals(Result.OK, h.send(a, pick));
        assertEquals(1, h.grants);
        assertTrue(h.v(a).message().isBlank());
        h.engine.tick();
        assertEquals(Phase.ROUTE_SELECTION, h.v(a).run().phase());
    }

    @Test void eventCanReplaceItsOwnPanelWithAReward() {
        var f = rewardRoute(NodeType.EVENT);
        var choice = new Choice(FixtureGameplay.label("gift", "Дар"), 0, false);
        var reward = new RewardDef(FixtureGameplay.label("bonus", "Бонус"), EMPTY, Kind.UPGRADE, Tier.RARE, 1);
        f.event = new EventHandler() {
            boolean given;
            public void init(RunContext node) {}
            public void tick() {}
            public void cleanup() {}
            public ObjectiveSnapshot snapshot() { return ObjectiveSnapshot.IDLE; }
            public List<Choice> choices(UUID player) { return given ? List.of() : List.of(choice); }
            public boolean choose(UUID player, ResourceLocation key) {
                given = f.ctx(a).rewards().offer(player, UUID.randomUUID(), List.of(reward));
                return given;
            }
        };
        f.start(1);
        enterRewardNode(f, NodeType.EVENT);
        f.open(a, Panel.EVENT);
        assertEquals(Result.OK, f.act(a, Verb.EVENT, NONE, choice.display().id(), 0));
        assertEquals(Panel.REWARD, f.v(a).panel());
        assertEquals(Result.UNAVAILABLE, f.act(a, Verb.OPEN, Panel.EVENT.ordinal()));
        assertEquals(Panel.REWARD, f.v(a).panel());
        assertEquals(reward.display().id(), f.v(a).options().getFirst().id());
        assertEquals(Result.OK, f.act(a, Verb.REWARD, NONE, reward.display().id(), 0));
        assertEquals(Panel.NONE, f.v(a).panel());
        assertEquals(1, f.grants);
    }

    private EngineHarness rewardRoute(NodeType target) {
        return rewardRoute(target, new ProfileData());
    }

    private EngineHarness rewardRoute(NodeType target, ProfileData profiles) {
        EngineHarness f = new EngineHarness(false, profiles);
        for (f.seed = 1; f.seed < 1000; f.seed++) {
            if (RouteGraph.generate(f.seed, f.rules).visible(List.of(0)).stream()
                    .anyMatch(n -> n.type() == target && n.available())) return f;
        }
        throw new AssertionError("No route to " + target);
    }

    private void enterRewardNode(EngineHarness f, NodeType target) {
        f.clear(a);
        f.open(a, Panel.ROUTE);
        var node = f.v(a).run().route().stream().filter(n -> n.type() == target).findFirst().orElseThrow();
        f.choose(a, node.id());
        if (target.chest()) f.clearApproach(a);
    }

    @ParameterizedTest
    @EnumSource(value = NodeType.class, names = { "CHEST_BRONZE", "CHEST_SILVER", "CHEST_GOLD", "MINIBOSS" })
    void chestOnceAndPersonalChoices(NodeType target) {
        var f = rewardRoute(target);
        // A third member misses the initial kit and only returns as this node resolves.
        f.group(List.of(a, b, f.c));
        f.throughGate(a);
        f.engine.disconnect(f.c);
        f.engine.tick();
        enterRewardNode(f, target);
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

    @ParameterizedTest
    @EnumSource(value = NodeType.class, names = { "CHEST_BRONZE", "CHEST_SILVER", "CHEST_GOLD", "MINIBOSS" })
    void cappedLeaderDoesNotCancelAnotherPlayersLastChoice(NodeType target) {
        var f = rewardRoute(target);
        f.start(2);
        var run = f.ctx(a).runId();
        enterRewardNode(f, target);
        f.cappedRewards.put(a, Set.of(id("test_reward_1"), id("test_reward_2"), id("test_reward_3")));
        f.cappedRewards.put(b, Set.of(id("test_reward_1"), id("test_reward_2")));
        assertTrue(f.ctx(a).complete());
        f.engine.tick();
        assertEquals(Phase.NODE_CLEARED, f.v(a).run().phase());
        assertEquals(Panel.NONE, f.v(a).panel());
        assertTrue(f.v(a).options().isEmpty());
        assertEquals(Result.UNAVAILABLE, f.act(a, Verb.REWARD, NONE, id("test_reward_3"), 0));
        assertEquals(Panel.REWARD, f.v(b).panel());
        assertEquals(1, f.v(b).options().size());
        assertEquals(id("test_reward_3"), f.v(b).options().getFirst().id());
        var pick = f.v(b).intent(Verb.REWARD, NONE, id("test_reward_3"), 0);
        assertEquals(Result.OK, f.send(b, pick));
        assertEquals(Result.DUPLICATE, f.send(b, pick));
        f.engine.tick();
        assertEquals(Phase.ROUTE_SELECTION, f.v(a).run().phase());
        assertEquals(run, f.ctx(b).runId());
        assertEquals(target.chest() ? 12 : 0, f.v(b).run().wallet());
        assertEquals(1, f.grants);
    }

    @ParameterizedTest
    @EnumSource(value = NodeType.class, names = { "CHEST_BRONZE", "CHEST_SILVER", "CHEST_GOLD", "MINIBOSS" })
    void fullyCappedPartyCanProceedImmediatelyWithoutDuplicateCredit(NodeType target) {
        var f = rewardRoute(target);
        f.start(2);
        enterRewardNode(f, target);
        var before = f.ctx(a);
        for (var player : List.of(a, b))
            f.cappedRewards.put(player, Set.of(id("test_reward_1"), id("test_reward_2"), id("test_reward_3")));
        assertTrue(before.complete());
        assertFalse(before.complete());
        f.engine.tick();
        assertEquals(Phase.ROUTE_SELECTION, f.v(a).run().phase());
        assertEquals(Set.of(a, b), f.arenas.getLast().portals);
        assertEquals(target.chest() ? 12 : 0, f.v(b).run().wallet());
        f.choose(a, f.next(a));
        assertFalse(before.complete());
        assertEquals(before.runId(), f.ctx(a).runId());
        assertEquals(target.chest() ? 12 : 0, f.v(a).run().wallet());
        assertEquals(0, f.grants);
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

    private ProfileData winAndReload(long seed, Path dir) throws IOException {
        h.seed = seed;
        h.start(2);
        assertTrue(h.ctx(a).wallet().credit(UUID.randomUUID(), 17));
        h.progress(a);
        assertEquals(Result.OK, h.act(a, Verb.BUY, NONE, id("test_offer"), 0));
        h.progress(a);
        assertTrue(h.ctx(a).complete());
        h.engine.tick();
        assertEquals(Result.VICTORY, h.v(a).result());
        assertEquals(1, h.read(a).relics().size());
        assertEquals(h.read(a), h.read(b));
        assertTrue(h.profiles.isDirty());
        h.engine.stop();

        var saved = ProfileFiles.reload(h.profiles, dir.resolve("lastcitadel_profiles.dat"));
        assertEquals(h.read(a), saved.read(a));
        assertEquals(h.read(b), saved.read(b));
        return saved;
    }

    @ParameterizedTest
    @EnumSource(value = NodeType.class, names = { "CHEST_BRONZE", "CHEST_SILVER", "CHEST_GOLD", "MINIBOSS" })
    void bossUnlockSurvivesRestartButOnlyEntersItsOwnersGoldPool(NodeType target, @TempDir Path dir)
            throws IOException {
        var saved = winAndReload(540, dir);
        var relic = id("test_relic_0");
        assertEquals(Set.of(relic), saved.read(a).relics());
        var f = rewardRoute(target, saved);
        var newcomer = f.c;
        assertTrue(f.read(newcomer).relics().isEmpty());
        f.group(List.of(a, newcomer));
        f.throughGate(a);
        f.engine.tick();
        assertNotEquals(h.arenas.getFirst().run, f.ctx(a).runId());
        assertEquals(0, f.ctx(a).wallet().balance());
        assertEquals(FixtureGameplay.STARTER, f.game.snapshot(f.ctx(a), a).weaponId());
        enterRewardNode(f, target);
        // Leave space for an eligible relic without relying on the weighted draw.
        for (var player : List.of(a, newcomer))
            f.cappedRewards.put(player, Set.of(id("test_reward_1"), id("test_reward_2")));
        assertTrue(f.ctx(a).complete());
        f.engine.tick();
        assertEquals(Panel.REWARD, f.v(a).panel());
        assertEquals(Panel.REWARD, f.v(newcomer).panel());
        assertEquals(target == NodeType.CHEST_GOLD, f.v(a).options().stream().anyMatch(o -> o.id().equals(relic)));
        assertTrue(f.v(newcomer).options().stream().noneMatch(o -> o.id().equals(relic)));
        assertEquals(Result.INCOMPATIBLE, f.act(newcomer, Verb.REWARD, NONE, relic, 0));
        var select = f.v(a).intent(Verb.REWARD, NONE, relic, 0);
        boolean gold = target == NodeType.CHEST_GOLD;
        assertEquals(gold ? Result.OK : Result.INCOMPATIBLE, f.send(a, select));
        assertEquals(Result.DUPLICATE, f.send(a, select));
        assertEquals(gold ? 1 : 0, f.grants);
        assertEquals(gold ? relic : FixtureGameplay.STARTER, f.game.snapshot(f.ctx(a), a).weaponId());
        assertEquals(FixtureGameplay.STARTER, f.game.snapshot(f.ctx(a), newcomer).weaponId());
        assertEquals(target.chest() ? 12 : 0, f.ctx(a).wallet().balance());
        assertFalse(saved.isDirty());
    }

    @Test void otherClassRelicIsVisibleButNotEquippableAfterRestart(@TempDir Path dir) throws IOException {
        var saved = winAndReload(539, dir);
        var relic = id("test_relic_1");
        assertEquals(Set.of(relic), saved.read(a).relics());
        var f = rewardRoute(NodeType.CHEST_GOLD, saved);
        f.group(List.of(a));
        f.open(a, Panel.RELICS);
        assertTrue(f.v(a).options().stream().anyMatch(o -> o.id().equals(relic) && !o.enabled()));
        f.throughGate(a);
        f.engine.tick();
        enterRewardNode(f, NodeType.CHEST_GOLD);
        f.cappedRewards.put(a, Set.of(id("test_reward_1"), id("test_reward_2")));
        assertTrue(f.ctx(a).complete());
        f.engine.tick();
        assertEquals(Panel.REWARD, f.v(a).panel());
        assertTrue(f.v(a).options().stream().noneMatch(o -> o.id().equals(relic)));
        assertEquals(Result.INCOMPATIBLE, f.act(a, Verb.REWARD, NONE, relic, 0));
        assertEquals(FixtureGameplay.STARTER, f.game.snapshot(f.ctx(a), a).weaponId());
        assertEquals(0, f.grants);
        assertFalse(saved.isDirty());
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
