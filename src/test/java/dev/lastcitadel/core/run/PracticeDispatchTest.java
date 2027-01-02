package dev.lastcitadel.core.run;

import dev.lastcitadel.core.profile.ProfileData;
import io.netty.handler.codec.DecoderException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import net.minecraft.resources.ResourceLocation;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.fixture.FixtureGameplay.TEST_CLASS;
import static org.junit.jupiter.api.Assertions.*;

final class PracticeDispatchTest {
    private record Command(UUID actor, Verb verb, int slot) {}
    private final Map<UUID, BooleanSupplier> leases = new HashMap<>();
    private final List<Command> accepted = new ArrayList<>();
    private final EngineHarness h = new EngineHarness(true, new ProfileData(), new RunEngine.Practice() {
        @Override public void update(UUID id, ResourceLocation role, BooleanSupplier eligible) {
            assertEquals(TEST_CLASS, role);
            if (eligible.getAsBoolean()) leases.putIfAbsent(id, eligible);
        }
        @Override public void close(UUID id) { leases.remove(id); }
        @Override public Result act(UUID id, Verb verb, int slot) {
            var lease = leases.get(id);
            if (lease == null || !lease.getAsBoolean()) return Result.WRONG_PHASE;
            accepted.add(new Command(id, verb, slot));
            return verb == Verb.WEAPON && slot == 1 ? Result.UNAVAILABLE : Result.OK;
        }
    });
    private final UUID a = h.a, b = h.b;

    private void both() {
        h.group(List.of(a, b));
        h.ok(a, Verb.CLOSE);
        h.ok(b, Verb.CLOSE);
        h.engine.tick();
        assertEquals(2, leases.size());
    }

    @Test void noImplicitClassAndNoInputWhileAMenuIsOpen() {
        h.arrive(a);
        h.ok(a, Verb.CLOSE);
        h.engine.tick();
        assertTrue(leases.isEmpty());
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.ABILITY, 0));
        assertEquals(Result.INVALID, h.act(a, Verb.SELECT_CLASS, NONE, id("unknown"), 0));
        assertEquals(Result.OK, h.act(a, Verb.SELECT_CLASS, NONE, TEST_CLASS, 0));
        h.engine.tick();
        assertTrue(leases.isEmpty());
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.WEAPON, 0));
        h.ok(a, Verb.CLOSE);
        assertEquals(Result.WRONG_PHASE, h.act(a, Verb.WEAPON, 0));
        h.engine.tick();
        assertTrue(leases.get(a).getAsBoolean());
        h.open(a, Panel.CLASS);
        assertTrue(leases.isEmpty());
        assertTrue(accepted.isEmpty());
    }

    @Test void peerUsesNormalRequestWindowAndNeverPublishesMeasurementsToLeader() {
        both();
        var other = h.v(a);
        var original = h.v(b);
        var cast = original.intent(Verb.ABILITY, NONE, EMPTY, 1);
        assertEquals(Result.OK, h.send(b, cast));
        assertEquals(Result.DUPLICATE, h.send(b, cast));
        assertEquals(Result.UNAVAILABLE, h.act(b, Verb.WEAPON, 1));
        assertEquals(Result.OK, h.act(b, Verb.WEAPON, 0));
        assertEquals(List.of(new Command(b, Verb.ABILITY, 1), new Command(b, Verb.WEAPON, 1),
                new Command(b, Verb.WEAPON, 0)), accepted);
        assertSame(other, h.v(a));
        assertEquals(original.revision(), h.v(b).revision());
        assertEquals(original.party(), h.v(b).party());
        assertEquals(original.run(), h.v(b).run());
        assertTrue(h.v(b).options().isEmpty());
        assertTrue(h.starts.isEmpty());
    }

    @Test void rejectsForeignTargetsKeysInventedSlotsAndStaleOrForeignEnvelopes() {
        both();
        for (var verb : List.of(Verb.ABILITY, Verb.WEAPON)) {
            assertEquals(Result.INVALID, h.act(b, verb, a, EMPTY, 0));
            assertEquals(Result.INVALID, h.act(b, verb, NONE, id("reset"), 0));
            assertEquals(Result.INVALID, h.act(b, verb, -1));
            assertEquals(Result.INVALID, h.act(b, verb, 2));
            UUID party = h.v(b).party().partyId();
            long rev = h.v(b).revision();
            var noId = new Intent(verb, NONE, party, NONE, -1, rev, NONE, EMPTY, 0);
            assertThrows(DecoderException.class, () -> h.send(b, noId));
            assertEquals(Result.INVALID, h.engine.request(b, noId));
            assertEquals(Result.FORBIDDEN, h.send(b, new Intent(verb, UUID.randomUUID(), a, NONE, -1, rev, NONE, EMPTY, 0)));
            assertEquals(Result.STALE, h.send(b, new Intent(verb, UUID.randomUUID(), party, a, -1, rev, NONE, EMPTY, 0)));
            assertEquals(Result.STALE, h.send(b, new Intent(verb, UUID.randomUUID(), party, NONE, 0, rev, NONE, EMPTY, 0)));
            assertEquals(Result.STALE, h.send(b, new Intent(verb, UUID.randomUUID(), party, NONE, -1, rev - 1, NONE, EMPTY, 0)));
        }
        assertTrue(accepted.isEmpty());
    }

    @Test void rateLimitCannotFallThroughToGameplay() {
        both();
        for (int i = 0; i < 36; i++) h.act(b, Verb.ABILITY, 0);
        int count = accepted.size();
        assertTrue(count > 0 && count <= 32);
        assertEquals(Result.RATE_LIMIT, h.act(b, Verb.WEAPON, 0));
        assertEquals(count, accepted.size());
        h.engine.tick();
        assertEquals(Result.OK, h.act(b, Verb.WEAPON, 0));
        assertEquals(count + 1, accepted.size());
    }

    @Test void removeAllLoansBeforeFirstReservationEvenIfLoadingFails() {
        both();
        var first = leases.get(b);
        h.onReserve = () -> {
            assertTrue(leases.isEmpty(), "A loan survived into Journey.prepare");
            assertFalse(first.getAsBoolean(), "A transition may not issue new permissions");
        };
        h.rejectReserve = true;
        assertEquals(Result.NO_SPACE, h.portal(a));
        assertTrue(leases.isEmpty());
        h.engine.tick();
        assertEquals(2, leases.size());
        h.rejectReserve = false;
        h.throughGate(a);
        assertTrue(leases.isEmpty());
        assertEquals(Result.WRONG_PHASE, h.act(b, Verb.ABILITY, 0));
        h.engine.tick();
        assertEquals(Map.of(a, 1, b, 1), h.starts);
        assertEquals(Result.UNAVAILABLE, h.act(b, Verb.WEAPON, 1));
        assertEquals(Result.UNAVAILABLE, h.act(a, Verb.ABILITY, 0));
        assertTrue(accepted.isEmpty());
        assertTrue(leases.isEmpty());
    }

    @Test void personalRevocationOnClassConfirmationLeaveDisconnectAndExit() {
        both();
        var first = leases.get(b);
        assertEquals(Result.OK, h.act(b, Verb.SELECT_CLASS, NONE, TEST_CLASS, 0));
        assertFalse(leases.containsKey(b));
        assertTrue(leases.containsKey(a));
        h.ok(b, Verb.CLOSE);
        h.engine.tick();
        assertNotSame(first, leases.get(b));
        var sameParty = leases.get(b);
        h.ok(b, Verb.LEAVE);
        h.ok(b, Verb.CLOSE);
        h.engine.tick();
        assertFalse(sameParty.getAsBoolean());
        assertTrue(leases.containsKey(b));
        h.engine.disconnect(b);
        assertFalse(leases.containsKey(b));
        assertEquals(Result.FORBIDDEN, h.engine.request(b, Intent.sync()));
        h.login(b);
        h.engine.tick();
        assertFalse(leases.containsKey(b));
        h.ok(b, Verb.CLOSE);
        h.engine.tick();
        assertTrue(leases.containsKey(b));
        h.ok(b, Verb.EXIT);
        assertFalse(leases.containsKey(b));
        assertTrue(h.engine.lethal(a));
        assertTrue(leases.isEmpty());
        h.engine.tick();
        assertTrue(leases.containsKey(a));
        h.engine.stop();
        assertTrue(leases.isEmpty());
    }
}
