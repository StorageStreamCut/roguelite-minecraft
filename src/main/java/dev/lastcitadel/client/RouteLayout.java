package dev.lastcitadel.client;

import dev.lastcitadel.api.Contract.RouteNode;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;

/** Lay out just the public graph. The graph and the native mouse targets use the same star centres. */
final class RouteLayout {
    record Star(RouteNode node, int x, int y, int radius) {}

    static List<Star> place(List<RouteNode> route, int width, int height) {
        if (route.isEmpty()) return List.of();
        int span = width - 46;
        int rows = height - 122;
        var columns = new LinkedHashMap<Integer, List<RouteNode>>();
        for (var n : route) columns.computeIfAbsent(n.layer(), unused -> new ArrayList<>()).add(n);
        int count = columns.size();
        int columnGap = span / Math.max(1, count - 1);
        List<Star> result = new ArrayList<>();
        int col = 0;
        for (var column : columns.values()) {
            int x = count == 1 ? width / 2 : 23 + span * col++ / (count - 1);
            int rowGap = rows / column.size();
            int radius = Math.max(4, Math.min(11, Math.min(columnGap, rowGap) / 2 - 2));
            for (int i = 0; i < column.size(); i++) {
                int y = 55 + (2 * i + 1) * rows / (2 * column.size());
                result.add(new Star(column.get(i), x, y, radius));
            }
        }
        return List.copyOf(result);
    }

    private RouteLayout() {}
}
