package dev.lastcitadel.client;

import dev.lastcitadel.api.Contract.RouteNode;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;

/** One layout for graph rendering, keyboard focus and mouse hit testing, in scaled GUI pixels. */
final class RouteLayout {
    record Star(RouteNode node, int x, int y, int radius) {}

    static List<Star> place(List<RouteNode> route, int width, int height) {
        if (route.isEmpty()) return List.of();
        var columns = new LinkedHashMap<Integer, List<RouteNode>>();
        for (var n : route) columns.computeIfAbsent(n.layer(), unused -> new ArrayList<>()).add(n);
        int count = columns.size();
        int maxRows = columns.values().stream().mapToInt(List::size).max().orElse(1);
        int span = Math.min(width - 48, Math.max((count - 1) * 112, width * 2 / 3));
        int left = (width - span) / 2;
        int top = 48;
        int available = height - top - 48;
        int radius = Math.max(4, Math.min(13, Math.min(span / Math.max(1, count - 1), available / maxRows) / 2 - 2));
        List<Star> result = new ArrayList<>();
        int col = 0;
        for (var column : columns.values()) {
            int x = left + span * col++ / Math.max(1, count - 1);
            for (int i = 0; i < column.size(); i++) {
                int y = top + (2 * i + 1) * available / (2 * column.size());
                result.add(new Star(column.get(i), x, y, radius));
            }
        }
        return List.copyOf(result);
    }

    private RouteLayout() {}
}
