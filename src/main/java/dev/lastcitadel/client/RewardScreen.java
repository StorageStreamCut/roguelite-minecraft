package dev.lastcitadel.client;

import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** The shared chest credit is already settled when the personal choices arrive. */
final class RewardScreen extends CitadelScreen {
    private final RewardReceipt receipt;
    private ChoiceKey preview;
    private Action confirm;
    private int detailPage, detailPages;

    RewardScreen(View view, RewardReceipt receipt) {
        super(view);
        this.receipt = receipt;
        preview = receipt.reopen();
    }

    @Override public void onClose() {
        if (!pending()) receipt.fold(preview);
        super.onClose();
    }

    Option selected() {
        for (var item : view.options()) if (ChoiceKey.of(item).equals(preview)) return item;
        return null;
    }

    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }

    private int step() { return Math.min(196, 589 / Math.max(1, view.options().size())); }
    private int start() { return 320 - step() * view.options().size() / 2; }

    @Override protected void build() {
        if (view.options().isEmpty()) return;
        if (selected() == null) {
            preview = ChoiceKey.of(view.options().getFirst());
            detailPage = 0;
        }
        int i = 0;
        for (var item : view.options()) {
            var key = ChoiceKey.of(item);
            control(start() + i++ * step() + 2, 89, step() - 5, 177, key, item.name(), true,
                    "", () -> inspect(key)).custom();
        }
        confirm = button(231, 294, 178, 24, "Принять награду", selected().enabled(), true, "",
                this::acceptPreview);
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

    @Override protected void content(CitadelUi ui) {
        var objective = view.run().objective();
        boolean chest = objective.id().equals(id("treasure"));
        String source = chest ? objective.title().split(" · ", 2)[0] : "Личная награда";
        ui.subheading(source, 27, 24, 288);
        ui.title("Выберите награду", 26, 52, 321);
        String[] parts = view.message().split("  ·  ");
        String time = parts[parts.length - 1];
        if (time.matches("[0-9]{1,6} с")) {
            int seconds = Integer.parseInt(time.substring(0, time.length() - 2));
            ui.art(Art.SAND, 370, 52, 17);
            ui.label(clock(seconds), 383, 52, 54, seconds <= 5 ? UiTheme.DANGER : ui.theme.key);
        }
        String balance = parts.length >= 3 && parts[1].startsWith("+") ? parts[1] : "Общий кошелёк";
        String purse = Integer.toString(view.run().wallet());
        ui.right(balance, 575 - ui.measure(purse), 51, 125, ui.theme.label);
        ui.art(Art.COIN, 589 - ui.measure(purse), 51, 16);
        ui.right(purse, 604, 51, 60, ui.theme.paper);
        if (view.options().isEmpty()) ui.center("Выбор завершён", ui.width / 2, 160, 220, ui.theme.key);
        int i = 0;
        for (var item : view.options()) card(ui, item, start() + step() / 2 + i++ * step());
        ui.label("Одна на выбор  ·  " + Words.name(self().classId()), 27, 306, 195, ui.theme.label);
        footer("← →  Осмотр     Esc  Закрыть     " + ClientNetwork.menuKey() + "  Вернуться к выбору");
    }

    private void card(CitadelUi ui, Option item, int cx) {
        var key = ChoiceKey.of(item);
        boolean selected = key.equals(preview);
        var text = item.description().split("\n", 2);
        String[] caption = text[0].split(" · ", 2);
        boolean hasLabel = text.length == 2 && caption.length == 2;
        String grade = hasLabel ? caption[0] : "Награда";
        int color = switch (grade) {
            case "Уникальная" -> 0xffd7c6f0;
            case "Золотая" -> 0xffeddbb6;
            case "Бронзовая" -> 0xffe3bba4;
            default -> ui.theme.key;
        };
        int w = step() - 23;
        boolean hot = key.equals(pointedKey());
        int radius = Math.max(8, Math.min(29, w / 3));
        MenuSurface.disc(ui, cx, 126, radius, ui.theme.base, selected ? color : hot ? ui.theme.paper : ui.theme.steel, selected);
        MenuArt.option(ui, item, cx, 126, radius * 3 / 2);
        ui.center(grade, cx, 171, w, color);
        if (selected) {
            MenuSurface.wash(ui, cx - w / 2, 265, w / 2, 1, 0, color);
            MenuSurface.wash(ui, cx, 265, w / 2, 1, color, 0);
            MenuSurface.diamond(ui, cx, 265, 3, color);
        }
        var name = ui.wrap(item.name(), w);
        var description = ui.wrap(hasLabel ? text[1] : item.description(), w);
        int count = name.size() + description.size();
        int limit = count > 7 ? 6 : 7;
        int pages = Math.max(1, Math.ceilDiv(count, limit));
        if (selected) {
            detailPages = pages;
            detailPage = Math.min(detailPage, pages - 1);
        }
        int page = selected ? detailPage : 0;
        int from = page * limit, to = Math.min(count, from + limit);
        int titles = Math.max(0, Math.min(to, name.size()) - from);
        if (titles > 0) ui.lines(name.subList(from, from + titles), cx, 188, true, ui.theme.paper);
        if (to > name.size()) ui.lines(description.subList(Math.max(0, from - name.size()), to - name.size()),
                cx, 188 + titles * 11, true, ui.theme.label);
        if (pages > 1) ui.center("PgUp/Dn " + (page + 1) + "/" + pages, cx, 254, w, ui.theme.key);
    }
}
