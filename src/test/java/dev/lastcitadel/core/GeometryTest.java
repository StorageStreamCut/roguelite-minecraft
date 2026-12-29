package dev.lastcitadel.core;

import dev.lastcitadel.api.WorldContentManifest;
import dev.lastcitadel.core.instance.Plans;
import dev.lastcitadel.core.route.RouteGraph;
import dev.lastcitadel.fixture.Fixtures;
import java.io.StringReader;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;
import static org.junit.jupiter.api.Assertions.*;

class GeometryTest {
    private final Rules config = RulesFixture.defaults();

    @Test void allPathsGetBothOpportunitiesAndReachBoss() {
        var seen = EnumSet.noneOf(NodeType.class);
        var distinct = new HashSet<Integer>();
        for (long seed = 0; seed < 2000; seed++) {
            var graph = RouteGraph.generate(seed, config);
            assertEquals(graph, RouteGraph.generate(seed, config));
            distinct.add(graph.hashCode());
            int size = graph.nodes().size();
            int[] guaranteed = new int[size];
            java.util.Arrays.fill(guaranteed, 3);
            guaranteed[0] = 0;
            var reached = new HashSet<Integer>(Set.of(0));
            for (var n : graph.nodes()) {
                seen.add(n.kind());
                assertTrue(reached.contains(n.id()));
                int offer = 0;
                for (int id : n.edges()) {
                    var next = graph.node(id);
                    assertEquals(n.layer() + 1, next.layer());
                    assertTrue(graph.allows(n.id(), id));
                    assertFalse(graph.allows(id, n.id()));
                    reached.add(id);
                    if (next.kind() == NodeType.MERCHANT) offer |= 1;
                    if (next.kind() == NodeType.REST) offer |= 2;
                }
                for (int id : n.edges()) guaranteed[id] &= guaranteed[n.id()] | offer;
                if (n.kind() != NodeType.FINAL_BOSS) assertFalse(n.edges().isEmpty());
            }
            assertEquals(size, reached.size());
            assertEquals(3, guaranteed[size - 1], "seed " + seed);
            assertEquals(8, graph.nodes().getLast().layer());
            assertFalse(graph.allows(0, size - 1));
            assertFalse(graph.allows(-1, 0));
        }
        assertEquals(EnumSet.allOf(NodeType.class), seen);
        assertTrue(distinct.size() > 1990);
    }

    @Test void noFutureOrRejectedKindInClientView() {
        var graph = RouteGraph.generate(510, config);
        var path = new ArrayList<Integer>();
        path.add(0);
        while (true) {
            var node = graph.node(path.getLast());
            for (var v : graph.visible(path)) {
                assertEquals(node.edges().contains(v.id()), v.available());
                assertEquals(path.contains(v.id()), v.visited());
                if (v.available() || v.visited() || v.id() == graph.nodes().size() - 1)
                    assertEquals(graph.node(v.id()).kind(), v.type());
                else assertNull(v.type());
            }
            if (node.edges().isEmpty()) break;
            path.add(node.edges().getFirst());
        }
    }

    @Test void rotationsAndRoomsRemainConnected() {
        var manifest = Fixtures.manifest();
        var counts = new HashSet<Integer>();
        var orientations = new HashSet<Integer>();
        var origin = new Point(1024, 80, 0);
        for (long seed = 0; seed < 256; seed++) {
            var p = Plans.dungeon(manifest, origin, NodeType.BATTLE, seed, config, false);
            assertEquals(p, Plans.dungeon(manifest, origin, NodeType.BATTLE, seed, config, false));
            counts.add(p.rooms().size());
            assertTrue(p.contains(p.spawn()));
            assertEquals(Role.START, p.rooms().getFirst().template().role());
            assertEquals(Role.OBJECTIVE, p.rooms().getLast().template().role());
            for (int i = 0; i < p.rooms().size(); i++) {
                var a = p.rooms().get(i);
                orientations.add(a.rotation());
                for (var m : a.markers()) assertTrue(Plans.bounds(a).contains(m.at()));
                for (int j = 0; j < i; j++) assertFalse(Plans.bounds(a).overlaps(Plans.bounds(p.rooms().get(j))));
                if (i == 0) continue;
                var prev = p.rooms().get(i - 1);
                boolean linked = false;
                for (Door d : prev.template().doors()) for (Door e : a.template().doors()) {
                    Door out = Plans.door(prev, d), in = Plans.door(a, e);
                    if (out.at().plus(Plans.outward(out.face())).equals(in.at())) {
                        assertEquals((in.face().ordinal() + 2) % 4, out.face().ordinal());
                        assertEquals(in.socket(), out.socket());
                        linked = true;
                    }
                }
                assertTrue(linked);
            }
        }
        assertEquals(Set.of(4,5,6,7), counts);
        assertEquals(Set.of(0,1,2,3), orientations);
        for (var kind : NodeType.values()) {
            var plan = Plans.dungeon(manifest, origin, kind, 101, config, true);
            assertEquals(kind.combat() ? 3 : 1, plan.rooms().size());
        }
    }

    @Test void invalidGeometryCannotTrapPlayers() {
        var good = Fixtures.manifest();
        var room = Fixtures.room(Role.START);
        var malformed = new RoomTemplate(room.structure(), Role.START, room.size(), room.doors(),
                List.of(new Marker(MarkerType.SPAWN, new Point(99,0,0), "")), Set.of());
        assertThrows(IllegalArgumentException.class, () -> Plans.validate(malformed));
        var disconnected = new RoomTemplate(room.structure(), Role.START, room.size(),
                List.of(new Door("arch", Face.WEST, new Point(0,1,4))), room.markers(), Set.of());
        var manifest = new WorldContentManifest(1, KINGDOM, good.lobby(),
                List.of(disconnected, Fixtures.room(Role.BATTLE), Fixtures.room(Role.OBJECTIVE)));
        assertThrows(IllegalArgumentException.class, () ->
                Plans.dungeon(manifest, new Point(100,80,0), NodeType.BATTLE, 32, config, false));
    }
    @Test void rejectBadConfig() {
        for (String invalid : List.of("{}", RulesFixture.json().replace("0.5", "1.5"),
                RulesFixture.json().replace("\"schema\": 1", "\"schema\": 99"),
                RulesFixture.json().replace("MINIBOSS", "FINAL_BOSS"),
                RulesFixture.json().replace("BATTLE", "NOPE")))
            assertThrows(RuntimeException.class, () -> Rules.read(new StringReader(invalid)));
    }
}
