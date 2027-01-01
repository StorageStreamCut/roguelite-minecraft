package dev.lastcitadel.client;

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
    @Override protected Scene background() {
        if (panel() == Panel.TAILOR && stock.isEmpty()) return Scene.KEEP;
        return merchant() ? Scene.SHOP : Scene.SKY;
    }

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

    @Override protected void build() {
        if (quote != null) {
            button(458, 565, 326, 69, "Отмена", true, false, "", this::cancel).keycap("Esc");
            button(817, 565, 326, 69, "Подтвердить", true, true, "", this::confirm)
                    .caption(verbLabel(quote.offer())).keycap("Enter");
            return;
        }
        boolean opening = stock.isEmpty();
        finish = view.options().stream().filter(this::isFinish).findFirst().orElse(null);
        stock = view.options().stream().filter(o -> !isFinish(o)).toList();
        if (emptyWardrobe(panel(), stock)) stock = List.of();
        pages = Math.max(1, Math.ceilDiv(stock.size(), PAGE));
        page = Math.min(page, pages - 1);
        var selected = current();
        if (opening) selected = stock.stream().filter(o -> applied(panel(), o)).findFirst().orElse(null);
        if (selected == null && !stock.isEmpty()) selected = stock.get(page * PAGE);
        preview = selected == null ? null : ChoiceKey.of(selected);
        if (selected != null) page = stock.indexOf(selected) / PAGE;
        int x = merchant() ? 77 : 110, w = merchant() ? 450 : 612;
        for (int i = page * PAGE; i < Math.min(stock.size(), (page + 1) * PAGE); i++) {
            var o = stock.get(i);
            ChoiceKey key = ChoiceKey.of(o);
            control(x, row(i), w, rowHeight(), key, name(o), true, "",
                    () -> {
                        select(key);
                        if (!merchant() && !readOnly()) acceptPreview();
                    }).custom();
        }
        if (pages > 1) {
            button(x, 630, 67, 45, "<", page > 0, false, "Назад", () -> turn(-1));
            button(x + w - 67, 630, 67, 45, ">", page + 1 < pages, false, "Далее", () -> turn(1));
        }
        if (finish != null && leader())
            button(76, 681, 449, 60, finish.name(), finish.enabled(), false,
                    "Порталы откроются для всей группы.", () -> perform(finish)).badge(Art.CROWN);
        if (!merchant()) button(110, 726, 296, 64, "Закрыть", true, false, "", this::onClose);
        if (!readOnly() && !stock.isEmpty()) {
            accept = button(1084, 727, 429, 65, merchant() ? "Купить" : "Выбрать", false, true,
                    "", this::acceptPreview);
        } else accept = null;
        updateAction();
    }

    private void updateAction() {
        var item = current();
        if (accept == null || item == null) return;
        accept.active = item.enabled() && (!wallet() || view.run().wallet() >= item.price());
        if (applied(panel(), item)) {
            String state = panel() == Panel.CHALLENGES ? "Выбрано" : item.id().equals(EMPTY) ? "Снято" : "Надето";
            accept.keycap(null).badge(Art.TICK).caption(state);
            return;
        }
        String label = verbLabel(item) + (revive(item) ? " " + recipient(item) : "");
        accept.keycap(accept.active ? "Enter" : null).badge(accept.active ? null : Art.LOCK);
        accept.caption(accept.active ? label + (item.price() > 0 ? "   ·   " + item.price() : "")
                : wallet() && view.run().wallet() < item.price() ? "Недостаточно монет" : "Недоступно");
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

    private int rowHeight() { return merchant() && pages > 1 ? 66 : 75; }

    private int row(int index) {
        int base = 214 + index % PAGE * (rowHeight() + 4);
        if (!merchant()) return base;
        int first = page * PAGE;
        return revive(stock.get(index)) && !revive(stock.get(first)) ? base + 48 : base;
    }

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
        if (!key.equals(preview)) detailPage = 0;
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
        Art mark = switch (panel()) {
            case SHOP -> Art.COIN;
            case EVENT -> Art.EVENT;
            case CHALLENGES -> Art.BANNER;
            case TAILOR -> Art.CROWN;
            case ARMORY -> Art.BATTLE;
            case RELICS -> Art.GOLDEN;
            default -> Art.ROSE;
        };
        String event = panel() == Panel.EVENT ? view.run().objective().title() : "";
        ui.header(mark, wallet() ? Words.name(view.party().worldId()) : "Последняя цитадель",
                event.isBlank() ? title.getString() : event);
        if (wallet()) ui.wallet(view.run().wallet());
        if (panel() == Panel.TAILOR && stock.isEmpty()) {
            ui.title("Украшений пока нет", 104, 314, 54, 680, ui.theme.paper);
            ui.label("Выберите испытание на доске в цитадели.", 104, 406, 23, 680, ui.theme.label);
            ui.label("Выполните его в забеге, чтобы получить украшение.", 104, 450, 23, 680, ui.theme.label);
            footer(ui, "Перейти", "Закрыть", "");
            return;
        }
        if (panel() == Panel.EVENT) eventClock(ui, 716, 189);
        int x = merchant() ? 77 : 110, w = merchant() ? 450 : 612;
        if (stock.isEmpty()) ui.title(merchant() ? "Предложений больше нет" : "Нет доступных вариантов",
                x, 322, 30, w, ui.theme.label);
        for (int i = page * PAGE; i < Math.min(stock.size(), (page + 1) * PAGE); i++) {
            Option o = stock.get(i);
            boolean selected = ChoiceKey.of(o).equals(preview);
            int y = row(i), cy = y + rowHeight() / 2;
            if (i % PAGE == 0 || merchant() && revive(o) && !revive(stock.get(i - 1))) {
                String group = merchant() ? revive(o) ? "Возродить союзника" : "Оружие  ·  " + Words.name(self().classId())
                        : readOnly() ? "Только просмотр" : "Варианты";
                ui.eyebrow(group, x + 5, y - 25, w - 10);
            }
            boolean hover = ChoiceKey.of(o).equals(pointedKey());
            if (selected) ui.focus(x - 5, cy);
            picture(ui, o, x + 45, cy, selected || hover ? 62 : 54);
            Member member = revive(o) ? target(o) : null;
            if (member != null) ui.label(Words.name(member.classId()), x + 91, cy + 14, 17, w - 208, ui.theme.label);
            boolean inUse = applied(panel(), o);
            if (inUse) ui.art(Art.TICK, x + w - 24, cy, 27);
            ui.label(revive(o) ? recipient(o) : name(o), x + 91, cy - (member == null ? 0 : 11), 21,
                    w - (o.price() > 0 ? 208 : inUse ? 143 : 108),
                    selected || hover ? ui.theme.highlight : o.enabled() || readOnly() ? ui.theme.label : ui.theme.subtle);
            if (o.price() > 0) {
                ui.art(Art.COIN, x + w - 79, cy, 33);
                ui.title("" + o.price(), x + w - 55, cy, 30, 55, o.enabled() ? ui.theme.key : ui.theme.label);
            }
        }
        if (pages > 1) ui.center((page + 1) + " / " + pages, x + w / 2, 652, 18, 220, ui.theme.highlight);
        if (merchant()) {
            ui.center(leader() ? "Порталы откроются для всей группы." : "Покупки завершает лидер.",
                    300, 766, 18, 472, ui.theme.label);
        }
        if (current() != null) details(ui, current());
        if (ticks < feedbackUntil) ui.center(feedback, 1305, 638, 19, 425, error ? UiTheme.DANGER : UiTheme.SUCCESS);
        if (wallet()) stageHint(ui, "Осмотреть");
        else footer(ui, "Осмотреть", "Закрыть", readOnly() ? "Только просмотр"
                : panel() == Panel.CHALLENGES ? "Смена испытания сбросит вашу готовность" : "");
    }

    static String decisionTime(int ticksLeft) {
        return ticksLeft > 0 ? "На выбор  ·  " + clock(Math.ceilDiv(ticksLeft, 20)) : "";
    }

    private void eventClock(CitadelUi ui, int right, int y) {
        int ticksLeft = view.run().objective().ticksLeft();
        ui.right(decisionTime(ticksLeft), right, y, 19, 300, ticksLeft <= 100 ? UiTheme.DANGER : ui.theme.key);
    }

    private void picture(CitadelUi ui, Option o, int x, int y, int size) {
        var m = revive(o) ? target(o) : null;
        if (m == null) MenuArt.option(ui, o, x, y, size);
        else ui.art(crest(m.classId()), x, y, size);
    }

    // The v1 display field already contains server-calculated ranged stats. Keep other formats verbatim.
    private static final java.util.regex.Pattern RANGED = java.util.regex.Pattern.compile(
            "Урон ([0-9.,]+), дальность ([0-9.,]+ бл\\.), интервал ([0-9.,]+ с)\\. (.+)");

    private void attribute(CitadelUi ui, int y, String name, String value) {
        ui.label(name, 1103, y, 18, 245, ui.theme.label);
        ui.right(value, 1508, y, 19, 152, ui.theme.paper);
    }

    private void details(CitadelUi ui, Option o) {
        int cx = merchant() ? 1306 : 1165, w = merchant() ? 411 : 635;
        picture(ui, o, cx, 246, 187);
        String kind = merchant() ? revive(o) ? "Возрождение" : "Оружие" : title.getString();
        ui.center(kind.toUpperCase(java.util.Locale.ROOT), cx, 369, 17, w, ui.theme.key);
        ui.heading(revive(o) ? recipient(o) : name(o), cx, 411, 41, w, ui.theme.paper);
        var stats = RANGED.matcher(o.description());
        String text = o.description();
        if (o.id().equals(EMPTY) && text.isBlank()) {
            if (panel() == Panel.CHALLENGES) text = "Забег без дополнительной цели и награды за испытание.";
            if (panel() == Panel.TAILOR) text = o.enabled() ? "Украшение останется в коллекции." : "Выберите украшение из коллекции.";
        }
        var lines = ui.wrap(text, 20, w);
        if (merchant() && !revive(o) && stats.matches()) {
            var effect = ui.wrap(stats.group(4), 20, w);
            if (effect.size() <= 3) {
                lines = effect;
                attribute(ui, 545, "Урон", stats.group(1));
                attribute(ui, 576, "Дальность", stats.group(2));
                attribute(ui, 607, "Между выстрелами", stats.group(3));
            }
        }
        int limit = 5;
        detailPages = Math.max(1, Math.ceilDiv(lines.size(), limit));
        detailPage = Math.min(detailPage, detailPages - 1);
        int start = detailPage * limit;
        ui.lines(lines.subList(start, Math.min(start + limit, lines.size())), cx, 459, 20, 26, true, ui.theme.label);
        if (detailPages > 1)
            ui.center("PgUp / PgDn   ·   " + (detailPage + 1) + " / " + detailPages, cx, 589, 17, w, ui.theme.key);
        if (wallet()) {
            int left = view.run().wallet() - o.price();

            String balance = left < 0 ? "Не хватает монет  ·  " + -left
                    : !o.enabled() ? "Действие сейчас недоступно" : o.price() == 0 ? "Монеты не списываются" : "Останется у группы  ·  " + left;
            ui.center(balance, 1302, 693, 21, 414, left < 0 || !o.enabled() ? UiTheme.DANGER : ui.theme.paper);
        }
    }

    private void confirmation(CitadelUi ui) {
        var o = quote.offer();
        ui.g.fill(0, 0, 1600, 900, ui.theme.base & 0x9fffffff);
        ui.shade(800, 446, 746, 488, .92f);


        picture(ui, o, 800, 237, 140);
        String title = revive(o) ? "Возродить " + recipient(o) + "?" : verbLabel(o) + " «" + o.name() + "»?";
        ui.heading(title, 800, 357, 49, 812, ui.theme.paper);
        ui.center("Общий кошелёк", 800, 417, 21, 744, ui.theme.key);
        ui.art(Art.COIN, 593, 465, 45);
        ui.heading(quote.wallet() + "   −   " + o.price() + "   =   " + (quote.wallet() - o.price()),
                822, 466, 44, 384, ui.theme.highlight);
        ui.center(revive(o) ? o.description() : merchant() ? "Оружие получит ваш персонаж." : "Общая трата отряда",
                800, 519, 21, 740, ui.theme.label);
        if (panel() == Panel.EVENT) eventClock(ui, 950, 690);
        footer(ui, "Перейти", "Отмена", "Подтверждает покупатель");
    }
}
