package dev.lastcitadel.client;

import dev.lastcitadel.client.RouteLayout.Star;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** The client never reconstructs node types or a seed. Only the server marks the available exits. */
final class RouteScreen extends CitadelScreen {
    private static final String[] NUMERALS = {"I","II","III","IV","V","VI","VII","VIII",
            "IX","X","XI","XII","XIII","XIV","XV","XVI"};
    private final Map<Integer, Star> stars = new LinkedHashMap<>();
    private boolean choose, mouseMoved;
    private int stages, preview = -1;
    private List<Integer> exits;
    private Action confirm;

    RouteScreen(View view) { super(view); }

    @Override protected void build() {
        choose = leader() && self().connected() && self().life() == Life.ALIVE;
        stars.clear();
        var route = view.run().route();
        stages = route.stream().mapToInt(RouteNode::layer).max().orElse(0) + 1;
        exits = route.stream().filter(RouteNode::available).map(RouteNode::id).toList();
        if (!exits.contains(preview)) preview = exits.isEmpty() ? -1 : exits.getFirst();
        for (var star : RouteLayout.place(route, area.width(), area.height())) {
            var n = star.node();
            stars.put(n.id(), star);
            int r = star.radius();
            control(star.x() - r, star.y() - r, 2 * r, 2 * r, n.id(), Words.node(n.type()),
                    choose && n.available(), "", () -> select(n.id())).custom();
        }
        confirm = choose && !exits.isEmpty()
                ? button(242, 141, 111, 19, "Выбрать путь", true, true, "", this::acceptPreview)
                : null;
        button(242, 163, 111, 18, "Закрыть", true, false, "", this::onClose).plain();
    }

    @Override public void mouseMoved(double x, double y) {
        mouseMoved = true;
        super.mouseMoved(x, y);
    }

    @Override protected void hover(Object key) { inspect(key); }

    @Override protected void inspect(Object key) {
        if (key instanceof Integer id && exits.contains(id)) preview = id;
    }

    @Override protected boolean navigate(int key) {
        if (exits.isEmpty()) return false;
        int step = switch (key) {
            case GLFW.GLFW_KEY_UP, GLFW.GLFW_KEY_LEFT -> -1;
            case GLFW.GLFW_KEY_DOWN, GLFW.GLFW_KEY_RIGHT -> 1;
            default -> 0;
        };
        if (step == 0) return false;
        preview = exits.get(Math.floorMod(exits.indexOf(preview) + step, exits.size()));
        if (choose) focus(preview);
        return true;
    }

    // When the cursor is released at screen centre it can land on an unrevealed exit.
    private int inspected() { return mouseMoved && pointedKey() instanceof Integer id ? id : preview; }

    private void select(int id) {
        if (!exits.contains(id)) return;
        preview = id;
        if (choose) send(Verb.SELECT_NODE, NONE, EMPTY, id);
    }

    @Override protected boolean acceptPreview() {
        // Inspecting a locked star must not commit the previously highlighted exit.
        select(getFocused() == null ? inspected() : preview);
        return true;
    }

    private static Art symbol(NodeType type) {
        if (type == null) return Art.STAR;
        return switch (type) {
            case BATTLE -> Art.BATTLE;
            case CHEST_BRONZE -> Art.BRONZE;
            case CHEST_SILVER -> Art.SILVER;
            case CHEST_GOLD -> Art.GOLDEN;
            case MERCHANT -> Art.MERCHANT;
            case REST -> Art.REST;
            case EVENT -> Art.EVENT;
            case MINIBOSS -> Art.MINI;
            case FINAL_BOSS -> Art.KING;
        };
    }

    private static String detail(NodeType type) {
        if (type == null) return "Тип узла ещё не открыт.";
        return switch (type) {
            case BATTLE -> "Выполните задачу зала вместе с отрядом.";
            case CHEST_BRONZE, CHEST_SILVER, CHEST_GOLD -> "Общие монеты для отряда и личная награда для каждого участника.";
            case MERCHANT -> "Купите оружие своего класса или возродите союзника за общие монеты.";
            case REST -> "Передохните вместе с отрядом и восстановите здоровье.";
            case EVENT -> "В личных событиях каждый решает за себя, в общих — лидер за весь отряд.";
            case MINIBOSS -> "Сразитесь с рыцарем Чёрной Стражи.";
            case FINAL_BOSS -> "Победите Проклятого короля, чтобы завершить забег.";
        };
    }

    @Override protected int panelWidth() { return 362; }
    @Override protected int panelHeight() { return 202; }

    @Override protected void content(CitadelUi ui) {
        ui.header(title.getString() + "  ·  " + view.run().stage() + "/" + stages);
        ui.wallet(view.run().wallet());
        ui.label(view.message().isBlank() ? Words.name(view.party().worldId()) : view.message(), 10, 32, 247, ui.theme.key);
        int prev = -1;
        for (var star : stars.values()) {
            int layer = star.node().layer();
            if (layer == prev) continue;
            prev = layer;
            String name = layer >= 0 && layer < NUMERALS.length ? NUMERALS[layer] : String.valueOf(layer + 1);
            ui.center(name, star.x(), 46, 20, layer <= view.run().stage() ? ui.theme.key : ui.theme.label);
        }
        if (mouseMoved) inspect(pointedKey());
        links(ui, false);
        links(ui, true);
        for (var star : stars.values()) drawStar(ui, star);

        var target = stars.get(inspected());
        if (confirm != null) confirm.visible = target != null && target.node().available();
        if (target != null) {
            var n = target.node();
            boolean current = n.id() == view.run().current();
            boolean closed = !n.visited() && !n.available() && n.layer() < view.run().stage();
            String name = current ? "Вы здесь" : closed ? "Ветка закрыта" : Words.node(n.type());
            ui.label(name + "  ·  Этап " + (n.layer() + 1), 10, 145, 224, ui.theme.key);
            String tip = current ? "Следующие доступные узлы соединены с вашей позицией."
                    : n.visited() ? "Группа уже прошла этот участок пути."
                    : closed ? "Отряд прошёл этот этап другим путём."
                    : detail(n.type());
            ui.lines(ui.wrap(tip, 221), 10, 158, false, ui.theme.label);
        }
        footer(choose ? "← →  Узел     Enter  Выбрать     Esc  Закрыть" : "Маршрут выбирает лидер");
    }

    private int size(Star star) {
        var node = star.node();
        int r = star.radius();
        if (node.type() == null) return Math.min(7, 2 * r);
        if (node.type() == NodeType.FINAL_BOSS && stages <= 10) return 24;
        if (node.id() == view.run().current() || node.available() && node.id() == preview) return 2 * r;
        return node.available() ? r * 17 / 10 : r * 13 / 10;
    }

    private void drawStar(CitadelUi ui, Star star) {
        var n = star.node();
        int x = star.x(), y = star.y(), size = size(star);
        boolean current = n.id() == view.run().current();
        boolean boss = n.type() == NodeType.FINAL_BOSS;
        if (n.type() == null) {
            ui.art(Art.STAR, x, y, size, n.layer() < view.run().stage() ? .34f : .76f);
            return;
        }
        boolean chosen = n.available() && preview == n.id();
        ui.art(current ? Art.BANNER : symbol(n.type()), x, y, size,
                current || chosen || boss ? 1f : n.available() ? .9f : .74f);
        if (chosen) ui.art(Art.POINTER, x, y - size / 2 - 2, 6);
        if (n.visited() && !current) ui.art(Art.TICK, x + size / 3, y + size / 3, 7);
    }

    private void links(CitadelUi ui, boolean foreground) {
        for (var src : stars.values()) for (int id : src.node().edges()) {
            var dst = stars.get(id);
            if (dst == null) continue;
            boolean visited = src.node().visited() && dst.node().visited();
            boolean next = src.node().id() == view.run().current() && dst.node().available();
            if ((visited || next) != foreground) continue;
            boolean selected = next && id == preview;
            // Stop the connection just before the painted silhouette, including on diagonal paths.
            double dx = dst.x() - src.x(), dy = dst.y() - src.y();
            double length = Math.hypot(dx, dy);
            if (length == 0) continue;
            double from = Math.min(.43, size(src) * .49 / length);
            double to = Math.min(.43, size(dst) * .49 / length);
            int color = selected ? ui.theme.highlight : next ? ui.theme.key : visited ? ui.theme.label
                    : (ui.theme.steel & 0x00ffffff) | (dst.node().layer() < view.run().stage() ? 0x58000000 : 0xba000000);
            ui.line(src.x() + (int)Math.round(dx * from), src.y() + (int)Math.round(dy * from),
                    dst.x() - (int)Math.round(dx * to), dst.y() - (int)Math.round(dy * to),
                    selected ? 2 : 1, color, next && !selected);
        }
    }
}
