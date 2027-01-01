package dev.lastcitadel.client;

import dev.lastcitadel.client.classselect.WeaponPreview;
import java.util.List;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** The merchant, events and lobby catalogues share a browsable list and a separate inspection area. */
final class ChoicesScreen extends CitadelScreen {
    private static final int PAGE = 5;
    private List<Option> stock = List.of();
    private int page, pages, detailPage, detailPages;
    private ChoiceKey preview;
    private PurchaseQuote quote;
    private Action accept;
    private Option finish;
    private String feedback = "", purchase = "";
    private int feedbackUntil;
    private boolean error;

    ChoicesScreen(View view) { super(view); }

    private boolean merchant() { return panel() == Panel.SHOP; }
    private boolean wallet() { return merchant() || panel() == Panel.EVENT; }
    private boolean readOnly() { return panel() == Panel.RELICS || panel() == Panel.ARMORY; }
    // Profiles.options only lists unlocked items. In these two panels the disabled row is the current setting.
    static boolean applied(Panel panel, Option item) {
        return (panel == Panel.CHALLENGES || panel == Panel.TAILOR) && !item.enabled();
    }

    static boolean emptyWardrobe(Panel panel, List<Option> items) {
        return panel == Panel.TAILOR && items.stream().allMatch(o -> o.id().equals(EMPTY) && !o.enabled());
    }

    private String name(Option item) {
        if (panel() == Panel.TAILOR && item.id().equals(EMPTY) && !item.enabled()) return "Без украшения";
        return item.name();
    }

    @Override protected void acknowledged(View reply) {
        if (!purchase.isEmpty() && reply.result() == Result.OK) {
            feedback = purchase;
            error = false;
            feedbackUntil = ticks + 80;
        }
        purchase = "";
    }

    @Override void update(View next) {
        boolean invalid = quote != null && (!quote.matches(next) || next.result() != Result.OK);
        if (invalid) {
            feedback = quote.wallet() != next.run().wallet()
                    ? "Баланс изменился  ·  " + quote.wallet() + " → " + next.run().wallet()
                    : "Предложение изменилось. Проверьте выбор.";
            error = true;
            feedbackUntil = ticks + 80;
            quote = null;
        }
        super.update(next);
        if (invalid) refreshControls();
    }

    private boolean isFinish(Option item) {
        return merchant() && item.target().equals(view.run().runId()) && item.id().equals(id("leave_market"));
    }

    private boolean wardrobeHint() { return emptyWardrobe(panel(), view.options()); }

    @Override protected int panelWidth() { return quote != null ? 262 : wardrobeHint() ? 254 : 350; }
    @Override protected int panelHeight() { return quote != null ? 140 : wardrobeHint() ? 110 : 196; }

    @Override protected void build() {
        if (quote != null) {
            button(9, 100, 118, 19, "Отмена", true, false, "", this::cancel);
            button(135, 100, 118, 19, "Подтвердить", true, true, "", this::confirm);
            return;
        }
        boolean opening = stock.isEmpty();
        finish = view.options().stream().filter(this::isFinish).findFirst().orElse(null);
        stock = view.options().stream().filter(o -> !isFinish(o)).toList();
        if (wardrobeHint()) {
            stock = List.of();
            preview = null;
            accept = null;
            button(71, 68, 112, 19, "Закрыть", true, false, "", this::onClose);
            return;
        }
        pages = Math.max(1, Math.ceilDiv(stock.size(), PAGE));
        page = Math.min(page, pages - 1);
        var selected = current();
        if (opening) selected = stock.stream().filter(o -> applied(panel(), o)).findFirst().orElse(null);
        if (selected == null && !stock.isEmpty()) selected = stock.get(page * PAGE);
        preview = selected == null ? null : ChoiceKey.of(selected);
        if (selected != null) page = stock.indexOf(selected) / PAGE;
        for (int i = page * PAGE; i < Math.min(stock.size(), (page + 1) * PAGE); i++) {
            var o = stock.get(i);
            ChoiceKey key = ChoiceKey.of(o);
            control(8, row(i), 155, stride() - 1, key, name(o), true, "",
                    () -> {
                        select(key);
                        if (!merchant() && !readOnly()) acceptPreview();
                    }).custom();
        }
        if (panel() == Panel.ARMORY && selected != null) rotateModel(198, 33, 116, 59);
        if (pages > 1) {
            button(8, 136, 28, 16, "<", page > 0, false, "Назад", () -> turn(-1));
            button(135, 136, 28, 16, ">", page + 1 < pages, false, "Далее", () -> turn(1));
        }
        if (finish != null)
            button(8, 156, 155, 19, finish.name(), leader() && finish.enabled(), false,
                    leader() ? "Порталы откроются для всей группы" : "Покупки завершает лидер",
                    () -> perform(finish));
        else button(8, 156, 155, 19, "Закрыть", true, false, "", this::onClose);
        accept = !readOnly() && !stock.isEmpty()
                ? button(171, 156, 171, 19, merchant() ? "Купить" : "Выбрать", false, true, "", this::acceptPreview)
                : null;
        updateAction();
    }

    private void updateAction() {
        var item = current();
        if (accept == null || item == null) return;
        accept.active = item.enabled() && (!wallet() || view.run().wallet() >= item.price());
        if (applied(panel(), item)) {
            accept.caption(panel() == Panel.CHALLENGES ? "Выбрано" : item.id().equals(EMPTY) ? "Снято" : "Надето");
            return;
        }
        String label = verbLabel(item) + (item.price() > 0 ? "  ·  " + item.price() : "");
        accept.caption(accept.active ? label : wallet() && view.run().wallet() < item.price()
                ? "Недостаточно монет" : "Недоступно");
    }

    private boolean revive(Option o) {
        return merchant() && PurchaseQuote.verb(o, view.run().runId()) == Verb.REVIVE;
    }

    private Member target(Option o) {
        return view.party().players().stream().filter(m -> m.id().equals(o.target())).findFirst().orElse(null);
    }

    private String recipient(Option o) {
        var m = target(o);
        return m == null ? o.name() : m.name();
    }

    private String verbLabel(Option o) {
        if (revive(o)) return "Возродить";
        if (merchant()) return "Купить";
        if (panel() == Panel.TAILOR) return o.id().equals(EMPTY) ? "Снять" : "Надеть";
        if (panel() == Panel.EVENT && o.price() == 0 && o.id().getPath().endsWith("_decline")) return o.name();
        return o.price() > 0 ? "Оплатить" : "Выбрать";
    }

    private int stride() { return pages > 1 ? 19 : 22; }
    private int row(int index) { return 40 + index % PAGE * stride(); }

    private Option current() {
        if (preview == null) return null;
        for (var item : stock) if (preview.equals(ChoiceKey.of(item))) return item;
        return null;
    }

    private void turn(int by) {
        page = Math.clamp(page + by, 0, pages - 1);
        preview = null;
        detailPage = 0;
        refreshControls();
    }

    private void select(ChoiceKey key) {
        if (!key.equals(preview)) {
            detailPage = 0;
            previewAngle = 0;
        }
        preview = key;
        updateAction();
    }

    @Override protected void inspect(Object key) {
        if (key instanceof ChoiceKey k && quote == null) select(k);
    }

    @Override protected boolean navigate(int key) {
        if (quote != null || stock.isEmpty()) return false;
        if (key == GLFW.GLFW_KEY_UP || key == GLFW.GLFW_KEY_DOWN) {
            int move = key == GLFW.GLFW_KEY_UP ? -1 : 1;
            int idx = Math.floorMod(stock.indexOf(current()) + move, stock.size());
            select(ChoiceKey.of(stock.get(idx)));
            if (page != idx / PAGE) refreshControls();
            focus(preview);
            return true;
        }
        if (key == GLFW.GLFW_KEY_PAGE_UP || key == GLFW.GLFW_KEY_PAGE_DOWN) {
            int move = key == GLFW.GLFW_KEY_PAGE_UP ? -1 : 1;
            if (detailPages > 1) detailPage = Math.clamp(detailPage + move, 0, detailPages - 1);
            else if (pages > 1) turn(move);
            return true;
        }
        if ((key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER)
                && getFocused() instanceof Action a && a.focusKey() instanceof ChoiceKey) return acceptPreview();
        return false;
    }

    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) {
        if (quote == null && dy != 0 && !stock.isEmpty()) {
            if (x > width / 2.0 && detailPages > 1)
                detailPage = Math.clamp(detailPage + (dy < 0 ? 1 : -1), 0, detailPages - 1);
            else navigate(dy < 0 ? GLFW.GLFW_KEY_DOWN : GLFW.GLFW_KEY_UP);
            return true;
        }
        return super.mouseScrolled(x, y, dx, dy);
    }

    @Override protected boolean acceptPreview() {
        if (pending()) return true;
        if (quote != null) { confirm(); return true; }
        var item = current();
        if (item == null || readOnly() || !item.enabled() || wallet() && view.run().wallet() < item.price()) return true;
        if (merchant() || panel() == Panel.EVENT && item.price() > 0) {
            quote = PurchaseQuote.of(view, item);
            refreshControls();
        } else perform(item);
        return true;
    }

    private void cancel() {
        quote = null;
        refreshControls();
        if (preview != null) focus(preview);
    }

    private void confirm() {
        var q = quote;
        if (q == null || pending()) return;
        if (!q.matches(view)) { cancel(); return; }
        quote = null;
        perform(q.offer());
        refreshControls();
    }

    @Override public void onClose() {
        if (quote != null) cancel();
        else super.onClose();
    }

    private void perform(Option o) {
        if (pending() || !o.enabled() || !view.options().contains(o)) return;
        Verb verb = switch (panel()) {
            case CLASS -> Verb.SELECT_CLASS;
            case TAILOR -> Verb.COSMETIC;
            case CHALLENGES -> Verb.CHALLENGE;
            case EVENT -> Verb.EVENT;
            case SHOP -> PurchaseQuote.verb(o, view.run().runId());
            default -> throw new IllegalStateException("Read-only panel");
        };
        purchase = switch (verb) {
            case BUY -> "Куплено  ·  " + o.name();
            case REVIVE -> "Возрождение  ·  " + recipient(o);
            default -> "";
        };
        feedbackUntil = 0;
        send(verb, o.target(), o.id(), 0);
    }

    @Override protected void content(CitadelUi ui) {
        if (quote != null) { confirmation(ui); return; }
        String event = panel() == Panel.EVENT ? view.run().objective().title() : "";
        ui.header(event.isBlank() ? title.getString() : event);
        if (wardrobeHint()) {
            ui.label("Украшений пока нет", 10, 32, 234, ui.theme.key);
            ui.label("Выберите испытание на доске в цитадели.", 10, 44, 234, ui.theme.paper);
            ui.label("Выполните его, чтобы получить украшение.", 10, 56, 234, ui.theme.label);
            footer("Esc  ·  Вернуться в лобби");
            return;
        }
        if (wallet()) ui.wallet(view.run().wallet());
        if (panel() == Panel.EVENT) eventClock(ui, 10, 32);
        else if (!stock.isEmpty()) {
            String label = merchant() ? "Для класса  ·  " + Words.name(self().classId())
                    : readOnly() ? "Только просмотр" : "Варианты";
            ui.label(label, 10, 32, 222, ui.theme.key);
        }
        if (stock.isEmpty()) {
            String message = merchant() ? "Предложений больше нет" : "Нет доступных вариантов";
            ui.center(message, 175, 78, 325, ui.theme.paper);
        }
        for (int i = page * PAGE; i < Math.min(stock.size(), (page + 1) * PAGE); i++) {
            Option o = stock.get(i);
            ChoiceKey key = ChoiceKey.of(o);
            int y = row(i), cy = y + (stride() - 1) / 2;
            boolean selected = key.equals(preview);
            ui.row(8, y, 155, stride() - 1, selected, key.equals(pointedKey()));
            picture(ui, o, 22, cy, panel() == Panel.ARMORY ? 14 : 16, 0);
            String suffix = o.price() > 0 ? Integer.toString(o.price()) : applied(panel(), o) ? "✓" : "";
            int color = selected ? ui.theme.highlight : o.enabled() || readOnly() ? ui.theme.paper : ui.theme.label;
            ui.label(revive(o) ? recipient(o) : name(o), 36, cy, 120 - ui.measure(suffix), color);
            ui.right(suffix, 159, cy, 57, applied(panel(), o) ? UiTheme.SUCCESS : ui.theme.key);
        }
        if (pages > 1) ui.center((page + 1) + " / " + pages, 85, 144, 90, ui.theme.label);
        if (current() != null) details(ui, current());
        String hint = switch (panel()) {
            case SHOP -> leader() ? "Покупки оплачиваются из общего кошелька" : "Покупки завершает лидер     Esc  Закрыть";
            case ARMORY -> "↑ ↓  Оружие     Мышью  Поворот     Esc  Закрыть";
            case EVENT -> (leader() ? "Лидер группы" : "Участник группы") + "  ·  Этап " + view.run().stage();
            case CHALLENGES -> "Смена испытания сбросит вашу готовность";
            default -> "↑ ↓  Осмотр     Tab  Далее     Esc  Закрыть";
        };
        footer(hint);
        if (ticks < feedbackUntil) feedback(feedback, error ? UiTheme.DANGER : UiTheme.SUCCESS);
    }

    static String decisionTime(int ticksLeft) {
        return ticksLeft > 0 ? "На выбор  ·  " + clock(Math.ceilDiv(ticksLeft, 20)) : "";
    }

    private void eventClock(CitadelUi ui, int x, int y) {
        int ticksLeft = view.run().objective().ticksLeft();
        ui.label(decisionTime(ticksLeft), x, y, 145, ticksLeft <= 100 ? UiTheme.DANGER : ui.theme.key);
    }

    private void picture(CitadelUi ui, Option o, int x, int y, int size, float angle) {
        if (panel() == Panel.ARMORY) {
            WeaponPreview.equipment(ui, o.id(), x, y, size, angle);
            return;
        }
        var m = revive(o) ? target(o) : null;
        if (m == null) MenuArt.option(ui, o, x, y, size);
        else ui.art(crest(m.classId()), x, y, size);
    }

    private void details(CitadelUi ui, Option o) {
        final int cx = 256, w = 170;
        int size = panel() == Panel.ARMORY ? 55 : 37;
        picture(ui, o, cx, 63, size, previewAngle);
        String heading = revive(o) ? "Возродить · " + recipient(o) : name(o);
        String text = o.description();
        if (o.id().equals(EMPTY) && text.isBlank()) {
            if (panel() == Panel.CHALLENGES) text = "Забег без дополнительной цели и награды за испытание.";
            if (panel() == Panel.TAILOR) text = o.enabled() ? "Украшение останется в коллекции." : "Выберите украшение из коллекции.";
        }
        // Keep the full v1 name and server-computed stats readable even on narrow viewports.
        int y = panel() == Panel.ARMORY ? 98 : 90;
        boolean longName = ui.measure(heading) > w;
        if (!longName) {
            ui.center(heading, cx, y, w, ui.theme.key);
            y += 14;
        } else text = heading + "\n" + text;
        var lines = ui.wrap(text, w);
        // Keep the last line clear of the balance, the action button or the footer.
        int lastLine = wallet() ? 137 : readOnly() ? 164 : 148;
        int limit = (lastLine - y) / 11 + 1;
        detailPages = Math.max(1, Math.ceilDiv(lines.size(), limit));
        detailPage = Math.min(detailPage, detailPages - 1);
        int start = detailPage * limit;
        ui.lines(lines.subList(start, Math.min(start + limit, lines.size())), cx, y, true, ui.theme.label);
        if (detailPages > 1)
            ui.right("PgUp/PgDn " + (detailPage + 1) + "/" + detailPages, 265, 32, 94, ui.theme.key);
        if (wallet()) {
            int left = view.run().wallet() - o.price();
            String balance = left < 0 ? "Не хватает монет  ·  " + -left
                    : !o.enabled() ? "Недоступно" : o.price() == 0 ? "Без оплаты" : "Останется у группы  ·  " + left;
            ui.center(balance, cx, 148, w, left < 0 || !o.enabled() ? UiTheme.DANGER : ui.theme.paper);
        }
    }

    private void confirmation(CitadelUi ui) {
        var o = quote.offer();
        ui.header(revive(o) ? "Возрождение" : merchant() ? "Покупка" : "Общая трата");
        String title = revive(o) ? "Возродить " + recipient(o) + "?" : verbLabel(o) + " «" + o.name() + "»?";
        var question = ui.wrap(title, 244);
        ui.lines(question.subList(0, Math.min(3, question.size())), 131, 32, true, ui.theme.paper);
        ui.center("Общий кошелёк", 131, 69, 244, ui.theme.label);
        ui.center(quote.wallet() + "  −  " + o.price() + "  =  " + (quote.wallet() - o.price()),
                131, 84, 244, ui.theme.key);
        if (panel() == Panel.EVENT) {
            int left = view.run().objective().ticksLeft();
            footer(decisionTime(left) + "     Esc  ·  Отмена");
        }
        else footer("Enter  ·  Подтвердить     Esc  ·  Отмена");
    }
}
