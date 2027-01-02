package dev.lastcitadel.client;

import java.util.List;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** Event decisions and the generic class list. Only a paid event asks for a second decision. */
final class ChoicesScreen extends CitadelScreen {
    private static final int PAGE = 5;
    private int page, detail, detailPages;
    private ChoiceKey preview;
    private PurchaseQuote quote;
    private Action accept;
    private String warning = "";
    private int until;

    ChoicesScreen(View view) { super(view); }

    static boolean applied(Panel panel, Option item) {
        return (panel == Panel.CHALLENGES || panel == Panel.TAILOR) && !item.enabled();
    }

    static boolean emptyWardrobe(Panel panel, List<Option> items) {
        return panel == Panel.TAILOR && items.stream().allMatch(o -> o.id().equals(EMPTY) && !o.enabled());
    }

    static String decisionTime(int ticksLeft) {
        return ticksLeft > 0 ? "На выбор  ·  " + clock(Math.ceilDiv(ticksLeft, 20)) : "";
    }

    @Override void update(View next) {
        boolean invalid = quote != null && (!quote.matches(next) || next.result() != Result.OK);
        if (invalid) {
            warning = quote.wallet() != next.run().wallet()
                    ? "Баланс изменился  ·  " + quote.wallet() + " → " + next.run().wallet()
                    : "Предложение изменилось. Проверьте выбор.";
            until = ticks + 80;
            quote = null;
        }
        super.update(next);
        if (invalid) transition();
    }

    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }
    @Override protected int centre() { return 430; }

    private boolean event() { return panel() == Panel.EVENT; }
    private int pages() { return Math.max(1, Math.ceilDiv(view.options().size(), PAGE)); }
    private Option current() {
        return view.options().stream().filter(o -> ChoiceKey.of(o).equals(preview)).findFirst().orElse(null);
    }
    private boolean allowed(Option o) {
        return o != null && o.enabled() && (!event() || view.run().wallet() >= o.price());
    }

    @Override protected void build() {
        if (quote != null) {
            button(297, 251, 127, 24, "Отмена", true, false, "К вариантам", this::cancel);
            button(431, 251, 136, 24, "Подтвердить", quote.matches(view), true, "", this::confirm);
            return;
        }
        var options = view.options();
        page = Math.min(page, pages() - 1);
        if (current() == null && !options.isEmpty()) preview = ChoiceKey.of(options.get(page * PAGE));
        if (current() != null) page = options.indexOf(current()) / PAGE;
        for (int i = page * PAGE; i < Math.min(options.size(), (page + 1) * PAGE); i++) {
            var o = options.get(i);
            ChoiceKey key = ChoiceKey.of(o);
            control(27, 82 + i % PAGE * 36, 208, 33, key, o.name(), true, "",
                    () -> { inspect(key); acceptPreview(); }).custom();
        }
        if (pages() > 1) {
            button(27, 269, 26, 18, "<", page > 0, false, "Назад", () -> changePage(-1));
            button(133, 269, 26, 18, ">", page + 1 < pages(), false, "Далее", () -> changePage(1));
        }
        button(25, 298, 130, 23, "Закрыть", true, false, "", this::onClose);
        accept = button(332, 296, 196, 24, "Выбрать", false, true, "", this::acceptPreview);
        caption();
    }

    private void caption() {
        var o = current();
        accept.active = allowed(o);
        if (o == null) return;
        String primary = o.price() > 0 ? "Оплатить  ·  " + o.price()
                : o.id().getPath().endsWith("_decline") ? o.name() : "Выбрать";
        accept.caption(accept.active ? primary : view.run().wallet() < o.price() ? "Недостаточно монет" : "Недоступно");
    }

    private void changePage(int by) {
        page = Math.clamp(page + by, 0, pages() - 1);
        preview = null;
        detail = 0;
        transition();
    }

    @Override protected void inspect(Object key) {
        if (key instanceof ChoiceKey k && quote == null && !k.equals(preview)) {
            detail = 0;
            preview = k;
            caption();
        }
    }

    @Override protected void hover(Object key) { inspect(key); }

    @Override protected boolean navigate(int key) {
        var stock = view.options();
        if (quote != null || stock.isEmpty()) return false;
        if (key == GLFW.GLFW_KEY_UP || key == GLFW.GLFW_KEY_DOWN) {
            int move = key == GLFW.GLFW_KEY_UP ? -1 : 1;
            int idx = Math.floorMod(stock.indexOf(current()) + move, stock.size());
            inspect(ChoiceKey.of(stock.get(idx)));
            if (page != idx / PAGE) transition();
            focus(preview);
            return true;
        }
        if (key == GLFW.GLFW_KEY_PAGE_UP || key == GLFW.GLFW_KEY_PAGE_DOWN) {
            int move = key == GLFW.GLFW_KEY_PAGE_UP ? -1 : 1;
            if (detailPages > 1) detail = Math.clamp(detail + move, 0, detailPages - 1);
            else if (pages() > 1) changePage(move);
            return true;
        }
        return false;
    }

    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) {
        if (dy == 0 || quote != null) return false;
        if (x > width / 2.0 && detailPages > 1)
            return navigate(dy < 0 ? GLFW.GLFW_KEY_PAGE_DOWN : GLFW.GLFW_KEY_PAGE_UP);
        return navigate(dy < 0 ? GLFW.GLFW_KEY_DOWN : GLFW.GLFW_KEY_UP);
    }

    @Override protected boolean acceptPreview() {
        if (pending()) return true;
        if (quote != null) { confirm(); return true; }
        var item = current();
        if (!allowed(item)) return true;
        if (event() && item.price() > 0) {
            quote = PurchaseQuote.of(view, item);
            transition();
        } else perform(item);
        return true;
    }

    private void cancel() {
        quote = null;
        transition();
        if (preview != null) focus(preview);
    }

    private void confirm() {
        var q = quote;
        if (q == null || pending()) return;
        if (!q.matches(view)) { cancel(); return; }
        quote = null;
        perform(q.offer());
        transition();
    }

    @Override public void onClose() {
        if (quote != null) cancel();
        else super.onClose();
    }

    private void perform(Option o) {
        if (!allowed(o) || !view.options().contains(o)) return;
        if (panel() == Panel.CLASS) send(Verb.SELECT_CLASS, o.target(), o.id(), 0);
        else if (event()) send(Verb.EVENT, o.target(), o.id(), 0);
    }

    @Override protected void content(CitadelUi ui) {
        var objective = view.run().objective();
        int left = objective.ticksLeft();
        ui.subheading(event() ? "Событие   /   Этап " + view.run().stage() : "Группа", 27, 25, 240);
        ui.title(event() && !objective.title().isBlank() ? objective.title() : title.getString(), 26, 55, 317);
        if (event()) {
            ui.label(decisionTime(left), 356, 53, 141, left <= 100 ? UiTheme.DANGER : ui.theme.key);
            ui.art(Art.COIN, 520, 53, 16);
            ui.label(Integer.toString(view.run().wallet()), 536, 53, 75, ui.theme.paper);
        }
        if (quote != null) {
            var o = quote.offer();
            MenuSurface.disc(ui, 137, 171, 53, ui.theme.base, ui.theme.key, true);
            MenuArt.option(ui, o, 137, 171, 67);
            ui.section("Общая трата", 297, 104, 267);
            ui.lines(ui.wrap("Оплатить «" + o.name() + "»?", 267), 298, 137, false, ui.theme.paper);
            ui.label("Общий кошелёк", 298, 183, 270, ui.theme.label);
            ui.scaled(quote.wallet() + "  −  " + o.price() + "  =  " + (quote.wallet() - o.price()),
                    297, 210, 264, ui.theme.key, 1.65f);
            footer("Enter   Подтвердить       Esc   Отмена");
            return;
        }
        var stock = view.options();
        if (stock.isEmpty()) ui.label("Нет доступных вариантов", 28, 138, 225, ui.theme.label);
        for (int i = page * PAGE; i < Math.min(stock.size(), (page + 1) * PAGE); i++) {
            var o = stock.get(i);
            var key = ChoiceKey.of(o);
            int y = 98 + i % PAGE * 36;
            ui.row(27, y - 16, 208, 33, key.equals(preview), key.equals(pointedKey()));
            MenuArt.option(ui, o, 45, y, 22);
            String suffix = o.price() > 0 ? Integer.toString(o.price()) : "";
            ui.label(o.name(), 65, y, 156 - ui.measure(suffix), allowed(o) ? ui.theme.paper : ui.theme.subtle);
            ui.right(suffix, 228, y, 49, ui.theme.key);
        }
        if (pages() > 1) ui.center((page + 1) + " / " + pages(), 93, 278, 64, ui.theme.label);
        var o = current();
        if (o != null) {
            int cx = centre();
            MenuSurface.disc(ui, cx, 129, 44, ui.theme.base, ui.theme.key, true);
            MenuArt.option(ui, o, cx, 129, 58);
            int max = 301;
            float size = Math.clamp(max / (float)Math.max(1, ui.measure(o.name())), 1f, 1.55f);
            ui.scaled(o.name(), cx - Math.min(max, Math.round(ui.measure(o.name()) * size)) / 2, 198, max, ui.theme.paper, size);
            String text = (ui.measure(o.name()) > max ? o.name() + "\n" : "") + o.description();
            var lines = ui.wrap(text, max);
            detailPages = Math.max(1, Math.ceilDiv(lines.size(), 5));
            detail = Math.min(detail, detailPages - 1);
            int from = detail * 5;
            ui.lines(lines.subList(from, Math.min(from + 5, lines.size())), cx, 221, true, ui.theme.label);
            if (detailPages > 1) ui.right("PgUp/Dn  " + (detail + 1) + "/" + detailPages, 608, 275, 110, ui.theme.key);
            if (event()) {
                int remaining = view.run().wallet() - o.price();
                String note = remaining < 0 ? "Не хватает монет  ·  " + -remaining : !o.enabled() ? "Недоступно"
                        : o.price() == 0 ? "Без оплаты" : "Останется у группы  ·  " + remaining;
                ui.center(note, cx, 277, 173, allowed(o) ? ui.theme.key : UiTheme.DANGER);
            }
        }
        footer(event() ? (leader() ? "Лидер группы" : "Участник группы") + "     ↑ ↓   Выбор     Esc   Закрыть"
                : "↑ ↓   Осмотр     Tab   Далее     Esc   Закрыть");
        if (ticks < until) feedback(warning, UiTheme.DANGER);
    }
}
