package dev.lastcitadel.contract;

import dev.lastcitadel.core.net.Payloads.Command;
import dev.lastcitadel.core.net.Payloads.Snapshot;
import dev.lastcitadel.fixture.FixtureContext;
import dev.lastcitadel.fixture.FixtureGameplay;
import io.netty.buffer.Unpooled;
import io.netty.handler.codec.DecoderException;
import io.netty.handler.codec.EncoderException;
import java.util.Collections;
import java.util.List;
import java.util.UUID;
import net.minecraft.network.FriendlyByteBuf;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class ContractTest {
    private final FriendlyByteBuf b = new FriendlyByteBuf(Unpooled.buffer());
    @AfterEach void release() { b.release(); }

    @Test void commandRoundTrip() {
        for (var verb : Verb.values()) {
            var cmd = new Command(new Intent(verb, UUID.randomUUID(), NONE, NONE, -1, 0, NONE, KINGDOM, 2));
            Command.CODEC.encode(b, cmd);
            assertEquals(cmd, Command.CODEC.decode(b));
            assertEquals(0, b.readableBytes());
        }
    }

    private Snapshot view(int players) {
        var id = UUID.randomUUID();
        var c = new CombatSnapshot(5, 10, id("test"), 12, 21, List.of(id("bleed")));
        var party = new PartySnapshot(id, id, KINGDOM, Difficulty.HARD,
                Collections.nCopies(players, new Member(id, "Тест", EMPTY, true, true, Life.ALIVE, c)), List.of());
        var run = new RunSnapshot(id, Phase.ROUTE_SELECTION, 0, 1, 2, 1, ObjectiveSnapshot.IDLE,
                List.of(new RouteNode(1, 1, NodeType.BATTLE, true, false, List.of(2, 3)),
                        new RouteNode(2, 2, null, false, false, List.of())));
        return new Snapshot(new View(id, 4, party, run, Panel.ROUTE, Result.OK, "Карта", List.of(
                new Option(id("test"), "Вариант", "Описание", EMPTY, 0, true, NONE))));
    }

    @Test void viewRoundTripWithHiddenNode() {
        Snapshot expected = view(4);
        Snapshot.CODEC.encode(b, expected);
        var decoded = Snapshot.CODEC.decode(b);
        assertEquals(expected, decoded);
        assertNull(decoded.view().run().route().getLast().type());
        assertEquals(0, b.readableBytes());
    }
    @Test void collectionLimit() {
        assertThrows(EncoderException.class, () -> Snapshot.CODEC.encode(b, view(5)));
    }
    @Test void wrongProtocolAndUnknownActionFailClosed() {
        b.writeVarInt(22);
        assertThrows(DecoderException.class, () -> Command.CODEC.decode(b));
        b.writeVarInt(SCHEMA).writeVarInt(-1);
        assertThrows(DecoderException.class, () -> Command.CODEC.decode(b));
    }
    @Test void devServicesAreSingleUse() {
        var ctx = new FixtureContext();
        var game = new FixtureGameplay();
        assertTrue(game.start(ctx, ctx.playerId));
        assertFalse(game.start(ctx, ctx.playerId));
        assertEquals(FixtureGameplay.STARTER, game.snapshot(ctx, ctx.playerId).weaponId());
        var source = UUID.randomUUID();
        assertTrue(ctx.wallet().credit(source, 10));
        assertFalse(ctx.wallet().credit(source, 10));
        assertFalse(ctx.wallet().purchase(ctx.playerId, UUID.randomUUID(), 7, () -> false));
        assertEquals(10, ctx.balance());
        assertTrue(ctx.complete());
        assertFalse(ctx.fail("duplicate"));
        assertFalse(ctx.wallet().credit(UUID.randomUUID(), 10));
    }
}
