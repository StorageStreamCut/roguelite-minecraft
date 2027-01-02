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
                    choose && n.available(), "", () -> select(n.id())).custom().circle();
        }
        confirm = choose && !exits.isEmpty()
                ? button(478, 289, 135, 23, "Выбрать путь", true, true, "", this::acceptPreview)
                : null;
        button(478, 315, 135, 20, "Закрыть", true, false, "", this::onClose).plain();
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
        mouseMoved = false;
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

    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }
    @Override protected MenuSurface.Style surface() { return MenuSurface.Style.MAP; }

    @Override protected void content(CitadelUi ui) {
        ui.title("Звёздный путь", 27, 23, 177);
        ui.label(Words.name(view.party().worldId()), 201, 24, 134, ui.theme.key);
        ui.right(view.run().stage() + " / " + stages, 397, 24, 55, ui.theme.key);
        ui.art(Art.COIN, 423, 24, 16);
        ui.label(String.valueOf(view.run().wallet()), 438, 24, 54, ui.theme.paper);
        int prev = -1;
        for (var star : stars.values()) {
            int layer = star.node().layer();
            if (layer == prev) continue;
            prev = layer;
            String name = layer >= 0 && layer < NUMERALS.length ? NUMERALS[layer] : String.valueOf(layer + 1);
            ui.center(name, star.x(), 48, 29, layer <= view.run().stage() ? ui.theme.key : ui.theme.label);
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
            ui.subheading("Этап " + (n.layer() + 1), 28, 300, 65);
            ui.scaled(name, 100, 300, 326, ui.theme.paper, 1.5f);
            String tip = current ? "Следующие доступные узлы соединены с вашей позицией."
                    : n.visited() ? "Группа уже прошла этот участок пути."
                    : closed ? "Отряд прошёл этот этап другим путём."
                    : detail(n.type());
            ui.lines(ui.wrap(tip, 398), 28, 317, false, ui.theme.label);
        }
        if (!choose) ui.center("Путь выбирает лидер", 545, 300, 150, ui.theme.key);
        footer(choose ? "Вы ведёте отряд     ← →  Узел     Enter  Выбрать     Esc  Закрыть"
                : "← →  Осмотреть пути     Esc  Закрыть");
    }

    private void drawStar(CitadelUi ui, Star star) {
        var n = star.node();
        int x = star.x(), y = star.y(), r = star.radius();
        boolean current = n.id() == view.run().current();
        boolean chosen = n.available() && preview == n.id();
        boolean boss = n.type() == NodeType.FINAL_BOSS;
        boolean hot = inspected() == n.id();
        boolean closed = !n.visited() && !n.available() && n.layer() < view.run().stage();
        int edge = current ? UiTheme.SUCCESS : chosen ? ui.theme.highlight : boss ? 0xffe6aa87
                : n.available() ? ui.theme.key : n.visited() ? ui.theme.allyLight
                : hot ? ui.theme.label : MenuSurface.alpha(ui.theme.steel, closed ? 75 : 164);
        int fill = current ? 0xff21433d : chosen ? ui.theme.action : n.available() ? ui.theme.tint
                : boss ? 0xff3b2425 : 0xff0a131c;
        if (boss || n.layer() == 0) {
            int tip = r + Math.min(7, r / 3);
            int rim = MenuSurface.alpha(edge, 149);
            for (int dx : new int[]{-1, 1}) for (int dy : new int[]{-1, 1})
                ui.line(x + dx * tip, y, x, y + dy * tip, 1, rim, false);
        }
        MenuSurface.disc(ui, x, y, r, fill, edge, current || chosen);
        if (n.type() == null) {
            if (hot) ui.center("?", x, y, r * 2, ui.theme.label);
            else MenuSurface.diamond(ui, x, y, 2, MenuSurface.alpha(ui.theme.steel, closed ? 64 : 160));
            return;
        }
        ui.art(current ? Art.BANNER : symbol(n.type()), x, y, r * 3 / 2, n.visited() && !current ? .7f : 1);
        if (n.visited() && !current) ui.art(Art.TICK, x + r / 2, y + r / 2, Math.max(8, r / 2));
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
            double from = Math.min(.43, (src.radius() + 1) / length);
            double to = Math.min(.43, (dst.radius() + 1) / length);
            int color = selected ? ui.theme.highlight : next ? ui.theme.key : visited ? UiTheme.SUCCESS
                    : (ui.theme.steel & 0x00ffffff) | (dst.node().layer() < view.run().stage() ? 0x58000000 : 0xba000000);
            ui.line(src.x() + (int)Math.round(dx * from), src.y() + (int)Math.round(dy * from),
                    dst.x() - (int)Math.round(dx * to), dst.y() - (int)Math.round(dy * to),
                    next || visited ? 2 : 1, color, false);
            if (selected) {
                double t = .5 + .13 * Math.sin(net.minecraft.Util.getMillis() % 1600 * Math.PI / 800);
                MenuSurface.diamond(ui, src.x() + (int)Math.round(dx * t),
                        src.y() + (int)Math.round(dy * t), 2, ui.theme.key);
            }
        }
    }
}
