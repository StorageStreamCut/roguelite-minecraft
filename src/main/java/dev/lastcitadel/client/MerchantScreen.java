package dev.lastcitadel.client;

import dev.lastcitadel.client.classselect.WeaponPreview;
import java.util.UUID;
import net.minecraft.network.chat.Component;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** The only modal part of a trade. Cancelling leaves the player looking at the same slot. */
final class MerchantScreen extends CitadelScreen {
    private final PurchaseQuote card;
    private final UUID merchant;
    private int detail, pages = 1;

    MerchantScreen(View view, PurchaseQuote card, UUID merchant) {
        super(view);
        this.card = card;
        this.merchant = merchant;
    }

    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }
    @Override protected MenuSurface.Style surface() { return MenuSurface.Style.CLEAR; }

    private boolean revive() { return card.offer().id().equals(id("revive")); }
    private boolean model() { return WeaponPreview.available(card.offer().id()); }

    private boolean nearby() {
        var hit = MerchantShelf.merchant(minecraft, view);
        return hit != null && merchant.equals(hit.getUUID());
    }

    @Override public Component getNarrationMessage() {
        var o = card.offer();
        return Component.literal(o.name() + ". " + o.description() + " Цена " + o.price()
                + ". Общий баланс " + card.wallet() + (card.matches(view) ? "" : ". Недоступно"));
    }

    @Override protected void build() {
        if (model()) rotateModel(143, 111, 144, 143);
        button(304, 232, 95, 23, "Купить", card.matches(view), true,
                revive() ? "Оплатить возрождение союзника" : "Оплатить из общего кошелька", this::buy);
        button(406, 232, 88, 23, "Отмена", true, false, "Вернуться к торговцу", this::onClose);
    }

    @Override public void tick() {
        super.tick();
        if (!pending() && !nearby()) onClose();
    }

    @Override public void onClose() {
        if (!pending()) minecraft.setScreen(null);
    }

    @Override protected void acknowledged(View reply) {
        if (reply.result() == Result.OK) {
            ClientNetwork.tradeNotice((revive() ? "Союзник вернулся" : "Куплено · " + card.offer().name())
                    + "   −" + card.offer().price(), true);
            minecraft.setScreen(null);
        }
    }

    @Override void update(View next) {
        super.update(next);
        if (minecraft.screen != this || pending()) return;
        if (next.result() != Result.OK || !card.current(next)) {
            String reason = next.result() != Result.OK ? Words.result(next.result())
                    : card.wallet() != next.run().wallet() ? "Баланс изменился · " + next.run().wallet()
                    : "Предложение изменилось";
            ClientNetwork.tradeNotice(reason, false);
            onClose();
        }
    }

    private void buy() {
        if (pending() || !card.matches(view) || !nearby()) return;
        var item = card.offer();
        send(PurchaseQuote.verb(item, view.run().runId()), item.target(), item.id(), 0);
    }

    @Override protected boolean acceptPreview() {
        buy();
        return true;
    }

    @Override protected boolean navigate(int key) {
        if (key != GLFW.GLFW_KEY_PAGE_UP && key != GLFW.GLFW_KEY_PAGE_DOWN) return false;
        detail = Math.clamp(detail + (key == GLFW.GLFW_KEY_PAGE_UP ? -1 : 1), 0, pages - 1);
        return true;
    }

    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) {
        return dy != 0 && navigate(dy > 0 ? GLFW.GLFW_KEY_PAGE_UP : GLFW.GLFW_KEY_PAGE_DOWN);
    }

    @Override protected void content(CitadelUi ui) {
        var o = card.offer();
        if (model()) {
            WeaponPreview.equipment(ui, o.id(), 215, 180, 122, previewAngle);
        } else if (revive()) {
            ui.art(MerchantShelf.revivalIcon(view, o), 215, 180, 80);
        } else MenuArt.option(ui, o, 215, 180, 76);
        // Only the text needs local contrast. The model sits directly in the scene.
        ui.g.fill(293, 94, 505, 265, MenuSurface.alpha(ui.theme.base, 171));
        ui.subheading(revive() ? "Возрождение" : model() ? "Оружие" : "Предложение", 304, 108, 188);
        String title = o.name();
        ui.scaled(title, 304, 127, 190, ui.theme.paper, Math.clamp(189f / Math.max(1, ui.measure(title)), 1f, 1.5f));
        var lines = ui.wrap((ui.measure(title) > 189 ? title + "\n" : "") + o.description(), 190);
        pages = Math.max(1, Math.ceilDiv(lines.size(), 5));
        detail = Math.min(detail, pages - 1);
        int start = detail * 5;
        ui.lines(lines.subList(start, Math.min(start + 5, lines.size())), 304, 146, false, ui.theme.paper);
        if (pages > 1) ui.right((detail + 1) + " / " + pages, 493, 108, 46, ui.theme.key);
        // Preserve the last digit even for custom rules with a seven-figure party wallet.
        String price = "Цена  " + o.price(), balance = "Общий баланс  " + card.wallet();
        int a = ui.measure(price), b = ui.measure(balance);
        float scale = Math.min(1f, 182f / (a + b));
        ui.scaled(price, 304, 204, a, ui.theme.key, scale);
        ui.scaled(balance, 494 - Math.round(b * scale), 204, b, ui.theme.paper, scale);
        int left = card.wallet() - o.price();
        ui.label(left < 0 ? "Не хватает монет  ·  " + -left : !o.enabled() ? "Недоступно"
                : "Останется у группы  ·  " + left, 304, 218, 190, card.matches(view) ? ui.theme.label : UiTheme.DANGER);
    }
}
