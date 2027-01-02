package dev.lastcitadel.core.run;

import dev.lastcitadel.api.Contract.*;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.api.WorldContentManifest.Point;
import dev.lastcitadel.core.profile.Profiles;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.fixture.FixtureGameplay.*;
import static org.junit.jupiter.api.Assertions.*;

class CoopTest {
    private final EngineHarness h = new EngineHarness(true);
    private final UUID a = h.a, b = h.b, c = h.c;

    @Test void lobbyGateRequiresAReadyLeaderInReachAndOnlyStartsOnce() {
        var gate = new Marker(MarkerType.PORTAL, new Point(1, 1, 1), "kingdom");
        h.group(List.of(a, b));
        h.act(b, Verb.READY, 0);
        h.engine.interact(a, NONE, -1, gate);
        assertEquals(Result.NOT_READY, h.v(a).result());
        assertTrue(h.arenas.isEmpty());
        h.act(b, Verb.READY, 1);
        h.engine.interact(b, NONE, -1, gate);
        assertEquals(Result.FORBIDDEN, h.v(b).result());
        h.engine.interact(a, UUID.randomUUID(), -1, gate);
        h.engine.interact(a, NONE, 0, gate);
        assertTrue(h.arenas.isEmpty());
        h.tooFar.add(a);
        h.engine.interact(a, NONE, -1, gate);
        assertTrue(h.arenas.isEmpty());
        h.tooFar.clear();
        h.engine.interact(a, NONE, -1, gate);
        assertEquals(Panel.TRAVEL, h.v(a).panel());
        assertEquals(Panel.TRAVEL, h.v(b).panel());
        assertEquals(h.v(a).run().runId(), h.v(b).run().runId());
        h.engine.interact(a, NONE, -1, gate);
        h.engine.tick();
        assertEquals(1, h.arenas.size());
        assertEquals(Phase.ACTIVE_NODE, h.v(b).run().phase());
        assertEquals(1, h.starts.get(a));
        assertEquals(1, h.starts.get(b));
    }

    @Test void trainingHasNoModalAndAnOldPanelRequestCannotStartTheRun() {
        h.group(List.of(a));
        var training = new Marker(MarkerType.TRAINING, new Point(2, 1, 1), "");
        h.engine.interact(a, NONE, -1, training);
        assertNotEquals(Panel.TRAINING, h.v(a).panel());
        for (Panel panel : List.of(Panel.PORTAL, Panel.TRAINING)) {
            var open = h.v(a).intent(Verb.OPEN, NONE, EMPTY, panel.ordinal());
            assertEquals(Result.WRONG_PHASE, h.engine.request(a, open));
            assertNotEquals(panel, h.v(a).panel());
        }
        assertTrue(h.arenas.isEmpty());
    }

    @Test void exitMarkerChecksLobbyDistanceAndCannotRemoveRunMember() {
        var exit = new Marker(MarkerType.EXIT, new Point(1, 1, 1), "");
        h.group(List.of(a, b));
        h.tooFar.add(b);
        h.engine.interact(b, NONE, -1, exit);
        assertTrue(h.engine.joined(b));
        h.tooFar.clear();
        h.engine.interact(b, NONE, -1, exit);
        assertFalse(h.engine.joined(b));
        assertEquals(NONE, h.v(b).party().partyId());
        assertFalse(h.inLobby.contains(b));
        assertFalse(h.v(a).party().players().getFirst().ready());
        h.act(a, Verb.READY, 1);
        h.throughGate(a);
        h.engine.tick();
        h.engine.interact(a, NONE, -1, exit);
        assertTrue(h.engine.joined(a));
        assertEquals(Phase.ACTIVE_NODE, h.v(a).run().phase());
    }

    @Test void reconnectDuringFirstLoadRestoresLobbyAndGivesOneStarter() {
        h.nextStatus = Platform.Status.PREPARING;
        h.group(List.of(a));
        h.throughGate(a);
        h.engine.disconnect(a);
        h.inLobby.clear();
        h.login(a);
        assertTrue(h.inLobby.contains(a));
        assertEquals(Panel.TRAVEL, h.v(a).panel());
        assertTrue(h.starts.isEmpty());
        h.arenas.getFirst().status = Platform.Status.READY;
        h.engine.tick();
        assertEquals(1, h.starts.get(a));
        assertFalse(h.inLobby.contains(a));
    }

    @Test void personalChallengeReportSurvivesResetWithoutChangingTheSharedRelic() {
        h.group(List.of(a, b));
        assertEquals(Result.OK, h.act(a, Verb.CHALLENGE, NONE, Profiles.SURVIVOR, 0));
        assertEquals(Result.OK, h.act(b, Verb.CHALLENGE, NONE, Profiles.ASCETIC, 0));
        assertEquals("Без смертей", h.v(a).message());
        assertEquals("Без торговцев", h.v(b).message());
        for (var player : List.of(a, b)) assertEquals(Result.OK, h.act(player, Verb.READY, 1));
        h.throughGate(a);
        h.engine.tick();
        h.progress(a);
        h.clear(a);
        h.open(b, Panel.ROUTE);
        assertEquals("Без торговцев · нарушено", h.v(b).message());
        int next = h.next(a);
        assertEquals("Без смертей · в силе", h.v(a).message());
        h.choose(a, next);
        assertTrue(h.ctx(a).complete());
        h.engine.tick();
        assertFalse(h.v(a).message().isBlank());
        assertEquals(h.v(a).message(), h.v(b).message());
        assertTrue(h.v(a).options().getFirst().description().contains("Плащ"));
        assertEquals("Условие не выполнено", h.v(b).options().getFirst().description());
        assertFalse(h.v(a).options().getFirst().enabled());
        assertTrue(h.read(b).cosmetics().isEmpty());
        h.open(b, Panel.PARTY);
        assertEquals("Без торговцев", h.v(b).message());
    }

    @ParameterizedTest @ValueSource(ints = {1,2,3,4})
    void verticalSliceFromLobbyToVictoryAndCleanRetry(int size) {
        var group = h.users.subList(0, size);
        h.group(group);
        assertEquals(Result.OK, h.act(a, Verb.CHALLENGE, NONE, Profiles.SURVIVOR, 0));
        assertEquals(Result.OK, h.act(a, Verb.READY, 1));
        var start = h.v(a).intent(Verb.START, NONE, EMPTY, 0);
        assertEquals(Result.FORBIDDEN, h.engine.request(a, start));
        assertEquals(Result.DUPLICATE, h.engine.request(a, start));
        assertTrue(h.arenas.isEmpty());
        h.throughGate(a);
        assertEquals(1, h.arenas.size());
        h.engine.tick();
        var run = h.ctx(a);
        assertEquals(3, run.rooms().size());
        assertEquals(size, run.partySize());
        assertEquals(1, run.stage());
        for (var id : group) assertEquals(1, h.starts.get(id));
        assertTrue(run.wallet().credit(UUID.randomUUID(), 5));
        assertFalse(CompletableFuture.supplyAsync(() -> run.wallet().credit(UUID.randomUUID(), 50)).join());
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.SELECT_CLASS, NONE, TEST_CLASS, 0));
        h.progress(a);
        assertEquals(NodeType.MERCHANT, h.ctx(a).type());
        assertFalse(run.complete());
        assertFalse(run.wallet().credit(UUID.randomUUID(), 99));
        assertEquals(5, h.v(a).run().wallet());
        h.open(a, Panel.SHOP);
        var buy = h.v(a).intent(Verb.BUY, NONE, id("test_offer"), 9999);
        assertEquals(Result.OK, h.engine.request(a, buy));
        assertEquals(Result.DUPLICATE, h.engine.request(a, buy));
        assertEquals(1, h.grants);
        for (var id : group) assertEquals(0, h.v(id).run().wallet());
        h.progress(a);
        assertEquals(NodeType.FINAL_BOSS, h.ctx(a).type());
        assertTrue(h.ctx(a).complete());
        assertFalse(h.ctx(a).complete());
        h.engine.tick();
        assertEquals(Result.VICTORY, h.v(a).result());
        assertEquals(Panel.RESULT, h.v(a).panel());
        for (var id : group) {
            assertEquals(1, h.read(id).relics().size());
            assertEquals(h.read(a).relics(), h.read(id).relics());
            assertTrue(h.inLobby.contains(id));
            assertEquals(NONE, h.v(id).run().runId());
            assertEquals(Result.OK, h.act(id, Verb.READY, 1));
        }
        assertEquals(Set.of(id("test_cape")), h.read(a).cosmetics());
        assertEquals(3, h.handlerCleanup);
        assertEquals(size, h.cleanups);
        assertTrue(h.arenas.stream().allMatch(s -> s.closed && s.portals.isEmpty()));
        h.throughGate(a);
        h.engine.tick();
        assertNotEquals(run.runId(), h.ctx(a).runId());
        assertEquals(0, h.ctx(a).wallet().balance());
        assertEquals(STARTER, h.game.snapshot(h.ctx(a), a).weaponId());
        assertEquals(2, h.starts.get(a));
    }

    @ParameterizedTest @ValueSource(ints = {1, 2, 3, 4})
    void wipeAfterPurchaseResetsTheSamePartyForANewVictory(int size) {
        var group = h.users.subList(0, size);
        h.start(size);
        var party = h.v(a).party().partyId();
        var source = UUID.randomUUID();
        assertTrue(h.ctx(a).wallet().credit(source, 15));
        h.progress(a);
        h.open(a, Panel.SHOP);
        assertEquals(Result.OK, h.act(a, Verb.BUY, NONE, id("test_offer"), 0));
        var delayed = h.v(a).intent(Verb.BUY, NONE, id("test_offer"), 0);
        h.progress(a);
        var old = h.ctx(a);
        assertTrue(h.game.upgrade(old, a, id("old_effect")));
        assertEquals(id("test_item"), h.game.snapshot(old, a).weaponId());
        assertEquals(10, old.wallet().balance());
        var mob = UUID.randomUUID();
        h.arenas.getLast().entities.add(mob);
        for (var player : group.reversed()) assertTrue(h.engine.lethal(player));
        assertFalse(old.complete());
        h.engine.tick();

        assertEquals(size, h.cleanups);
        assertEquals(3, h.handlerCleanup);
        assertTrue(h.spectators.isEmpty());
        assertTrue(h.arenas.stream().allMatch(s -> s.closed && s.entities.isEmpty() && s.portals.isEmpty()));
        for (var player : group) {
            var view = h.v(player);
            assertEquals(Panel.RESULT, view.panel());
            assertEquals(Result.DEFEAT, view.result());
            assertEquals(RunSnapshot.LOBBY, view.run());
            assertEquals(party, view.party().partyId());
            assertTrue(view.party().players().stream().allMatch(m -> m.life() == Life.ALIVE && !m.ready()
                    && m.combat().equals(CombatSnapshot.EMPTY_COMBAT)));
            assertTrue(h.inLobby.contains(player));
            assertTrue(h.read(player).relics().isEmpty());
            h.open(player, Panel.PARTY);
        }
        assertEquals(Result.NOT_READY, h.portal(a));
        for (var player : group) assertEquals(Result.OK, h.act(player, Verb.READY, 1));
        h.throughGate(a);
        h.engine.tick();
        var fresh = h.ctx(a);
        assertNotEquals(old.runId(), fresh.runId());
        assertEquals(0, fresh.wallet().balance());
        assertEquals(1, fresh.stage());
        assertEquals(Result.STALE, h.send(a, delayed));
        assertFalse(old.wallet().credit(UUID.randomUUID(), 100));
        assertFalse(old.revivals().lethal(a));
        h.engine.death(old.runId(), old.nodeId(), mob, a);
        assertTrue(fresh.active());
        for (var player : group) {
            assertEquals(2, h.starts.get(player));
            assertEquals(new CombatSnapshot(20, 20, STARTER, 0, 0, List.of()), h.game.snapshot(fresh, player));
        }
        assertTrue(fresh.wallet().credit(source, 5));
        h.progress(a);
        assertEquals(Result.OK, h.act(a, Verb.BUY, NONE, id("test_offer"), 0));
        h.progress(a);
        assertTrue(h.ctx(a).complete());
        h.engine.tick();
        for (var player : group) {
            assertEquals(Result.VICTORY, h.v(player).result());
            assertEquals(1, h.read(player).relics().size());
        }
        assertEquals(2 * size, h.cleanups);
        assertEquals(6, h.handlerCleanup);
        assertEquals(0, h.restores);
    }

    @Test void invitationCapacityAuthorityAndInvalidation() {
        h.group(List.of(a,b));
        h.arrive(c);
        assertEquals(Result.NO_INVITE, h.act(c, Verb.JOIN, a, EMPTY, 0));
        assertEquals(Result.FORBIDDEN, h.portal(b));
        assertEquals(Result.FORBIDDEN, h.act(b, Verb.DIFFICULTY, 2));
        var delayed = h.v(b).intent(Verb.READY, NONE, EMPTY, 1);
        assertEquals(Result.OK, h.act(a, Verb.DIFFICULTY, 1));
        assertEquals(Result.STALE, h.engine.request(b, delayed));
        assertEquals(Result.NOT_READY, h.portal(a));
        assertTrue(h.v(a).party().players().stream().noneMatch(Member::ready));
        assertEquals(Result.OK, h.act(a, Verb.INVITE, c, EMPTY, 0));
        h.tick(h.rules.inviteTimeout());
        assertEquals(Result.NO_INVITE, h.act(c, Verb.JOIN, a, EMPTY, 0));
        h.join(a, c);
        h.arrive(h.d);
        h.arrive(h.e);
        assertEquals(Result.OK, h.act(a, Verb.INVITE, h.e, EMPTY, 0));
        h.join(a, h.d);
        assertEquals(Result.FULL, h.act(h.e, Verb.JOIN, a, EMPTY, 0));
        assertEquals(Result.FULL, h.act(a, Verb.INVITE, h.e, EMPTY, 0));
        assertEquals(4, h.v(a).party().players().size());
        assertNotEquals(h.v(h.e).party().partyId(), h.v(a).party().partyId());
        h.ok(a, Verb.LEAVE);
        assertEquals(b, h.v(b).party().leaderId());
        assertEquals(1, h.v(a).party().players().size());
        h.ok(a, Verb.EXIT);
        assertFalse(h.engine.joined(a));
    }

    @Test void directoryShowsInvitablePlayersAndIncomingLeadersOnly() {
        h.group(List.of(a, b));
        h.group(List.of(c, h.d));
        h.arrive(h.e);
        h.open(a, Panel.DIRECTORY);
        assertEquals(List.of(h.e), h.v(a).party().contacts().stream().map(Contact::id).toList());
        assertEquals(Result.OK, h.act(a, Verb.INVITE, h.e, EMPTY, 0));
        h.open(h.e, Panel.DIRECTORY);
        var contacts = h.v(h.e).party().contacts();
        assertEquals(1, contacts.size());
        assertTrue(contacts.getFirst().invitedMe());
        assertEquals(a, contacts.getFirst().id());
        assertEquals(Result.OK, h.act(h.e, Verb.JOIN, a, EMPTY, 0));
        assertTrue(h.v(a).party().contacts().isEmpty());
    }

    @Test void openDirectoryTracksArrivalsAndInviteTimeoutWithoutChangingReadiness() {
        h.group(List.of(a));
        h.open(a, Panel.DIRECTORY);
        long revision = h.v(a).revision();
        h.arrive(b);
        h.tick(20);
        assertEquals(1, h.v(a).party().contacts().size());
        assertEquals(revision, h.v(a).revision());
        assertEquals(Phase.READY, h.v(a).run().phase());
        assertEquals(Result.OK, h.act(a, Verb.INVITE, b, EMPTY, 0));
        assertTrue(h.v(b).party().contacts().stream().anyMatch(Contact::invitedMe));
        long invited = h.v(a).revision();
        assertEquals(List.of(b), h.v(a).options().stream().map(Option::target).toList());
        assertFalse(h.v(a).options().getFirst().enabled());
        h.open(b, Panel.DIRECTORY);
        assertTrue(h.v(b).options().isEmpty());
        h.open(b, Panel.PARTY);
        h.tick(h.rules.inviteTimeout());
        assertFalse(h.v(b).party().contacts().stream().anyMatch(Contact::invitedMe));
        assertTrue(h.v(a).options().isEmpty());
        assertEquals(invited, h.v(a).revision());
        assertEquals(Phase.READY, h.v(a).run().phase());
        h.engine.disconnect(b);
        h.tick(20);
        assertTrue(h.v(a).party().contacts().isEmpty());
    }

    @Test void merchantRaceAfterSharedRouteKeepsTwoViewsConsistent() {
        h.start(2);
        assertTrue(h.ctx(a).wallet().credit(UUID.randomUUID(), 5));
        h.clear(a);
        h.open(b, Panel.ROUTE);
        assertTrue(h.v(a).run().route().isEmpty());
        int merchant = h.next(a);
        assertEquals(h.v(a).run().route(), h.v(b).run().route());
        assertEquals(Result.FORBIDDEN, h.act(b, Verb.SELECT_NODE, merchant));
        h.choose(a, merchant);
        h.clearApproach(a);
        h.open(a, Panel.SHOP);
        h.open(b, Panel.SHOP);
        var offer = id("test_offer");
        var first = h.v(b).intent(Verb.BUY, NONE, offer, 0);
        var late = h.v(a).intent(Verb.BUY, NONE, offer, 0);
        assertEquals(Result.OK, h.send(b, first));
        assertEquals(Result.STALE, h.send(a, late));
        assertEquals(Result.DUPLICATE, h.send(b, first));
        assertEquals(1, h.grants);
        for (var player : List.of(a, b)) {
            assertEquals(0, h.v(player).run().wallet());
            assertTrue(h.v(player).run().route().isEmpty());
        }
        h.progress(a);
        assertEquals(NodeType.FINAL_BOSS, h.ctx(b).type());
        assertTrue(h.ctx(b).complete());
        h.engine.tick();
        for (var player : List.of(a, b)) {
            assertEquals(Result.VICTORY, h.v(player).result());
            assertTrue(h.inLobby.contains(player));
        }
    }

    @Test void repeatRestIsHiddenAndRejectedButReachableViaAnotherBranch() {
        // Seed 1 previously had REST 3 -> REST 7 -> REST 10, with no other entrance to 10.
        var run = new EngineHarness(false);
        run.seed = 1;
        run.start(2);
        run.clear(run.a);
        run.open(run.a, Panel.ROUTE);
        run.choose(run.a, 3);
        assertEquals(NodeType.REST, run.ctx(run.a).type());
        run.clear(run.a);
        run.open(run.a, Panel.ROUTE);
        run.open(run.b, Panel.ROUTE);
        var route = run.v(run.a).run().route();
        assertEquals(route, run.v(run.b).run().route());
        assertFalse(route.get(7).available());
        assertNull(route.get(7).type());
        assertTrue(route.get(4).edges().contains(7));
        assertEquals(Result.INVALID, run.act(run.a, Verb.SELECT_NODE, 7));
        assertEquals(2, run.arenas.size());
        run.choose(run.a, 6);
        run.clearApproach(run.a);
        assertEquals(NodeType.CHEST_SILVER, run.ctx(run.a).type());
        assertTrue(run.ctx(run.a).complete());
        run.engine.tick();
        for (var player : List.of(run.a, run.b)) {
            var reward = run.v(player).options().getFirst().id();
            assertEquals(Result.OK, run.act(player, Verb.REWARD, NONE, reward, 0));
        }
        run.engine.tick();
        run.open(run.a, Panel.ROUTE);
        run.choose(run.a, 10);
        assertEquals(NodeType.REST, run.ctx(run.b).type());
    }

    @Test void forgedRouteAndSecondPortalCannotStartTwoTransitions() {
        h.start(2);
        var room = h.arenas.getFirst();
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.SELECT_NODE, 1));
        h.clear(a);
        assertEquals(Set.of(a,b), room.portals);
        h.open(b, Panel.ROUTE);
        h.open(a, Panel.ROUTE);
        assertEquals(h.v(a).run().route(), h.v(b).run().route());
        assertEquals(Result.FORBIDDEN, h.act(b, Verb.SELECT_NODE, 1));
        assertEquals(Result.INVALID, h.act(a, Verb.SELECT_NODE, 2));
        h.tooFar.add(a);
        assertEquals(Result.TOO_FAR, h.act(a, Verb.SELECT_NODE, 1));
        h.tooFar.clear();
        var cmd = h.v(a).intent(Verb.SELECT_NODE, NONE, EMPTY, 1);
        var racing = h.v(a).intent(Verb.SELECT_NODE, NONE, EMPTY, 1);
        assertEquals(Result.OK, h.engine.request(a, cmd));
        assertEquals(Result.STALE, h.engine.request(a, racing));
        assertEquals(Result.DUPLICATE, h.engine.request(a, cmd));
        assertTrue(room.portals.isEmpty());
        assertEquals(2, h.arenas.size());
        h.engine.tick();
        assertTrue(room.closed);
        assertEquals(h.ctx(a).nodeId(), h.ctx(b).nodeId());
    }

    @Test void firstArrivalInActiveNodeStartsOnceWithoutResumingAnAbsentFighter() {
        h.group(List.of(a, b));
        h.throughGate(a);
        h.engine.disconnect(b);
        h.engine.tick();
        h.login(b);
        assertEquals(1, h.starts.get(b));
        assertFalse(h.reconnects.containsKey(b));
        h.engine.disconnect(b);
        h.login(b);
        assertEquals(1, h.starts.get(b));
        assertEquals(1, h.reconnects.get(b));
    }

    @ParameterizedTest @ValueSource(booleans = {true, false})
    void firstArrivalAfterObjectiveWaitsForActiveNode(boolean resolving) {
        h.group(List.of(a,b));
        h.throughGate(a);
        h.engine.disconnect(b);
        h.engine.tick();
        var id = h.ctx(a).runId();
        assertTrue(h.ctx(a).complete());
        if (resolving) h.login(b);
        h.engine.tick();
        if (!resolving) h.login(b);
        assertEquals(Phase.ROUTE_SELECTION, h.v(b).run().phase());
        assertEquals(id, h.v(b).run().runId());
        assertFalse(h.starts.containsKey(b));
        assertFalse(h.reconnects.containsKey(b));
        h.open(b, Panel.ROUTE);
        h.choose(a, h.next(a));
        assertEquals(id, h.ctx(b).runId());
        assertEquals(1, h.starts.get(b));
        assertEquals(STARTER, h.game.snapshot(h.ctx(b), b).weaponId());
    }

    @Test void reconnectDuringTransitionRebindsExistingFighterOnce() {
        h.start(2);
        var id = h.ctx(b).runId();
        h.clear(a);
        h.nextStatus = Platform.Status.PREPARING;
        assertEquals(Result.OK, h.act(a, Verb.SELECT_NODE, h.next(a)));
        h.engine.disconnect(a);
        h.login(a);
        assertEquals(Panel.TRAVEL, h.v(a).panel());
        assertEquals(b, h.v(a).party().leaderId());
        h.arenas.getLast().status = Platform.Status.READY;
        h.engine.tick();
        assertEquals(id, h.ctx(a).runId());
        assertEquals(1, h.starts.get(a));
        assertEquals(1, h.reconnects.get(a));
        assertFalse(h.reconnects.containsKey(b));
    }

    @ParameterizedTest @ValueSource(booleans = {false, true})
    void completedPreparationWaitsForReconnectWithoutTimingOut(boolean nextNode) {
        h.group(List.of(a));
        h.throughGate(a);
        if (nextNode) {
            h.engine.tick();
            h.clear(a);
            assertEquals(Result.OK, h.act(a, Verb.SELECT_NODE, h.next(a)));
        }
        var run = h.v(a).run().runId();
        var target = h.arenas.getLast();
        target.status = Platform.Status.PREPARING;
        h.engine.disconnect(a);
        h.tick(5);
        target.status = Platform.Status.READY;
        h.tick(h.rules.reconnectTimeout() - 6);
        assertFalse(target.closed);
        assertEquals(nextNode ? 1 : 0, h.starts.getOrDefault(a, 0));
        h.login(a);
        assertEquals(Panel.TRAVEL, h.v(a).panel());
        h.engine.tick();
        assertEquals(Phase.ACTIVE_NODE, h.v(a).run().phase());
        assertEquals(run, h.v(a).run().runId());
        assertEquals(nextNode ? 1 : 0, h.ctx(a).nodeId());
        assertEquals(1, h.starts.get(a));
        assertEquals(nextNode ? 1 : 0, h.reconnects.getOrDefault(a, 0));
        if (nextNode) assertTrue(h.arenas.getFirst().closed);
    }

    @Test void stalledPreparationStillTimesOutWhileEveryoneIsOffline() {
        h.group(List.of(a));
        h.nextStatus = Platform.Status.PREPARING;
        h.throughGate(a);
        h.engine.disconnect(a);
        h.tick(h.rules.prepareTimeout());
        assertTrue(h.arenas.getFirst().closed);
        h.login(a);
        assertEquals(Result.TIMEOUT, h.v(a).result());
        assertEquals(Panel.RESULT, h.v(a).panel());
        assertTrue(h.starts.isEmpty());
    }

    @Test void preparedArenaNeverStartsAfterTheLastSeatExpires() {
        h.group(List.of(a));
        h.throughGate(a);
        h.engine.disconnect(a);
        h.tick(h.rules.reconnectTimeout() - 1);
        assertFalse(h.arenas.getFirst().closed);
        h.engine.tick();
        assertTrue(h.arenas.getFirst().closed);
        h.login(a);
        assertEquals(Result.DEFEAT, h.v(a).result());
        assertTrue(h.starts.isEmpty());
        assertTrue(h.engine.current(a).isEmpty());
    }

    @Test void reconnectTransfersLeaderWithoutAFreshStarter() {
        h.start(3);
        UUID id = h.ctx(a).runId();
        assertTrue(h.ctx(a).wallet().credit(UUID.randomUUID(), 18));
        h.engine.disconnect(a);
        assertEquals(b, h.v(b).party().leaderId());
        h.progress(b);
        h.login(a);
        assertEquals(id, h.ctx(a).runId());
        assertEquals(18, h.v(a).run().wallet());
        assertEquals(1, h.starts.get(a));
        assertEquals(b, h.v(a).party().leaderId());
        for (var player : List.of(a,b,c)) h.engine.disconnect(player);
        h.tick(h.rules.reconnectTimeout() + 1);
        h.login(a);
        assertTrue(h.engine.current(a).isEmpty());
        assertTrue(h.arenas.stream().allMatch(s -> s.closed));
    }

    @ParameterizedTest @ValueSource(booleans = {false, true})
    void personalResultMatchesUnlockOnEitherSideOfReconnectDeadline(boolean expired) {
        h.start(2);
        h.progress(a);
        h.progress(a);
        assertEquals(NodeType.FINAL_BOSS, h.ctx(a).type());
        var run = h.ctx(a).runId();
        h.engine.disconnect(b);
        h.tick(h.rules.reconnectTimeout() - (expired ? 0 : 1));
        h.login(b);
        assertEquals(run, h.v(b).run().runId());
        assertEquals(expired, h.spectators.contains(b));
        assertEquals(!expired, h.engine.current(b).isPresent());
        assertEquals(1, h.starts.get(b));
        assertTrue(h.ctx(a).complete());
        h.engine.tick();

        assertEquals(Result.VICTORY, h.v(a).result());
        assertFalse(h.v(a).message().isBlank());
        assertEquals(1, h.read(a).relics().size());
        assertEquals(Panel.RESULT, h.v(b).panel());
        assertEquals(expired, h.read(b).relics().isEmpty());
        if (expired) {
            assertTrue(h.v(b).message().isBlank(), "A spectator must not see an unlock missing from their profile");
            assertEquals(Result.DISCONNECTED, h.v(b).result());
        } else {
            assertEquals(h.v(a).message(), h.v(b).message());
            assertEquals(Result.VICTORY, h.v(b).result());
            assertEquals(h.read(a).relics(), h.read(b).relics());
        }
        assertTrue(h.spectators.isEmpty());
        assertTrue(h.inLobby.containsAll(List.of(a, b)));
        assertEquals(Result.OK, h.act(a, Verb.READY, 1));
        assertEquals(Result.OK, h.act(b, Verb.READY, 1));
        h.throughGate(a);
        h.engine.tick();
        assertNotEquals(run, h.ctx(b).runId());
        assertEquals(h.ctx(a).runId(), h.ctx(b).runId());
        assertEquals(2, h.starts.get(b));
        assertEquals(0, h.v(b).run().wallet());
    }

    @Test void twoRunsNeverShareMembershipMoneyOrEntities() {
        h.start(2);
        h.group(List.of(c,h.d));
        h.throughGate(c);
        h.engine.tick();
        assertNotEquals(h.ctx(a).runId(), h.ctx(c).runId());
        assertFalse(h.ctx(a).alive(c));
        assertFalse(h.ctx(c).revivals().lethal(a));
        var id = UUID.randomUUID();
        assertTrue(h.ctx(a).wallet().credit(id, 12));
        assertTrue(h.ctx(c).wallet().credit(id, 6));
        assertEquals(12, h.ctx(a).wallet().balance());
        assertEquals(6, h.ctx(c).wallet().balance());
        assertEquals(Result.FORBIDDEN, h.engine.request(a, h.v(c).intent(Verb.BUY, NONE, EMPTY, 0)));
        var fakeRun = new Intent(Verb.BUY, UUID.randomUUID(), h.v(a).party().partyId(), h.ctx(c).runId(), 0,
                h.v(a).revision(), NONE, EMPTY, 0);
        assertEquals(Result.STALE, h.engine.request(a, fakeRun));
        h.engine.lethal(a);
        h.engine.lethal(b);
        h.engine.tick();
        assertEquals(Result.DEFEAT, h.v(a).result());
        assertTrue(h.arenas.getFirst().closed);
        assertFalse(h.arenas.getLast().closed);
        assertEquals(6, h.ctx(c).wallet().balance());
    }

    @Test void rejectedArenaAndTimeoutNeverStrandPlayers() {
        h.group(List.of(a));
        h.rejectReserve = true;
        assertEquals(Result.NO_SPACE, h.portal(a));
        h.rejectReserve = false;
        h.nextStatus = Platform.Status.PREPARING;
        h.throughGate(a);
        h.tick(h.rules.prepareTimeout());
        assertEquals(Result.TIMEOUT, h.v(a).result());
        assertTrue(h.arenas.getFirst().closed);
        assertTrue(h.inLobby.contains(a));
        assertTrue(h.starts.isEmpty());
    }

    @Test void failureAndWipeHavePriorityOverLaterActions() {
        h.start(1);
        var ctx = h.ctx(a);
        assertTrue(ctx.complete());
        assertTrue(ctx.revivals().lethal(a));
        assertFalse(ctx.wallet().credit(UUID.randomUUID(), 100));
        assertFalse(ctx.revivals().carrierKilled(UUID.randomUUID()));
        h.engine.tick();
        assertEquals(Result.DEFEAT, h.v(a).result());
        assertTrue(h.read(a).relics().isEmpty());
        assertTrue(h.spectators.isEmpty());
        assertTrue(h.inLobby.contains(a));
    }

    @Test void deathDuringTravelCleansBothReservations() {
        h.start(1);
        h.clear(a);
        int target = h.next(a);
        h.nextStatus = Platform.Status.PREPARING;
        assertEquals(Result.OK, h.act(a, Verb.SELECT_NODE, target));
        assertEquals(2, h.arenas.size());
        h.engine.lethal(a);
        h.engine.tick();
        assertTrue(h.arenas.stream().allMatch(s -> s.closed));
        assertEquals(Result.DEFEAT, h.v(a).result());
    }
}
