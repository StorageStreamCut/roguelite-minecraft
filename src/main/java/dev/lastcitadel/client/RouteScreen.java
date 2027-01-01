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
    private boolean choose;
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
        for (var star : RouteLayout.place(route, 1600, 900)) {
            var n = star.node();
            stars.put(n.id(), star);
            int r = star.radius();
            control(star.x() - r, star.y() - r, 2 * r, 2 * r, n.id(), Words.node(n.type()),
                    n.available(), "", () -> select(n.id())).custom();
        }
        confirm = choose && !exits.isEmpty()
                ? button(1210, 721, 311, 70, "Выбрать путь", true, true, "", this::acceptPreview).keycap("Enter")
                : null;
        button(270, 835, 249, 50, "Закрыть", true, false, "", this::onClose).keycap("Esc").plain();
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
        focus(exits.get(Math.floorMod(exits.indexOf(preview) + step, exits.size())));
        return true;
    }

    private int inspected() { return pointedKey() instanceof Integer id ? id : preview; }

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

    @Override protected void content(CitadelUi ui) {
        ui.header(Art.ROSE, Words.name(view.party().worldId()), title.getString());
        ui.wallet(view.run().wallet());
        if (!view.message().isBlank()) ui.center(view.message(), 877, 94, 18, 431, ui.theme.key);
        int prev = -1;
        for (var star : stars.values()) {
            int layer = star.node().layer();
            if (layer == prev) continue;
            prev = layer;
            String name = layer >= 0 && layer < NUMERALS.length ? NUMERALS[layer] : String.valueOf(layer + 1);
            ui.heading(name, star.x(), 176, 26, 74, layer <= view.run().stage() ? ui.theme.key : ui.theme.label);
        }
        // A resize or a newly opened map can put a different exit under a stationary cursor.
        inspect(pointedKey());
        links(ui, false);
        links(ui, true);
        for (var star : stars.values()) drawStar(ui, star);

        var target = stars.get(inspected());
        if (confirm != null) confirm.visible = target != null && target.node().available();
        if (target != null) {
            var n = target.node();
            boolean current = n.id() == view.run().current();
            boolean closed = !n.visited() && !n.available() && n.layer() < view.run().stage();
            ui.art(current ? Art.BANNER : symbol(n.type()), 125, 756, n.type() == null ? 42 : 87);
            String name = current ? "Вы здесь" : closed ? "Ветка закрыта" : Words.node(n.type());
            ui.title(name, 200, 735, 42, 470, ui.theme.paper);
            ui.eyebrow("Этап " + (n.layer() + 1) + " / " + stages,
                    224 + Math.min(470, ui.titleWidth(name, 42)), 738, 320);
            String tip = current ? "Следующие доступные узлы соединены с вашей позицией."
                    : n.visited() ? "Группа уже прошла этот участок пути."
                    : closed ? "Отряд прошёл этот этап другим путём."
                    : detail(n.type());
            ui.label(tip, 201, 778, 20, 966, ui.theme.label);
        }
        if (!choose) ui.right("Маршрут выбирает лидер", 1518, 756, 20, 330, ui.theme.key);
        else if (confirm == null || !confirm.visible) ui.right("Осмотр маршрута", 1518, 756, 20, 330, ui.theme.key);

        ui.key("Tab", 80, 861, 46);
        ui.label("Осмотр узлов", 139, 861, 18, 129, ui.theme.paper);
        ui.right((choose ? "Лидер группы" : "Только просмотр") + "    ·    Этап " + view.run().stage() + " из " + stages,
                1518, 861, 18, 590, ui.theme.highlight);
    }

    private int size(Star star) {
        var node = star.node();
        int r = star.radius();
        if (node.type() == null) return Math.min(25, 2 * r);
        if (node.type() == NodeType.FINAL_BOSS && stages <= 10) return 132;
        if (node.id() == view.run().current() || node.available() && node.id() == preview) return 2 * r;
        return node.available() ? r * 17 / 10 : r * 13 / 10;
    }

    private void drawStar(CitadelUi ui, Star star) {
        var n = star.node();
        int x = star.x(), y = star.y(), size = size(star);
        boolean current = n.id() == view.run().current();
        boolean boss = n.type() == NodeType.FINAL_BOSS;
        if (n.type() == null) {
            // A closed branch and an unrevealed exit share a neutral shape. No inferred type.
            ui.art(Art.STAR, x, y, size, n.layer() < view.run().stage() ? .34f : .76f);
            return;
        }
        boolean chosen = n.available() && preview == n.id();
        ui.art(current ? Art.BANNER : symbol(n.type()), x, y, size,
                current || chosen || boss ? 1f : n.available() ? .9f : .74f);
        if (chosen) ui.art(Art.POINTER, x, y - size / 2 - 11, 23);
        if (current) ui.center("Вы здесь", x, y + size / 2 + 18, 18, 109, ui.theme.highlight);
        else if (boss) ui.heading("Король", x, y + size / 2 + 24, 26, 151, ui.theme.highlight);
        else if (n.visited()) ui.art(Art.TICK, x + size / 3, y + size / 3, 21);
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
                    selected ? 4 : foreground ? 3 : 2, color, next && !selected);
        }
    }
}
