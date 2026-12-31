package dev.lastcitadel.client;

import dev.lastcitadel.client.RouteLayout.Star;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.V3.*;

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
        if (type == null) return Art.ROSE;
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
            case EVENT -> "Вас ждёт отдельное событие. Решение принимает группа.";
            case MINIBOSS -> "Сразитесь с рыцарем Чёрной Стражи.";
            case FINAL_BOSS -> "Победите Проклятого короля, чтобы завершить забег.";
        };
    }

    @Override protected void content(V3 ui) {
        ui.header(Art.ROSE, Words.name(view.party().worldId()), title.getString());
        ui.wallet(view.run().wallet());
        if (!view.message().isBlank()) ui.right(view.message(), 1518, 48, 18, 535, GOLD);
        int prev = -1;
        for (var star : stars.values()) {
            int layer = star.node().layer();
            if (layer == prev) continue;
            prev = layer;
            String name = layer >= 0 && layer < NUMERALS.length ? NUMERALS[layer] : String.valueOf(layer + 1);
            ui.heading(name, star.x(), 176, 26, 74, layer <= view.run().stage() ? GOLD : MUTED);
        }
        // A resize or a newly opened map can put a different exit under a stationary cursor.
        inspect(pointedKey());
        links(ui, false);
        links(ui, true);
        for (var star : stars.values()) drawStar(ui, star);
        ui.rule(60, 686, 1480);
        var target = stars.get(inspected());
        if (confirm != null) confirm.visible = target != null && target.node().available();
        if (target != null) {
            var n = target.node();
            boolean current = n.id() == view.run().current();
            boolean closed = !n.visited() && !n.available() && n.layer() < view.run().stage();
            ui.medal(current ? Art.BANNER : symbol(n.type()), Art.BRASS, 125, 756, 81);
            String name = current ? "Вы здесь" : closed ? "Ветка закрыта" : Words.node(n.type());
            ui.title(name, 200, 735, 42, 470, IVORY);
            ui.eyebrow("Этап " + (n.layer() + 1) + " / " + stages,
                    224 + Math.min(470, ui.titleWidth(name, 42)), 738, 320);
            String tip = current ? "Следующие доступные узлы соединены с вашей позицией."
                    : n.visited() ? "Группа уже прошла этот участок пути."
                    : closed ? "Отряд прошёл этот этап другим путём."
                    : detail(n.type());
            ui.label(tip, 201, 778, 20, 966, IVORY);
        }
        if (!choose) ui.right("Маршрут выбирает лидер", 1518, 756, 20, 330, GOLD);
        else if (confirm == null || !confirm.visible) ui.right("Осмотр маршрута", 1518, 756, 20, 330, GOLD);
        ui.rule(0, 822, 1600);
        ui.key("Tab", 80, 861, 46);
        ui.label("Осмотр узлов", 139, 861, 18, 129, IVORY);
        ui.right((choose ? "Лидер группы" : "Только просмотр") + "    ·    Этап " + view.run().stage() + " из " + stages,
                1518, 861, 18, 590, PALE);
    }

    private void drawStar(V3 ui, Star star) {
        var n = star.node();
        int x = star.x(), y = star.y(), r = star.radius();
        boolean current = n.id() == view.run().current();
        boolean boss = n.type() == NodeType.FINAL_BOSS;
        if (n.type() == null) {
            ui.art(Art.PATINA, x, y, 27);
            ui.diamond(x, y, 6, 0xff7d98a9);
            ui.diamond(x, y, 4, INK);
            return;
        }
        boolean chosen = n.available() && preview == n.id();
        int size = boss && stages <= 10 ? 134 : current || n.available() ? 2 * r : r * 13 / 10;
        if (chosen || current) ui.art(Art.GLOW, x, y, size * 2);
        ui.medal(current ? Art.BANNER : symbol(n.type()),
                current || chosen ? Art.COMPASS : boss ? Art.THORNS : n.visited() ? Art.PATINA : Art.BRASS, x, y, size);
        if (chosen) {
            ui.art(Art.BRASS, x, y, Math.round(size * 1.55f));
            ui.focus(x, y - size * 57 / 100, 12);
        }
        if (current) ui.center("Вы здесь", x, y + r + 22, 18, 110, PALE);
        else if (boss) ui.heading("Король", x, y + size / 2 + 31, 26, 151, PALE);
        else if (n.visited()) {
            int tx = x + size / 3, ty = y + size / 3;
            ui.diamond(tx, ty, 15, 0xff15302a);
            ui.line(tx - 7, ty, tx - 2, ty + 5, 3, GREEN);
            ui.line(tx - 2, ty + 5, tx + 8, ty - 6, 3, GREEN);
        }
    }

    private void links(V3 ui, boolean foreground) {
        for (var src : stars.values()) for (int id : src.node().edges()) {
            var dst = stars.get(id);
            if (dst == null) continue;
            boolean visited = src.node().visited() && dst.node().visited();
            boolean next = src.node().id() == view.run().current() && dst.node().available();
            if ((visited || next) != foreground) continue;
            boolean selected = next && id == preview;
            if (selected || visited) ui.line(src.x(), src.y(), dst.x(), dst.y(), selected ? 11 : 7, 0x3e9b6424);
            ui.line(src.x(), src.y(), dst.x(), dst.y(), foreground ? 3 : 2,
                    selected ? PALE : foreground ? GOLD : dst.node().layer() < view.run().stage() ? 0x443e657b : 0x99779aad,
                    next && !selected);
        }
    }
}
