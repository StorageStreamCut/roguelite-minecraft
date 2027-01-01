package dev.lastcitadel.gameplay.tavern;

import java.io.IOException;
import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.Tag;
import net.minecraft.world.phys.Vec3;
import org.junit.jupiter.api.Test;
import dev.lastcitadel.gameplay.tavern.FloorPlan.Place;
import static org.junit.jupiter.api.Assertions.*;

final class CopperStarTest {
    @Test void allSixHaveSeparateFeetAndOneSharedVoicePerPerson() {
        var scene = new CopperStar(0, 494154);
        assertEquals(6, scene.people.size());
        assertEquals(6, Arrays.stream(Role.values()).map(role -> role.uuid).distinct().count());
        assertEquals("Хольт", DialogueBook.name(Role.HOLT));
        assertEquals("Яра", DialogueBook.name(Role.YARA));
        assertEquals(28, DialogueBook.BOOK.entries.size());
        var positions = new EnumMap<Role, Vec3>(Role.class);
        var voices = new EnumMap<Role, Long>(Role.class);
        var lastLine = new EnumMap<Role, String>(Role.class);
        var stops = new EnumMap<Role, Set<Place>>(Role.class);
        var activities = EnumSet.noneOf(Gesture.Kind.class);
        var actions = EnumSet.noneOf(Motion.Kind.class);
        var audience = new ArrayList<Conversations.Visitor>();
        for (int i = 0; i < 4; ++i) audience.add(new Conversations.Visitor(new UUID(0, i + 1),
                new Vec3(-2, 82.62, 30 + .18*i), p -> true));
        for (long tick = 0; tick < 11600; ++tick) {
            scene.tick(tick, tick % 1300 < 840 ? audience : List.of());
            int bubbles = 0;
            for (var actor : scene.people.values()) {
                var role = actor.role;
                var motion = actor.motion;
                var gesture = actor.gesture;
                actions.add(motion.kind());
                Vec3 feet = actor.feet(tick);
                Vec3 last = positions.put(role, feet);
                if (last != null) assertTrue(feet.distanceTo(last) < .095, () -> role + " jumped: " + motion);
                if (motion.settled()) stops.computeIfAbsent(role, k -> EnumSet.noneOf(Place.class)).add(actor.place());
                if (motion.sitting()) assertEquals(role, scene.seats.get(actor.place()));
                if (motion.start() == tick) {
                    var copy = Motion.unpack(motion.pack());
                    assertEquals(motion, copy);
                    assertEquals(motion.feet(role, tick + .5), copy.feet(role, tick + .5));
                }
                if (!gesture.active(tick)) continue;
                activities.add(gesture.kind());
                assertTrue(motion.settled());
                if (gesture.start() == tick) assertEquals(gesture, Gesture.unpack(gesture.pack()));
                if (!gesture.speaking()) continue;
                ++bubbles;
                if (gesture.start() == tick) {
                    Long old = voices.put(role, tick);
                    assertTrue(old == null || tick - old >= 160);
                    assertNotEquals(lastLine.put(role, gesture.words()), gesture.words());
                    assertTrue(gesture.words().length() <= 64 && gesture.ticks() >= 56 && gesture.ticks() <= 80);
                }
            }
            assertTrue(bubbles <= 2);
            positions.forEach((role, p) -> positions.forEach((other, q) -> {
                if (role.ordinal() < other.ordinal()) assertFalse(p.closerThan(q, .72),
                        () -> role + " at " + p + " intersects " + other + " at " + q);
            }));
        }
        stops.forEach((role, visited) -> assertTrue(visited.size() >= 3, role + " " + visited));
        assertEquals(6, stops.size());
        assertEquals(EnumSet.allOf(Motion.Kind.class), actions);
        assertTrue(activities.containsAll(List.of(Gesture.Kind.TALK, Gesture.Kind.LISTEN,
                Gesture.Kind.SIP, Gesture.Kind.TOAST, Gesture.Kind.LADLE)));
    }

    @Test void aWallPreventsGreetingsAndExtraVisitorsCannotMultiplyLines() {
        var hidden = new CopperStar(0, 123);
        var alone = new CopperStar(0, 123);
        var player = new Conversations.Visitor(new UUID(1,1), new Vec3(-4, 82.5, 30), point -> false);
        for (long tick = 0; tick < 1200; tick++) {
            hidden.tick(tick, List.of(player));
            alone.tick(tick, List.of());
            for (Role role : Role.values()) {
                assertEquals(alone.people.get(role).gesture, hidden.people.get(role).gesture);
                assertEquals(alone.people.get(role).motion, hidden.people.get(role).motion);
            }
        }
        int greetings = 0;
        for (int seed = 0; seed < 16; ++seed) {
            var scene = new CopperStar(0, seed);
            var visitors = new ArrayList<Conversations.Visitor>();
            for (int j = 0; j < 4; j++) visitors.add(new Conversations.Visitor(new UUID(seed,j),
                    new Vec3(-4.3, 82.6, 30.5), pos -> true));
            scene.tick(0, visitors);
            var lines = scene.people.values().stream().filter(a -> a.gesture.speaking()).toList();
            assertTrue(lines.size() <= 1);
            if (!lines.isEmpty()) ++greetings;
        }
        assertTrue(greetings > 0 && greetings < 16, "Should both greet and ignore");
    }

    @Test void routesUseTheApprovedStairsAndDoNotWalkThroughDiningFurniture() throws IOException {
        var blocks = new HashMap<BlockPos, String>();
        try (var stream = getClass().getResourceAsStream("/data/lastcitadel/structure/citadel/tidewatch.nbt")) {
            assertNotNull(stream);
            var nbt = NbtIo.readCompressed(stream, NbtAccounter.create(192L << 20));
            var cells = nbt.getList("blocks", Tag.TAG_COMPOUND);
            var palette = nbt.getList("palette", Tag.TAG_COMPOUND);
            for (int i = 0; i < cells.size(); ++i) {
                var cell = cells.getCompound(i);
                var p = cell.getList("pos", Tag.TAG_INT);
                if (p.getInt(2) < 154) continue;
                blocks.put(new BlockPos(p.getInt(0)-72, p.getInt(1)+74, p.getInt(2)-143),
                        palette.getCompound(cell.getInt("state")).getString("Name"));
            }
        }
        var problems = new LinkedHashSet<String>();
        for (Role role : Role.values()) {
            var route = role.route;
            for (int i = 0; i < route.length; ++i) for (int stride = 1; stride <= 2; ++stride) {
                Place from = route[i], to = route[(i+stride) % route.length];
                if (stride == 2 && (i + 2 >= route.length || route[i+1].seat)) continue;
                var path = FloorPlan.between(from, to);
                for (double d = 0; d <= path.length; d += .1) {
                    var p = BlockPos.containing(path.at(d));
                    boolean stairs = p.getX() == 9 && p.getZ() >= 25 && p.getZ() <= 32;
                    var item = blocks.get(p);
                    boolean seat = "lastcitadel:bar_stool".equals(item)
                            && (from.seat && d < .95 || to.seat && path.length - d < .95);
                    if (item != null && !seat && !(stairs && item.equals("minecraft:dark_oak_stairs"))
                            || blocks.containsKey(p.above()) || !stairs && !blocks.containsKey(p.below()))
                        problems.add(from + "→" + to + " " + p.toShortString() + " " + item + " head=" + blocks.get(p.above()));
                }
            }
        }
        assertTrue(problems.isEmpty(), String.join("\n", problems));
    }
}
