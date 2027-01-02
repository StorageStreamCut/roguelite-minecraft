package dev.lastcitadel.client;

import dev.lastcitadel.StationFocus;
import dev.lastcitadel.client.classselect.WeaponPreview;
import java.util.List;
import net.minecraft.Util;
import org.joml.Quaternionf;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** The merchant interaction supplies the offers. Right-clicking an offer opens the only price card. */
final class MerchantScreen extends CitadelScreen {
    private static final int PAGE = 4;
    private static final int STEP = 123;
    private List<Option> stock = List.of();
    private Option finish;
    private ChoiceKey preview;
    private PurchaseQuote card;
    private String buying = "", message = "";
    private int until, page, detail, detailPages;
    private boolean error;
    private int firstX, top, count;

    MerchantScreen(View view) { super(view); }

    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }
    @Override protected MenuSurface.Style surface() { return MenuSurface.Style.CLEAR; }

    @Override protected void acknowledged(View reply) {
        if (!buying.isBlank() && reply.result() == Result.OK) notice(buying, false);
        buying = "";
    }

    private void notice(String text, boolean failure) {
        message = text;
        error = failure;
        until = ticks + 74;
    }

    @Override void update(View next) {
        // Unaffordable goods may be inspected. Invalidate only when the underlying quote changed.
        boolean changed = card != null && (!card.current(next) || next.result() != Result.OK);
        if (changed) {
            notice(card.wallet() != next.run().wallet()
                    ? "Баланс изменился  ·  " + card.wallet() + " → " + next.run().wallet()
                    : "Предложение изменилось. Проверьте выбор.", true);
            card = null;
        }
        super.update(next);
        if (changed) transition();
    }

    private boolean exit(Option o) {
        return o.target().equals(view.run().runId()) && o.id().equals(id("leave_market"));
    }

    private boolean revive(Option o) {
        return PurchaseQuote.verb(o, view.run().runId()) == Verb.REVIVE;
    }

    private boolean weapon(Option o) {
        return o.icon().getNamespace().equals(MOD_ID) && o.icon().getPath().startsWith("textures/item/");
    }

    private Option selected() {
        return stock.stream().filter(o -> ChoiceKey.of(o).equals(preview)).findFirst().orElse(null);
    }

    /** Project the actual interaction's head into the same GUI grid as the native hit targets.
     * Hold the anchor while the cursor is free, even if the standing player bobs. */
    private void locate() {
        int cx = 320;
        top = 46;
        var hit = PortalGuide.nearest(minecraft, StationFocus.MERCHANT, 5);
        if (hit != null) {
            var camera = minecraft.gameRenderer.getMainCamera();
            // The decorative merchant extends above the Interaction's 1.65-block body.
            var point = hit.position().add(0, 2.12, 0).subtract(camera.getPosition())
                    .toVector3f().rotate(camera.rotation().conjugate(new Quaternionf()));
            if (point.z < -.1f) {
                var clip = minecraft.gameRenderer.getProjectionMatrix(minecraft.options.fov().get()).transformProject(point);
                cx = Math.round(((1 + clip.x) * width * .5f - area.left()) / area.scale());
                int head = Math.round(((1 - clip.y) * height * .5f - area.top()) / area.scale());
                top = Math.clamp(head - (stock.size() > PAGE ? 111 : 85), 34, 114);
            }
        }
        int span = STEP * count;
        firstX = Math.clamp(cx - span / 2, 22, 618 - span);
    }

    @Override protected void build() {
        if (card != null) {
            var item = card.offer();
            if (weapon(item) && WeaponPreview.available(item.id())) rotateModel(145, 106, 140, 147);
            button(302, 232, 95, 23, "Купить", card.matches(view), true,
                    revive(item) ? "Оплатить возрождение союзника" : "Оплатить из общего кошелька",
                    this::buy).caption(revive(item) ? "Возродить" : "Купить");
            button(403, 232, 84, 23, "Отмена", true, false, "Вернуться к предложениям", this::cancel);
            return;
        }
        finish = view.options().stream().filter(this::exit).findFirst().orElse(null);
        stock = view.options().stream().filter(o -> !exit(o)).toList();
        page = Math.clamp(page, 0, Math.max(0, (stock.size() - 1) / PAGE));
        if (selected() == null)
            preview = stock.isEmpty() ? null : ChoiceKey.of(stock.get(page * PAGE));
        if (preview != null) page = stock.indexOf(selected()) / PAGE;
        count = Math.min(PAGE, stock.size() - page * PAGE);
        locate();
        for (int i = 0; i < count; i++) {
            var o = stock.get(page * PAGE + i);
            var key = ChoiceKey.of(o);
            control(firstX + i * STEP + 1, top, STEP - 2, 72, key, o.name(), true,
                    "ПКМ   Подробнее   ·   " + o.name(), () -> show(o)).custom().rightClick();
        }
        if (stock.size() > PAGE) {
            int mid = firstX + count * STEP / 2;
            button(mid - 60, top + 81, 24, 18, "<", page > 0, false, "Назад", () -> turn(-1));
            button(mid + 36, top + 81, 24, 18, ">", (page + 1) * PAGE < stock.size(),
                    false, "Далее", () -> turn(1));
        }
        if (finish != null)
            button(240, 296, 160, 23, finish.name(), leader() && finish.enabled(), false,
                    leader() ? finish.description() : "Покупки завершает лидер",
                    () -> send(Verb.EVENT, finish.target(), finish.id(), 0));
        else button(250, 296, 140, 23, "Закрыть", true, false, "", this::onClose);
    }

    private void show(Option item) {
        if (pending() || !view.options().contains(item)) return;
        preview = ChoiceKey.of(item);
        card = PurchaseQuote.of(view, item);
        previewAngle = 0;
        detail = 0;
        until = 0;
        transition();
    }

    private void cancel() {
        card = null;
        transition();
        if (preview != null) focus(preview);
    }

    private void buy() {
        if (card == null || pending() || !card.matches(view)) return;
        var item = card.offer();
        buying = (revive(item) ? "Возрождение оплачено  ·  " : "Куплено  ·  ") + item.name();
        card = null;
        send(PurchaseQuote.verb(item, view.run().runId()), item.target(), item.id(), 0);
        transition();
    }

    @Override public void onClose() {
        if (card == null) super.onClose();
        else cancel();
    }

    @Override protected void inspect(Object key) {
        if (card == null && key instanceof ChoiceKey k) preview = k;
    }

    @Override protected void hover(Object key) { inspect(key); }

    @Override protected boolean acceptPreview() {
        if (card != null) buy();
        else if (selected() != null) show(selected());
        return true;
    }

    private void turn(int by) {
        page = Math.clamp(page + by, 0, Math.max(0, (stock.size() - 1) / PAGE));
        preview = null;
        transition();
        if (preview != null) focus(preview);
    }

    @Override protected boolean navigate(int key) {
        if (card != null) {
            if (key != GLFW.GLFW_KEY_PAGE_UP && key != GLFW.GLFW_KEY_PAGE_DOWN) return false;
            detail = Math.clamp(detail + (key == GLFW.GLFW_KEY_PAGE_UP ? -1 : 1), 0, Math.max(0, detailPages - 1));
            return true;
        }
        if (stock.isEmpty()) return false;
        int offset = switch (key) {
            case GLFW.GLFW_KEY_UP, GLFW.GLFW_KEY_LEFT -> -1;
            case GLFW.GLFW_KEY_DOWN, GLFW.GLFW_KEY_RIGHT -> 1;
            case GLFW.GLFW_KEY_PAGE_UP -> -PAGE;
            case GLFW.GLFW_KEY_PAGE_DOWN -> PAGE;
            default -> 0;
        };
        if (offset == 0) return false;
        int index = Math.floorMod(stock.indexOf(selected()) + offset, stock.size());
        preview = ChoiceKey.of(stock.get(index));
        if (index / PAGE != page) transition();
        focus(preview);
        return true;
    }

    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) {
        if (dy == 0) return false;
        if (card != null) return navigate(dy > 0 ? GLFW.GLFW_KEY_PAGE_UP : GLFW.GLFW_KEY_PAGE_DOWN);
        return navigate(dy > 0 ? GLFW.GLFW_KEY_LEFT : GLFW.GLFW_KEY_RIGHT);
    }

    @Override protected void content(CitadelUi ui) {
        MenuSurface.veil(ui, 498, 12, 125, 22);
        if (card == null) shelf(ui);
        else priceCard(ui);
        MenuSurface.veil(ui, 112, 332, 416, 25);
        if (ticks < until) feedback(message, error ? UiTheme.DANGER : UiTheme.SUCCESS);
    }

    private void shelf(CitadelUi ui) {
        int cx = firstX + STEP * count / 2;
        int half = Math.max(135, STEP * count / 2 + 6);
        MenuSurface.veil(ui, cx - half, top - 26, half * 2, stock.size() > PAGE ? 134 : 106);
        ui.center("Торговец   /   Общие монеты  " + view.run().wallet(), cx, top - 12, half * 2 - 18, ui.theme.key);
        if (count == 0) ui.center("Предложений больше нет", cx, top + 29, 240, ui.theme.paper);
        for (int i = 0; i < count; i++) {
            var o = stock.get(page * PAGE + i);
            boolean selected = ChoiceKey.of(o).equals(preview);
            int x = firstX + i * STEP + STEP / 2;
            MenuSurface.disc(ui, x, top + 22, 17, ui.theme.base, selected ? ui.theme.key : ui.theme.steel, selected);
            picture(ui, o, x, top + 22, 25);
            ui.center(o.name(), x, top + 50, STEP - 6, selected ? ui.theme.highlight : ui.theme.label);
            ui.art(Art.COIN, x - 13, top + 64, 12);
            ui.label(Integer.toString(o.price()), x - 2, top + 64, 42,
                    !o.enabled() ? UiTheme.DANGER : ui.theme.key);
        }
        if (stock.size() > PAGE) ui.center((page + 1) + " / " + Math.ceilDiv(stock.size(), PAGE),
                cx, top + 90, 65, ui.theme.key);
        MenuSurface.veil(ui, 227, 292, 186, 31);
        footer("ПКМ   Открыть предложение     ← →   Выбор     Esc   Закрыть");
    }

    private void priceCard(CitadelUi ui) {
        var o = card.offer();
        MenuSurface.veil(ui, 132, 83, 376, 193);
        boolean item = weapon(o), model = item && WeaponPreview.available(o.id());
        if (model) {
            MenuSurface.dais(ui, 216, 236, 62, ui.theme.key);
            WeaponPreview.equipment(ui, o.id(), 216, 167, 126, previewAngle);
            if (EquipmentStudies.contains(o.id())) ui.center("3D-эскиз", 216, 260, 108, ui.theme.subtle);
        } else {
            int y = 172 + (int)(2 * Math.sin((Util.getMillis() % 4000) * Math.PI / 2000));
            MenuSurface.disc(ui, 216, y, 44, ui.theme.base, ui.theme.key, true);
            picture(ui, o, 216, y, 56);
            if (item) ui.center("Значок  ·  Нет модели", 216, 238, 140, ui.theme.subtle);
        }
        ui.subheading(revive(o) ? "Возрождение" : item ? "Оружие" : "Предложение", 302, 103, 191);
        String title = o.name();
        ui.scaled(title, 302, 124, 188, ui.theme.paper, Math.clamp(187f / Math.max(1, ui.measure(title)), 1f, 1.5f));
        String text = (ui.measure(title) > 187 ? title + "\n" : "") + o.description();
        var lines = ui.wrap(text, 187);
        detailPages = Math.max(1, Math.ceilDiv(lines.size(), 5));
        detail = Math.min(detail, detailPages - 1);
        int start = detail * 5;
        ui.lines(lines.subList(start, Math.min(start + 5, lines.size())), 302, 145, false, ui.theme.label);
        if (detailPages > 1) ui.right((detail + 1) + " / " + detailPages, 486, 103, 46, ui.theme.key);
        ui.label("Цена  " + o.price(), 302, 205, 85, ui.theme.key);
        ui.right("Общие  " + card.wallet(), 487, 205, 98, ui.theme.paper);
        int left = card.wallet() - o.price();
        ui.label(left < 0 ? "Не хватает монет  ·  " + -left : !o.enabled() ? "Недоступно"
                : "Останется у группы  ·  " + left, 302, 219, 189, card.matches(view) ? ui.theme.subtle : UiTheme.DANGER);
        footer((detailPages > 1 ? "PgUp/Dn   Описание     " : "") + "Enter   Оплатить     Esc   Отмена");
    }

    private void picture(CitadelUi ui, Option o, int x, int y, int size) {
        var target = revive(o) ? view.party().players().stream().filter(m -> m.id().equals(o.target()))
                .findFirst().orElse(null) : null;
        if (target == null) MenuArt.option(ui, o, x, y, size);
        else ui.art(crest(target.classId()), x, y, size);
    }
}
