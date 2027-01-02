package dev.lastcitadel.client;

import dev.lastcitadel.client.animation.CosmeticFigure;
import java.util.List;
import net.minecraft.Util;
import net.minecraft.resources.ResourceLocation;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.Art;

/** The catalogue has no server action. The existing profile can wear a single unlocked reward. */
final class TailorScreen extends CitadelScreen {
    private static final int COLS = 2, ROWS = 2;
    private enum Filter {
        ALL("Все", Art.ROSE), HEAD("Голова", Art.CROWN), SHOULDERS("Плечи", Art.GUARD),
        BACK("Спина", Art.BANNER), WINGS("Крылья", Art.DASH), AURA("Ауры", Art.GRACE),
        TRAIL("След", Art.STRIDE), PET("Спутники", Art.HUNT), SPAWN("Появление", Art.STAR);
        final String name;
        final Art icon;
        Filter(String name, Art icon) { this.name = name; this.icon = icon; }
        static Filter of(ResourceLocation key) {
            if (key.equals(id("dawn_wreath"))) return HEAD;
            if (key.equals(id("pilgrim_trail"))) return TRAIL;
            return ALL;
        }
    }

    /** Centre and scale in the source figure's 16-unit grid. Never represent a display as a free Option. */
    private record Display(float x, float y, float z, int scale, int actor, int tilt) {}
    private record Piece(ResourceLocation key, String name, String caption, Filter slot, Display display, Option reward) {
        static Piece unlocked(Option o) {
            return new Piece(o.id(), o.name(), o.name(), Filter.of(o.id()), null, o);
        }
    }

    private static final List<Piece> CATALOGUE = List.of(
            new Piece(id("plague_beak_visor"), "Латунный клюв дознавателя", "Латунный клюв", Filter.HEAD,
                    new Display(0, 27, -6, 62, 94, 0), null),
            new Piece(id("wyrm_ridge_pauldron"), "Наплечник драконьего гребня", "Драконий гребень", Filter.SHOULDERS,
                    new Display(9.5f, 24, 0, 54, 91, -3), null),
            new Piece(id("astral_quill_tome"), "Гримуар с пишущим пером", "Гримуар с пером", Filter.AURA,
                    new Display(16.5f, 29, -2.5f, 46, 83, -5), null),
            new Piece(id("clockwork_lantern_raven"), "Железный Ворон-Фонарщик", "Ворон-Фонарщик", Filter.PET,
                    new Display(-15.5f, 31, 4, 33, 75, -4), null),
            new Piece(id("hearth_ember_trail"), "Угли угасшего очага", "Угли очага", Filter.TRAIL,
                    new Display(0, 3, 21, 28, 62, -24), null),
            new Piece(id("eclipse_ascension_spawn"), "Явление из затмения", "Затмение", Filter.SPAWN,
                    new Display(0, 0, 0, 24, 87, -13), null));

    static List<ResourceLocation> catalogueKeys() {
        return CATALOGUE.stream().map(Piece::key).toList();
    }

    private boolean shop;
    private Filter filter = Filter.ALL;
    private int row;
    private ResourceLocation inspected;
    private List<Piece> pieces = List.of();
    private Option worn, remove;

    TailorScreen(View view) { super(view); }

    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }
    @Override protected int centre() { return 461; }

    @Override protected void build() {
        button(25, 13, 76, 20, "Магазин", !shop, false, "Витрина украшений", () -> change(true)).tab(shop);
        button(108, 13, 82, 20, "Гардероб", shop, false, "Открытые украшения", () -> change(false)).tab(!shop);
        for (var f : Filter.values())
            control(fx(f) - 13, 78, 26, 26, f, f.name, true, f.name, () -> {
                filter = f;
                row = 0;
                inspected = null;
                transition();
            }).custom();
        worn = view.options().stream().filter(o -> !o.id().equals(EMPTY) && ChoicesScreen.applied(panel(), o))
                .findFirst().orElse(null);
        remove = view.options().stream().filter(o -> o.id().equals(EMPTY) && o.enabled()).findFirst().orElse(null);
        var source = shop ? CATALOGUE.stream() : view.options().stream()
                .filter(o -> !o.id().equals(EMPTY)).map(Piece::unlocked);
        pieces = source.filter(o -> filter == Filter.ALL || o.slot == filter).toList();
        if (selected() == null) {
            inspected = pieces.stream().filter(p -> p.reward != null && p.reward.equals(worn))
                    .map(Piece::key).findFirst().orElse(pieces.isEmpty() ? null : pieces.getFirst().key);
            row = 0;
        }
        row = Math.clamp(row, 0, lastRow());
        for (int i = row * COLS; i < Math.min(pieces.size(), (row + ROWS) * COLS); i++) {
            var o = pieces.get(i);
            control(x(i), y(i), 132, 76, o.key, o.name, true, "Примерить  ·  " + o.name,
                    () -> tryOn(o.key)).custom();
        }
        rotateModel(324, 46, shop ? 282 : 230, 216);
        button(25, 294, 115, 23, "Закрыть", true, false, "", this::onClose);
        if (!shop) {
            var pick = selected();
            if (pick != null && pick.reward.enabled())
                button(152, 294, 139, 23, "Надеть", true, true, "Заменить текущее украшение",
                        () -> wear(pick.reward));
            else if (pick != null && pick.reward.equals(worn) && remove != null)
                button(152, 294, 139, 23, "Снять украшение", true, true, "Снять текущее украшение",
                        () -> wear(remove)).caption("Снять");
        }
    }

    private int fx(Filter f) { return 39 + f.ordinal() * 30; }
    private int x(int i) { return 26 + i % COLS * 139; }
    private int y(int i) { return 116 + (i / COLS - row) * 84; }
    private int lastRow() { return Math.max(0, Math.ceilDiv(pieces.size(), COLS) - ROWS); }
    private Piece selected() {
        return pieces.stream().filter(o -> o.key.equals(inspected)).findFirst().orElse(null);
    }
    private void wear(Option item) {
        if (!shop && item != null && item.enabled() && view.options().contains(item))
            send(Verb.COSMETIC, item.target(), item.id(), 0);
    }
    private void tryOn(ResourceLocation id) {
        for (int i = 0; i < pieces.size(); i++) {
            if (pieces.get(i).key.equals(id)) { select(i, row); return; }
        }
    }
    private void change(boolean showShop) {
        shop = showShop;
        filter = Filter.ALL;
        inspected = null;
        row = 0;
        transition();
    }

    @Override protected boolean navigate(int key) {
        if (getFocused() instanceof Action action && action.focusKey() instanceof Filter current
                && (key == GLFW.GLFW_KEY_LEFT || key == GLFW.GLFW_KEY_RIGHT)) {
            var filters = Filter.values();
            focus(filters[Math.floorMod(current.ordinal() + (key == GLFW.GLFW_KEY_LEFT ? -1 : 1), filters.length)]);
            return true;
        }
        if (pieces.isEmpty()) return false;
        int offset = switch (key) {
            case GLFW.GLFW_KEY_UP -> -COLS;
            case GLFW.GLFW_KEY_DOWN -> COLS;
            case GLFW.GLFW_KEY_LEFT -> -1;
            case GLFW.GLFW_KEY_RIGHT -> 1;
            default -> 0;
        };
        if (offset == 0) return false;
        int index = Math.clamp(pieces.indexOf(selected()) + offset, 0, pieces.size() - 1);
        select(index, Math.clamp(row, Math.max(0, index / COLS - ROWS + 1), index / COLS));
        return true;
    }

    private void select(int index, int top) {
        var next = pieces.get(index).key;
        // A wheel step can leave the same item selected on a different row. Its native
        // target (and the targets around it) must move with the preview in that case too.
        if (row != top || !next.equals(inspected)) {
            row = top;
            inspected = next;
            refreshControls();
        }
        focus(inspected);
    }

    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) {
        if (x >= area.x(24) && x < area.x(308) && y >= area.y(110) && y < area.y(282)
                && dy != 0 && lastRow() > 0) {
            int target = Math.clamp(row + (dy > 0 ? -1 : 1), 0, lastRow());
            if (target != row) {
                int index = pieces.indexOf(selected());
                int first = target * COLS;
                int end = Math.min(pieces.size(), first + ROWS * COLS);
                select(Math.clamp(index, first, end - 1), target);
            }
            return true;
        }
        return super.mouseScrolled(x, y, dx, dy);
    }

    @Override protected void content(CitadelUi ui) {
        ui.title("Портной", 26, 57, 143);
        ui.right(filter.name, 291, 57, 107, ui.theme.key);
        for (var f : Filter.values()) {
            int x = fx(f);
            boolean hot = f == pointedKey();
            if (hot || f == filter) MenuSurface.disc(ui, x, 91, 13, ui.theme.tint, ui.theme.key, hot);
            ui.art(f.icon, x, 91, 19, hot || f == filter ? 1f : .76f);
        }
        var item = selected();
        if (pieces.isEmpty()) {
            ui.art(shop ? Art.MERCHANT : Art.CREST, 56, 167, 47);
            boolean empty = !shop && ChoicesScreen.emptyWardrobe(Panel.TAILOR, view.options());
            ui.scaled(empty ? "Гардероб пуст" : "Нет украшений", 95, 148, 195, ui.theme.paper, 1.4f);
            String detail = empty ? "Пройдите испытание на доске, чтобы открыть первое украшение."
                    : "В этой категории пока ничего нет. Выберите другую категорию.";
            ui.lines(ui.wrap(detail, 193), 96, 171, false, ui.theme.label);
        } else {
            for (int i = row * COLS; i < Math.min(pieces.size(), (row + ROWS) * COLS); i++) {
                var o = pieces.get(i);
                int x = x(i), y = y(i);
                boolean hot = o.key.equals(pointedKey());
                ui.row(x, y, 132, 76, item == o, hot);
                float yaw = (Util.getMillis() % 9600) * .0375f;
                if (o.display != null) {
                    var d = o.display;
                    CosmeticFigure.draw(ui, o.key, x + 65, y + 31, d.scale, yaw, -23, d.x, d.y, d.z);
                    ui.right("Цена —", x + 126, y + 10, 47, ui.theme.key);
                } else {
                    PlayerPreview.draw(ui, x + 66, y + 54, 21, yaw, o.key);
                    if (o.reward.equals(worn)) ui.art(Art.TICK, x + 118, y + 12, 14);
                }
                ui.center(o.caption, x + 66, y + 66, 122, ui.theme.paper);
            }
            if (lastRow() > 0) {
                int top = 116 + row * 130 / lastRow();
                ui.g.fill(301, 116, 302, 276, ui.theme.steel);
                ui.g.fill(300, top, 303, top + 30, ui.theme.key);
            }
        }
        if (shop) ui.right("Только примерка", 288, 306, 136, ui.theme.label);
        else slots(ui);
        fitting(ui, item);
        if (pointedKey() instanceof Filter f) {
            int x = fx(f);
            MenuSurface.action(ui, x - 32, 105, 64, 18, true, true);
            ui.center(f.name, x, 114, 60, ui.theme.base);
        }
        footer(shop ? "Цены и покупки пока недоступны     Мышь   Повернуть персонажа"
                : "Одновременно можно надеть одно украшение     Мышь   Повернуть персонажа");
    }

    private void slots(CitadelUi ui) {
        ui.section("Слоты", 558, 67, 60);
        int y = 93;
        for (var f : List.of(Filter.HEAD, Filter.BACK, Filter.AURA, Filter.TRAIL)) {
            boolean active = worn != null && Filter.of(worn.id()) == f;
            ui.art(f.icon, 578, y, 22, active ? 1 : .55f);
            ui.center(f.name, 578, y + 17, 66, active ? UiTheme.SUCCESS : ui.theme.subtle);
            if (active) ui.art(Art.TICK, 600, y, 14);
            y += 42;
        }
    }

    private void fitting(CitadelUi ui, Piece preview) {
        if (preview != null && preview.display != null) {
            var d = preview.display;
            int feet = preview.slot == Filter.TRAIL ? 215 : 239;
            float angle = previewAngle + (preview.slot == Filter.TRAIL ? 32 : 0);
            PlayerPreview.draw(ui, centre(), feet, d.actor, angle, d.tilt, EMPTY);
            CosmeticFigure.draw(ui, preview.key, centre(), feet, d.actor, PlayerPreview.FACING + angle, d.tilt, 0, 0, 0);
            ui.center(preview.name, centre(), 278, 293, ui.theme.key);
            ui.center(preview.slot == Filter.SPAWN ? "Появление   ·   Примерка кольца" : preview.slot.name + "   ·   Примерка",
                    centre(), 300, 272, ui.theme.label);
            return;
        }
        PlayerPreview.draw(ui, centre(), 247, 96, previewAngle, preview == null ? EMPTY : preview.key);
        if (preview == null) {
            ui.center("Без примерки", centre(), 278, 243, ui.theme.label);
            return;
        }
        boolean active = preview.reward.equals(worn);
        ui.center(preview.name + (active ? "   ·   Надето" : "   ·   Примерка"),
                centre(), 278, 287, active ? UiTheme.SUCCESS : ui.theme.key);
        ui.lines(ui.wrap(preview.reward.description(), 255), centre(), 299, true, ui.theme.label);
    }
}
