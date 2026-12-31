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
        var viewport = UiViewport.fit(width, height);
        var columns = new LinkedHashMap<Integer, List<RouteNode>>();
        for (var n : route) columns.computeIfAbsent(n.layer(), unused -> new ArrayList<>()).add(n);
        int count = columns.size();
        int columnGap = 1360 / Math.max(1, count - 1);
        List<Star> result = new ArrayList<>();
        int col = 0;
        for (var column : columns.values()) {
            int x = count == 1 ? 800 : 120 + 1360 * col++ / (count - 1);
            int rowGap = 456 / column.size();
            int radius = Math.max(4, Math.min(51, Math.min(columnGap, rowGap) / 2 - 11));
            for (int i = 0; i < column.size(); i++) {
                int y = 206 + (2 * i + 1) * 456 / (2 * column.size());
                result.add(new Star(column.get(i), viewport.x(x), viewport.y(y),
                        Math.max(1, Math.round(radius * viewport.scale()))));
            }
        }
        return List.copyOf(result);
    }

    private RouteLayout() {}
}
