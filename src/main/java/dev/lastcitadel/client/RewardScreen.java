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

    @Override protected int panelWidth() { return 354; }
    @Override protected int panelHeight() { return 192; }

    private int step() { return Math.min(146, 339 / Math.max(1, view.options().size())); }
    private int start() { return 177 - step() * view.options().size() / 2; }

    @Override protected void build() {
        if (view.options().isEmpty()) return;
        if (selected() == null) {
            preview = ChoiceKey.of(view.options().getFirst());
            detailPage = 0;
        }
        int i = 0;
        for (var item : view.options()) {
            var key = ChoiceKey.of(item);
            control(start() + i++ * step() + 1, 42, step() - 3, 104, key, item.name(), true,
                    "", () -> inspect(key)).custom();
        }
        confirm = button(190, 152, 155, 19, "Принять награду", selected().enabled(), true, "",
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
        ui.header(source);
        String[] parts = view.message().split("  ·  ");
        String time = parts[parts.length - 1];
        if (time.matches("[0-9]{1,6} с")) {
            int seconds = Integer.parseInt(time.substring(0, time.length() - 2));
            ui.label(clock(seconds), 10, 32, 54, seconds <= 5 ? UiTheme.DANGER : ui.theme.key);
        }
        String balance = parts.length >= 3 && parts[1].startsWith("+") ? parts[1] : "Общий кошелёк";
        ui.right(balance, ui.width - 30 - ui.measure(String.valueOf(view.run().wallet())), 32, 155, ui.theme.label);
        ui.wallet(view.run().wallet());
        if (view.options().isEmpty()) ui.center("Выбор завершён", ui.width / 2, 91, 220, ui.theme.key);
        int i = 0;
        for (var item : view.options()) card(ui, item, start() + step() / 2 + i++ * step());
        ui.label("Одна на выбор  ·  " + Words.name(self().classId()), 10, 162, 175, ui.theme.label);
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
        int w = step() - 11;
        ui.row(cx - step() / 2 + 1, 42, step() - 3, 104, selected, key.equals(pointedKey()));
        // One line for icon + rarity leaves seven full text lines in the same card.
        int captionWidth = Math.min(w, 23 + ui.measure(grade));
        int left = cx - captionWidth / 2;
        MenuArt.option(ui, item, left + 10, 55, 20);
        ui.label(grade, left + 23, 55, w - 23, color);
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
        if (titles > 0) ui.lines(name.subList(from, from + titles), cx, 72, true, ui.theme.paper);
        if (to > name.size()) ui.lines(description.subList(Math.max(0, from - name.size()), to - name.size()),
                cx, 72 + titles * 11, true, ui.theme.label);
        if (pages > 1) ui.center("PgUp/Dn " + (page + 1) + "/" + pages, cx, 138, w, ui.theme.key);
    }
}
