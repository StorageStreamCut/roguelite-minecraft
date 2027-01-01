package dev.lastcitadel.core.route;

import dev.lastcitadel.api.Contract.NodeType;
import dev.lastcitadel.api.Contract.RouteNode;
import dev.lastcitadel.core.Rules;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.SplittableRandom;
import java.util.stream.IntStream;
import static dev.lastcitadel.api.Contract.NodeType.*;

/** Dense integer IDs, stable enum iteration, no client-visible seed. Only server nodes have all types. */
public record RouteGraph(List<Node> nodes) {
    public record Node(int id, int layer, NodeType kind, List<Integer> edges) {
        public Node { edges = List.copyOf(edges); }
    }
    public RouteGraph {
        nodes = List.copyOf(nodes);
        if (nodes.size() < 2 || nodes.size() > 96 || nodes.getFirst().kind() != BATTLE
                || nodes.getLast().kind() != FINAL_BOSS) throw new IllegalArgumentException("Invalid route");
        var incoming = new boolean[nodes.size()];
        for (int i = 0; i < nodes.size(); i++) {
            var n = nodes.get(i);
            boolean end = i == nodes.size() - 1;
            if (n.id() != i || n.kind() == null || n.layer() < 0 || (i == 0 ? n.layer() != 0 : !incoming[i])
                    || (n.kind() == FINAL_BOSS) != end || n.edges().isEmpty() != end || n.edges().size() > 6
                    || n.edges().size() != new HashSet<>(n.edges()).size()) throw new IllegalArgumentException("Bad node " + i);
            for (int next : n.edges()) {
                if (next <= i || next >= nodes.size() || nodes.get(next).layer() != n.layer() + 1)
                    throw new IllegalArgumentException("Non-adjacent edge " + i + " -> " + next);
                if (n.kind() == REST && nodes.get(next).kind() == REST)
                    throw new IllegalArgumentException("Consecutive rests " + i + " -> " + next);
                incoming[next] = true;
            }
        }
    }

    /** Single-path fixtures are explicit and cannot be selected by a network command. */
    public static RouteGraph linear(List<NodeType> types) {
        var nodes = new ArrayList<Node>();
        for (int i = 0; i < types.size(); i++) {
            nodes.add(new Node(i, i, types.get(i), i + 1 == types.size() ? List.of() : List.of(i + 1)));
        }
        return new RouteGraph(nodes);
    }

    public static RouteGraph generate(long seed, Rules rules) {
        var random = new SplittableRandom(seed);
        int merchantLayer = random.nextInt(1, rules.stages() - 1);
        int restLayer = random.nextInt(1, rules.stages() - 2);
        if (restLayer >= merchantLayer) restLayer++;
        List<Node> nodes = new ArrayList<>();
        List<NodeType> current = List.of(BATTLE);
        for (int layer = 0; layer < rules.stages() - 1; layer++) {
            int target = layer + 1;
            NodeType required = target == merchantLayer ? MERCHANT : target == restLayer ? REST : null;
            List<NodeType> next = target == rules.stages() - 1 ? List.of(FINAL_BOSS)
                    : alternatives(random, rules, required);
            int base = nodes.size(), offset = base + current.size();
            int from = current.size(), to = next.size();
            var exits = new ArrayList<Set<Integer>>(from);
            for (int row = 0; row < from; row++) {
                Set<Integer> links = new HashSet<>();
                if (from == 1) {
                    for (int j = 0; j < to; j++) links.add(j);
                } else {
                    // Monotone covers in both directions. Each target has a parent.
                    int closest = nearest(row, from, to);
                    links.add(closest);
                    for (int j = 0; j < to; j++) if (nearest(j, to, from) == row) links.add(j);
                    if (required != null) links.add(next.indexOf(required));
                    if (to > 1 && links.size() < 2) {
                        int step = closest == 0 ? 1 : closest == to - 1 ? -1 : random.nextBoolean() ? 1 : -1;
                        links.add(closest + step);
                    }
                }
                exits.add(links);
            }
            separateRests(exits, current.indexOf(REST), next.indexOf(REST), to);
            for (int row = 0; row < from; row++) {
                var ids = exits.get(row).stream().sorted().map(j -> offset + j).toList();
                nodes.add(new Node(base + row, layer, current.get(row), ids));
            }
            current = next;
        }
        nodes.add(new Node(nodes.size(), rules.stages() - 1, FINAL_BOSS, List.of()));
        return new RouteGraph(nodes);
    }

    // Each layer has at most one REST. Rewire only its conflicting edge, without rerolling later layers.
    private static void separateRests(List<Set<Integer>> exits, int source, int target, int width) {
        if (source < 0 || target < 0) return;
        var links = exits.get(source);
        if (!links.contains(target)) return;
        // With two columns there is only one legal exit. Otherwise keep at least two choices.
        if (links.size() == 2 && width > 2) links.add(nearestExcept(source, exits.size(), width, links));
        links.remove(target);
        if (exits.stream().noneMatch(row -> row.contains(target))) {
            int parent = nearestExcept(target, width, exits.size(), Set.of(source));
            exits.get(parent).add(target);
        }
    }

    private static int nearestExcept(int row, int from, int to, Set<Integer> excluded) {
        return IntStream.range(0, to).filter(i -> !excluded.contains(i)).boxed()
                .min(Comparator.comparingInt(i -> Math.abs(i * (from - 1) - row * (to - 1)))).orElseThrow();
    }

    private static int nearest(int i, int from, int to) {
        return from == 1 ? to / 2 : (int) Math.round((double) i * (to - 1) / (from - 1));
    }
    private static List<NodeType> alternatives(SplittableRandom random, Rules rules, NodeType required) {
        int count = random.nextInt(rules.minWidth(), rules.maxWidth() + 1);
        var chosen = new ArrayList<NodeType>();
        if (required != null) chosen.add(required);
        while (chosen.size() < count) {
            int total = 0;
            for (var t : NodeType.values()) if (!chosen.contains(t)) total += rules.weights().getOrDefault(t, 0);
            int roll = random.nextInt(total);
            for (var t : NodeType.values()) {
                if (chosen.contains(t)) continue;
                roll -= rules.weights().getOrDefault(t, 0);
                if (roll < 0) { chosen.add(t); break; }
            }
        }
        if (required != null) java.util.Collections.swap(chosen, 0, count / 2);
        return chosen;
    }
    public Node node(int id) { return nodes.get(id); }
    public boolean allows(int current, int target) {
        return current >= 0 && current < nodes.size() && node(current).edges().contains(target);
    }
    public List<RouteNode> visible(List<Integer> path) {
        int current = path.getLast();
        var visited = Set.copyOf(path);
        return nodes.stream().map(n -> {
            boolean next = allows(current, n.id());
            boolean seen = visited.contains(n.id());
            var type = next || seen || n.kind() == FINAL_BOSS ? n.kind() : null;
            return new RouteNode(n.id(), n.layer(), type, seen, next, n.edges());
        }).toList();
    }
}
