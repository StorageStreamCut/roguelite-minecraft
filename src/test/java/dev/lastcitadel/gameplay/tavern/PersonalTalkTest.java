package dev.lastcitadel.gameplay.tavern;

import java.util.List;
import java.util.UUID;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.gameplay.tavern.Role.*;
import static org.junit.jupiter.api.Assertions.*;

final class PersonalTalkTest {
    private static final UUID FIRST = new UUID(6, 10), SECOND = new UUID(6, 20);

    @Test void sixVoicesUseOnlyAddressedLinesAndCanDecline() {
        var scene = new CopperStar(0, 781);
        for (Role role : values()) {
            int answers = 0;
            var lines = DialogueBook.BOOK.entries.values().stream().flatMap(e -> e.turns().stream())
                    .filter(t -> t.role() == role && t.addressee().equals("player"))
                    .flatMap(t -> t.variants().stream()).toList();
            var talk = new Conversations(scene.people, 120);
            for (int i = 0; i < 80; i++) {
                String text = talk.reply(0, new UUID(6, i), role).orElseThrow();
                if (text.isEmpty()) continue;
                assertTrue(lines.contains(text), text);
                answers++;
            }
            assertTrue(answers > 0);
            if (role != HOLT) assertTrue(answers < 80);
            assertFalse(scene.people.get(role).gesture.speaking());
        }
    }

    @Test void oneClickOneVisitorAndNoSharedEcho() {
        var scene = new CopperStar(0, 794);
        var talk = new Conversations(scene.people, 321);
        var firstLine = talk.reply(0, FIRST, HOLT).orElseThrow();
        assertFalse(firstLine.isEmpty());
        assertTrue(talk.reply(0, FIRST, HOLT).isEmpty());
        assertTrue(talk.reply(4, FIRST, HOLT).isEmpty());
        assertFalse(talk.reply(0, SECOND, HOLT).orElseThrow().isEmpty());
        assertEquals("", talk.reply(12, FIRST, HOLT).orElseThrow());
        var eye = new Vec3(-3.1, 82.62, 30.40);
        var guest = new Conversations.Visitor(FIRST, eye, p -> true);
        for (long tick = 0; tick < 160; ++tick) talk.update(tick, List.of(guest));
        assertEquals(Gesture.NONE, scene.people.get(HOLT).gesture);
        var next = talk.reply(160, FIRST, HOLT).orElseThrow();
        assertFalse(next.isEmpty());
        assertNotEquals(firstLine, next);
        assertEquals("", talk.reply(320, FIRST, HOLT).orElseThrow());
    }

    @Test void publicGreetingWinsAndEyeContactLeavesSpaceForClick() {
        int replies = 0;
        var point = new Vec3(-4.3, 82.6, 30.5);
        var look = FloorPlan.Place.COUNTER.feet.add(0, 1.48, 0).subtract(point).normalize();
        for (int seed = 0; seed < 32; seed++) {
            var scene = new CopperStar(0, seed);
            var ambient = new Conversations(scene.people, seed * 103L);
            ambient.update(0, List.of(new Conversations.Visitor(FIRST, point, p -> true)));
            if (scene.people.get(HOLT).gesture.speaking()) {
                assertEquals("", ambient.reply(2, FIRST, HOLT).orElseThrow());
                assertEquals("", ambient.reply(90, SECOND, HOLT).orElseThrow());
                ++replies;
            }
            var facing = new CopperStar(0, seed);
            var personal = new Conversations(facing.people, seed * 103L);
            personal.update(0, List.of(new Conversations.Visitor(FIRST, point, p -> true, look)));
            assertFalse(facing.people.get(HOLT).gesture.speaking());
            assertFalse(personal.reply(1, FIRST, HOLT).orElseThrow().isEmpty());
        }
        assertTrue(replies > 0);
    }

    @Test void readingForSeveralCyclesNeverPinsMovementSeatsOrTheSharedDialogue() {
        var baseline = new CopperStar(0, 606);
        var live = new CopperStar(0, 606);
        var here = new Conversations.Visitor(FIRST, new Vec3(-3, 82.62, 30.4), p -> false);
        var audience = List.of(here);
        int busy = 0;
        for (long tick = 0; tick < 12000; ++tick) {
            baseline.tick(tick, audience);
            live.tick(tick, audience);
            if (tick % 20 == 0) {
                Role role = values()[(int)(tick / 20) % values().length];
                var words = live.conversations.reply(tick, FIRST, role).orElseThrow();
                if (live.people.get(role).inDialogue) {
                    assertTrue(words.isEmpty());
                    ++busy;
                }
            }
            assertEquals(baseline.seats, live.seats);
            for (Role role : values()) {
                assertEquals(baseline.people.get(role).motion, live.people.get(role).motion);
                assertEquals(baseline.people.get(role).gesture, live.people.get(role).gesture);
            }
        }
        assertTrue(busy > 0, "exercise an actual NPC-NPC conversation");
        assertTrue(live.people.get(HOLT).rounds > 0);
    }
}
