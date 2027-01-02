package dev.lastcitadel.client;

import dev.lastcitadel.api.Contract.RouteNode;
import java.util.ArrayList;
import java.util.TreeMap;
import java.util.List;

/** Lay out just the public graph. The graph and the native mouse targets use the same star centres. */
final class RouteLayout {
    record Star(RouteNode node, int x, int y, int radius) {}

    static List<Star> place(List<RouteNode> route, int width, int height) {
        if (route.isEmpty()) return List.of();
        int inset = Math.min(42, width / 13);
        int span = width - 2 * inset;
        int top = height >= 320 ? 58 : 52;
        int rows = height - top - (height >= 320 ? 76 : 61);
        var columns = new TreeMap<Integer, List<RouteNode>>();
        for (var n : route) columns.computeIfAbsent(n.layer(), unused -> new ArrayList<>()).add(n);
        int count = columns.size();
        int columnGap = span / Math.max(1, count - 1);
        List<Star> result = new ArrayList<>();
        int col = 0;
        for (var column : columns.values()) {
            int x = count == 1 ? width / 2 : inset + span * col++ / (count - 1);
            int rowGap = rows / column.size();
            int limit = Math.min(24, inset - 7); // Leave room for the first and last compass points.
            int radius = Math.max(4, Math.min(limit, Math.min(columnGap, rowGap) / 2 - (height >= 320 ? 5 : 2)));
            for (int i = 0; i < column.size(); i++) {
                int y = top + (2 * i + 1) * rows / (2 * column.size());
                result.add(new Star(column.get(i), x, y, radius));
            }
        }
        return List.copyOf(result);
    }

    private RouteLayout() {}
}
