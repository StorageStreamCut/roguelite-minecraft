package dev.lastcitadel.client;

import java.util.Locale;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.V3.*;

/** The shared chest credit is already settled when the personal choices arrive. */
final class RewardScreen extends CitadelScreen {
    private ChoiceKey preview;
    private Action confirm;
    private int detailPage, detailPages;

    RewardScreen(View view) { super(view); }

    private Option selected() {
        for (var item : view.options()) if (ChoiceKey.of(item).equals(preview)) return item;
        return null;
    }

    private int step() { return Math.min(488, 1464 / Math.max(1, view.options().size())); }
    private int start() { return 800 - step() * view.options().size() / 2; }

    @Override protected void build() {
        if (view.options().isEmpty()) return;
        if (selected() == null) {
            preview = ChoiceKey.of(view.options().getFirst());
            detailPage = 0;
        }
        int i = 0;
        for (var item : view.options()) {
            var key = ChoiceKey.of(item);
            control(start() + i++ * step() + 8, 151, step() - 16, 522, key, item.name(), true,
                    "", () -> inspect(key)).custom();
        }
        confirm = button(1153, 726, 367, 67, "Принять награду", selected().enabled(), true, "",
                this::acceptPreview).keycap("Enter");
    }

    @Override protected void inspect(Object key) {
        if (key instanceof ChoiceKey k && !k.equals(preview)) {
            preview = k;
            detailPage = 0;
            confirm.active = selected() != null && selected().enabled();
        }
    }

    @Override protected boolean acceptPreview() {
        var item = selected();
        if (item != null && item.enabled()) send(Verb.REWARD, item.target(), item.id(), 0);
        return true;
    }

    @Override protected boolean navigate(int key) {
        var items = view.options();
        if (items.isEmpty()) return false;
        if (key == GLFW.GLFW_KEY_LEFT || key == GLFW.GLFW_KEY_RIGHT) {
            int move = key == GLFW.GLFW_KEY_LEFT ? -1 : 1;
            focus(ChoiceKey.of(items.get(Math.floorMod(items.indexOf(selected()) + move, items.size()))));
            return true;
        }
        if (key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) return acceptPreview();
        if (detailPages <= 1 || key != GLFW.GLFW_KEY_PAGE_UP && key != GLFW.GLFW_KEY_PAGE_DOWN) return false;
        detailPage = Math.clamp(detailPage + (key == GLFW.GLFW_KEY_PAGE_UP ? -1 : 1), 0, detailPages - 1);
        return true;
    }

    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) {
        return dy != 0 && navigate(dy > 0 ? GLFW.GLFW_KEY_PAGE_UP : GLFW.GLFW_KEY_PAGE_DOWN);
    }

    @Override protected void content(V3 ui) {
        var objective = view.run().objective();
        boolean chest = objective.id().equals(id("treasure"));
        String source = chest ? objective.title().split(" · ", 2)[0] : "";
        ui.banner(source.isEmpty() ? "Личная награда" : source + "  ·  Личная награда", "Выберите награду");
        String[] parts = view.message().split("  ·  ");
        String time = parts[parts.length - 1];
        if (time.matches("[0-9]{1,6} с")) {
            int seconds = Integer.parseInt(time.substring(0, time.length() - 2));
            ui.art(Art.GLASS, 1388, 78, 42);
            ui.center(V3.clock(seconds), 1465, 78, 25, 115, seconds <= 5 ? RED : PALE);
        }
        if (chest) {
            Art mark = source.startsWith("Золот") ? Art.GOLDEN : source.startsWith("Серебр") ? Art.SILVER
                    : source.startsWith("Бронз") ? Art.BRONZE : Art.COIN;
            ui.medal(mark, Art.BRASS, 115, 77, 66);
        }
        String balance = parts.length >= 3 && parts[1].startsWith("+") ? parts[1] : "Общий кошелёк";
        ui.art(Art.COIN, 187, 67, 33);
        ui.title(String.valueOf(view.run().wallet()), 211, 65, 34, 162, PALE);
        ui.label(balance, 168, 102, 17, 245, MUTED);
        if (view.options().isEmpty()) ui.heading("Выбор завершён", 800, 415, 46, 850, GOLD);
        int i = 0;
        for (var item : view.options()) card(ui, item, start() + step() / 2 + i++ * step());
        ui.rule(60, 698, 1480);
        ui.art(crest(self().classId()), 110, 759, 62);
        String kind = view.options().size() == 1 ? "Личная награда" : "Одна на выбор";
        ui.eyebrow(kind + "  ·  " + Words.name(self().classId()), 164, 742, 844);
        var item = selected();
        String duration = item == null ? "" : item.description().startsWith("Уникальная · ")
                ? "Открытая реликвия на этот забег" : item.description().contains(" · Оружие\n")
                ? "Оружие до конца забега" : "Усиление до конца забега";
        ui.title(duration, 162, 778, 33, 792, IVORY);
        footer(ui, "Сравнить награды", "Закрыть", ClientNetwork.menuKey() + "     Вернуться к выбору, пока есть время");
    }

    private void card(V3 ui, Option item, int cx) {
        boolean hot = ChoiceKey.of(item).equals(preview);
        var text = item.description().split("\n", 2);
        String[] caption = text[0].split(" · ", 2);
        boolean hasLabel = text.length == 2 && caption.length == 2;
        String grade = hasLabel ? caption[0] : "Награда";
        int level = switch (grade) {
            case "Уникальная" -> 4;
            case "Золотая" -> 3;
            case "Серебряная" -> 2;
            default -> 1;
        };
        int color = switch (level) {
            case 4 -> 0xffdab2ff;
            case 3 -> GOLD;
            case 2 -> 0xffc7deef;
            default -> 0xffe6b38b;
        };
        int width = step() - 56;
        var lines = ui.wrap(hasLabel ? text[1] : item.description(), 20, width);
        boolean dense = lines.size() > 5;
        int y = dense ? 242 : 285;
        int size = dense ? 160 : 211;
        if (!hot && ChoiceKey.of(item).equals(pointedKey())) ui.art(Art.GLOW, cx, y, 324);
        if (hot) {
            ui.g.fillGradient(cx - step() / 2 + 11, 156, cx + step() / 2 - 11, 677, 0x383e2f1e, 0x04050506);
            ui.art(Art.GLOW, cx, y + 34, 487);
        }
        MenuArt.option(ui, item, cx, y, size);
        ui.art(Art.BRASS, cx, y, size * 132 / 100);
        if (hot) {
            ui.art(Art.COMPASS, cx, y, size * 144 / 100);
            ui.focus(cx, y - size * 56 / 100, 13);
        }
        int row = dense ? 356 : 435;
        for (int j = 0; j < level; j++)
            ui.diamond(cx - 83 + (2 * j - level + 1) * 7, row, 5, color);
        ui.center(grade.toUpperCase(Locale.ROOT), cx + 28, row, 17, 152, color);
        ui.heading(item.name(), cx, row + 41, 36, width, hot ? PALE : IVORY);
        int limit = dense ? 7 : 5;
        int pages = Math.max(1, Math.ceilDiv(lines.size(), limit));
        if (hot) { detailPages = pages; detailPage = Math.min(detailPage, pages - 1); }
        int first = hot ? detailPage * limit : 0;
        ui.lines(lines.subList(first, Math.min(first + limit, lines.size())), cx, row + 83, 20, 26, true, IVORY);
        String note = pages > 1 ? "PgUp / PgDn   ·   " + (first / limit + 1) + " / " + pages
                : hasLabel ? caption[1] + "   ·   " + Words.name(self().classId()) : Words.name(self().classId());
        ui.center(note, cx, 655, 18, width, color);
    }
}
