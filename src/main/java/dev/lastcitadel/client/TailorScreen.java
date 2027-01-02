package dev.lastcitadel.client;

import java.util.List;
import net.minecraft.Util;
import net.minecraft.resources.ResourceLocation;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.Art;

/** The live v1 profile has one worn reward. Shop inventory and multi-slot wear are not v1 capabilities. */
final class TailorScreen extends CitadelScreen {
    private static final int COLS = 2, ROWS = 2;
    private enum Filter {
        ALL("Все", Art.ROSE), HEAD("Голова", Art.CROWN), BACK("Спина", Art.BANNER),
        WINGS("Крылья", Art.DASH), AURA("Ауры", Art.GRACE);
        final String name;
        final Art icon;
        Filter(String name, Art icon) { this.name = name; this.icon = icon; }
        static Filter of(ResourceLocation key) {
            if (key.equals(id("dawn_wreath"))) return HEAD;
            if (key.equals(id("pilgrim_trail"))) return BACK;
            return ALL;
        }
    }

    private boolean shop;
    private Filter filter = Filter.ALL;
    private int row;
    private ResourceLocation inspected;
    private List<Option> pieces = List.of();
    private Option worn, remove;

    TailorScreen(View view) { super(view); }

    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }
    @Override protected int centre() { return 461; }

    @Override protected void build() {
        button(25, 13, 76, 20, "Магазин", !shop, false, "Магазин украшений", () -> change(true)).tab(shop);
        button(108, 13, 82, 20, "Гардероб", shop, false, "Открытые украшения", () -> change(false)).tab(!shop);
        for (var f : Filter.values())
            control(26 + f.ordinal() * 37, 78, 31, 26, f, f.name, true, f.name, () -> {
                filter = f;
                row = 0;
                transition();
            }).custom();
        worn = view.options().stream().filter(o -> !o.id().equals(EMPTY) && ChoicesScreen.applied(panel(), o))
                .findFirst().orElse(null);
        remove = view.options().stream().filter(o -> o.id().equals(EMPTY) && o.enabled()).findFirst().orElse(null);
        // Never reinterpret unlocked rewards as paid stock or the run wallet as persistent currency.
        pieces = shop ? List.of() : view.options().stream().filter(o -> !o.id().equals(EMPTY))
                .filter(o -> filter == Filter.ALL || Filter.of(o.id()) == filter).toList();
        if (selected() == null) {
            inspected = worn != null && pieces.contains(worn) ? worn.id() : pieces.isEmpty() ? null : pieces.getFirst().id();
            row = 0;
        }
        row = Math.clamp(row, 0, lastRow());
        for (int i = row * COLS; i < Math.min(pieces.size(), (row + ROWS) * COLS); i++) {
            var o = pieces.get(i);
            control(x(i), y(i), 132, 76, o.id(), o.name(), true, "Примерить  ·  " + o.name(),
                    () -> tryOn(o.id())).custom();
        }
        rotateModel(358, 45, 205, 215);
        button(25, 294, 115, 23, "Закрыть", true, false, "", this::onClose);
        if (!shop) {
            Option pick = selected();
            if (pick != null && pick.enabled())
                button(152, 294, 139, 23, "Надеть", true, true, "Заменить текущее украшение",
                        () -> wear(pick));
            else if (remove != null)
                button(152, 294, 139, 23, "Снять украшение", true, true, "Снять текущее украшение",
                        () -> wear(remove)).caption("Снять");
        }
    }

    private int x(int i) { return 26 + i % COLS * 139; }
    private int y(int i) { return 116 + (i / COLS - row) * 84; }
    private int lastRow() { return Math.max(0, Math.ceilDiv(pieces.size(), COLS) - ROWS); }
    private Option selected() {
        return pieces.stream().filter(o -> o.id().equals(inspected)).findFirst().orElse(null);
    }
    private void wear(Option item) {
        if (!shop && item != null && item.enabled() && view.options().contains(item))
            send(Verb.COSMETIC, item.target(), item.id(), 0);
    }
    private void tryOn(ResourceLocation id) {
        if (id.equals(inspected)) return;
        inspected = id;
        refreshControls();
        focus(id);
    }
    private void change(boolean showShop) {
        shop = showShop;
        filter = Filter.ALL;
        row = 0;
        transition();
    }

    @Override protected boolean navigate(int key) {
        if (pieces.isEmpty()) return false;
        int offset = switch (key) {
            case GLFW.GLFW_KEY_UP -> -COLS;
            case GLFW.GLFW_KEY_DOWN -> COLS;
            case GLFW.GLFW_KEY_LEFT -> -1;
            case GLFW.GLFW_KEY_RIGHT -> 1;
            default -> 0;
        };
        if (offset == 0) return false;
        select(Math.clamp(pieces.indexOf(selected()) + offset, 0, pieces.size() - 1));
        return true;
    }

    private void select(int index) {
        row = Math.clamp(row, Math.max(0, index / COLS - ROWS + 1), index / COLS);
        tryOn(pieces.get(index).id());
        focus(inspected);
    }

    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) {
        if (x >= area.x(24) && x < area.x(308) && dy != 0 && lastRow() > 0) {
            int target = Math.clamp(row + (dy > 0 ? -1 : 1), 0, lastRow());
            if (target != row) {
                row = target;
                select(row * COLS);
            }
            return true;
        }
        return super.mouseScrolled(x, y, dx, dy);
    }

    @Override protected void content(CitadelUi ui) {
        ui.title("Портной", 26, 57, 230);
        for (var f : Filter.values()) {
            int x = 26 + f.ordinal() * 37;
            boolean hot = f == pointedKey();
            if (hot || f == filter) MenuSurface.disc(ui, x + 15, 91, 13, ui.theme.tint, ui.theme.key, hot);
            ui.art(f.icon, x + 15, 91, 19, hot || f == filter ? 1f : .76f);
        }
        ui.right(filter.name, 292, 92, 82, ui.theme.key);
        var item = selected();
        var preview = item == null ? worn : item;
        PlayerPreview.draw(ui, centre(), 247, 96, previewAngle, preview == null ? EMPTY : preview.id());
        if (pieces.isEmpty()) {
            ui.art(shop ? Art.MERCHANT : Art.CREST, 56, 167, 47);
            boolean empty = ChoicesScreen.emptyWardrobe(Panel.TAILOR, view.options());
            String heading = shop ? "Лавка закрыта" : empty ? "Гардероб пуст" : "Нет украшений";
            String detail = shop ? "Здесь появятся украшения. Награды за испытания уже доступны в гардеробе."
                    : empty ? "Пройдите испытание на доске, чтобы открыть первое украшение."
                    : "В этой категории пока ничего нет. Выберите другую категорию.";
            ui.scaled(heading, 95, 148, 195, ui.theme.paper, 1.4f);
            ui.lines(ui.wrap(detail, 193), 96, 171, false, ui.theme.label);
        } else {
            for (int i = row * COLS; i < Math.min(pieces.size(), (row + ROWS) * COLS); i++) {
                var o = pieces.get(i);
                int x = x(i), y = y(i);
                boolean hot = o.id().equals(pointedKey());
                ui.row(x, y, 132, 76, item == o, hot);
                if (Filter.of(o.id()) != Filter.ALL) {
                    int feet = y + 54;
                    PlayerPreview.draw(ui, x + 66, feet, 21, (Util.getMillis() % 6000) * .06f, o.id());
                } else MenuArt.option(ui, o, x + 66, y + 28, 39);
                ui.center(o.name(), x + 66, y + 66, 122, ui.theme.paper);
                if (o == worn) ui.art(Art.TICK, x + 118, y + 12, 14);
            }
            if (lastRow() > 0) {
                int top = 116 + row * 130 / lastRow();
                ui.g.fill(301, 116, 302, 276, ui.theme.steel);
                ui.g.fill(300, top, 303, top + 30, ui.theme.key);
            }
        }
        ui.section("Слоты", 558, 81, 60);
        for (var f : List.of(Filter.HEAD, Filter.BACK, Filter.AURA)) {
            int y = 110 + (f == Filter.HEAD ? 0 : f == Filter.BACK ? 44 : 88);
            boolean active = worn != null && Filter.of(worn.id()) == f;
            ui.art(f.icon, 578, y, 22, active ? 1 : .55f);
            ui.center(f.name, 578, y + 17, 66, active ? UiTheme.SUCCESS : ui.theme.subtle);
            if (active) ui.art(Art.TICK, 600, y, 14);
        }
        if (preview != null) {
            ui.center(preview.name() + (preview == worn ? "   ·   Надето" : "   ·   Примерка"),
                    centre(), 278, 287, preview == worn ? UiTheme.SUCCESS : ui.theme.key);
            ui.lines(ui.wrap(preview.description(), 255), centre(), 299, true, ui.theme.label);
        } else ui.center("Без украшения", centre(), 278, 243, ui.theme.label);
        if (pointedKey() instanceof Filter f) {
            int x = 41 + f.ordinal() * 37;
            MenuSurface.action(ui, x - 32, 105, 64, 18, true, true);
            ui.center(f.name, x, 114, 60, ui.theme.base);
        }
        footer(shop ? "Украшения не дают преимуществ в бою"
                : "Одновременно можно надеть одно украшение     Мышь   Повернуть персонажа");
    }
}
