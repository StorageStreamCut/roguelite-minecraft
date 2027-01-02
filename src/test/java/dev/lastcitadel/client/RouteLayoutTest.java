package dev.lastcitadel.client;

import dev.lastcitadel.api.Contract.NodeType;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.RulesFixture;
import dev.lastcitadel.core.route.RouteGraph;
import java.io.StringReader;
import java.util.List;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class RouteLayoutTest {
    @Test void allStarsAndHitAreasFitAtBothResolutions() {
        var rules = RulesFixture.defaults();
        var wide = Rules.read(new StringReader(RulesFixture.json().replace("\"stages\": 9", "\"stages\": 16")
                .replace("\"maxWidth\": 5", "\"maxWidth\": 6")));
        assertEquals(16, wide.stages());
        for (int seed = 0; seed < 1000; seed++) {
            var graph = RouteGraph.generate(seed, seed % 2 == 0 ? rules : wide);
            for (int scale = 1; scale <= 4; scale++) {
                check(graph, 1280 / scale, Math.max(240, 720 / scale));
                check(graph, 1920 / scale, 1080 / scale);
            }
        }
        check(RouteGraph.linear(List.of(NodeType.BATTLE, NodeType.MERCHANT, NodeType.FINAL_BOSS)), 320, 240);
    }

    @Test void orderAndRoundTargetsUseTheEntireSafeMapArea() {
        var route = RouteGraph.generate(31, RulesFixture.defaults()).visible(List.of(0));
        var stars = RouteLayout.place(route.reversed(), 640, 360);
        assertEquals(0, stars.getFirst().node().layer());
        assertEquals(NodeType.FINAL_BOSS, stars.getLast().node().type());
        assertTrue(stars.getFirst().x() < 45 && stars.getLast().x() > 595);
        assertTrue(stars.stream().allMatch(s -> s.y() - s.radius() >= 58 && s.y() + s.radius() <= 284));
        assertTrue(stars.stream().allMatch(s -> s.radius() >= 17));
        assertTrue(stars.stream().anyMatch(s -> s.y() - s.radius() < 78));
        assertTrue(stars.stream().anyMatch(s -> s.y() + s.radius() > 264));
    }

    private void check(RouteGraph graph, int w, int h) {
        var nodes = graph.visible(List.of(0));
        var stars = RouteLayout.place(nodes, w, h);
        assertEquals(nodes.size(), stars.size());
        for (int i = 0; i < stars.size(); i++) {
            var s = stars.get(i);
            assertEquals(nodes.get(i), s.node());
            assertTrue(s.x() - s.radius() >= 0 && s.x() + s.radius() < w);
            assertTrue(s.y() - s.radius() > 42 && s.y() + s.radius() < h - 44);
            for (int j = 0; j < i; j++) {
                var t = stars.get(j);
                int gap = s.radius() + t.radius();
                assertTrue(Math.abs(t.x() - s.x()) > gap || Math.abs(t.y() - s.y()) > gap);
            }
            for (int id : s.node().edges()) assertTrue(stars.get(id).x() > s.x());
        }
    }
}
