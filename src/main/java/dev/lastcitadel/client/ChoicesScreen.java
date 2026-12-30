package dev.lastcitadel.client;

import java.util.List;
import net.minecraft.client.gui.ComponentPath;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.narration.NarratedElementType;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.gui.navigation.FocusNavigationEvent;
import net.minecraft.client.gui.screens.inventory.tooltip.ClientTooltipPositioner;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelStyle.*;

/** The server is the sole source of prices, eligibility, effects and recipient IDs. */
final class ChoicesScreen extends CitadelScreen {
    private static final int PAGE = 5;
    private static final int OPTIONS_TOP = 53;
    private static final int CARD_GAP = 5;
    private static final int CARD_INSET = 6;
    private static final int SHORT_CARD = 50;
    private static final int LINE_HEIGHT = 10;
    private int page, pages;
    private AbstractButton previous, nextPage, close;
    private CardLayout layout;
    private boolean sharedDetails;
    private int detailPage;
    private ChoiceKey preview;
    private int walletBefore, balanceUntil;
    ChoicesScreen(View view) { super(view); }

    private boolean readOnly() { return panel() == Panel.RELICS || panel() == Panel.ARMORY; }
    private boolean wallet() { return panel() == Panel.SHOP || panel() == Panel.EVENT; }

    @Override void update(View next) {
        if (wallet() && next.run().wallet() != view.run().wallet()) {
            walletBefore = view.run().wallet();
            balanceUntil = ticks + 50;
        }
        super.update(next);
    }

    @Override protected ClientTooltipPositioner tooltipPositioner(ClientTooltipPositioner anchor) {
        if (close != null)
            return TooltipBounds.wrap(anchor, top + OPTIONS_TOP, close.getRectangle());
        return super.tooltipPositioner(anchor);
    }

    @Override protected void build() {
        var items = view.options();
        pages = Math.max(1, (items.size() + PAGE - 1) / PAGE);
        page = Math.min(page, pages - 1);
        boolean cards = panel() == Panel.REWARD && !items.isEmpty() && items.size() <= 3;
        int area = tall - 112;
        int x = left + 16, y = top + OPTIONS_TOP;
        int w = cards ? (span - 27) / items.size() : span - 32;
        sharedDetails = false;
        if (cards) {
            // Choose one baseline for the entire hand. Never move a hit area on hover.
            int lines = 0;
            for (var item : items) {
                lines = Math.max(lines, font.split(Component.literal(item.description()), w - CARD_GAP - 2 * CARD_INSET).size());
                if (font.width(item.name()) > w - CARD_GAP - 10) sharedDetails = true;
            }
            layout = CardLayout.choose(area - 3, lines);
            if (lines > layout.capacity(area - 3)) sharedDetails = true;
            if (sharedDetails) layout = CardLayout.COMPACT;
        }
        for (int i = page * PAGE; i < Math.min(items.size(), (page + 1) * PAGE); i++) {
            int h = cards ? area : area / PAGE;
            addRenderableWidget(new Item(x + (cards ? i * w : 0), y + (cards ? 0 : (i % PAGE) * h),
                    cards ? w - CARD_GAP : w, sharedDetails ? SHORT_CARD : h - 3, items.get(i), cards));
        }
        previous = nextPage = null;
        if (pages > 1) {
            previous = button(x, bottom - 50, 42, 19, "<", page > 0, false, "",
                    () -> { page--; refreshControls(); });
            nextPage = button(left + span - 58, bottom - 50, 42, 19, ">", page + 1 < pages, false, "",
                    () -> { page++; refreshControls(); });
        }
        close = button(width / 2 - 60, bottom - 50, 120, 19, "Закрыть", true, false, "", this::onClose);
    }

    private void choose(Option option) {
        Verb verb = switch (panel()) {
            case REWARD -> Verb.REWARD;
            case CLASS -> Verb.SELECT_CLASS;
            case TAILOR -> Verb.COSMETIC;
            case CHALLENGES -> Verb.CHALLENGE;
            case EVENT -> Verb.EVENT;
            case SHOP -> option.target().equals(NONE) ? Verb.BUY
                    : option.target().equals(view.run().runId()) ? Verb.EVENT : Verb.REVIVE;
            default -> throw new IllegalStateException("Read-only panel");
        };
        send(verb, option.target(), option.id(), 0);
    }

    @Override protected void content(GuiGraphics g, int mx, int my, float delta) {
        String subtitle = switch (panel()) {
            case SHOP, EVENT -> "Общий кошелёк  ·  " + (ticks < balanceUntil ? walletBefore + " → " : "")
                    + view.run().wallet();
            case REWARD -> view.message().isBlank() ? "Личная награда" : view.message();
            case RELICS -> "Реликвии и оружие  ·  только просмотр";
            case ARMORY -> "Стартовое оружие классов";
            case TAILOR -> "Открытые украшения";
            case CHALLENGES -> "Выберите цель для следующего забега";
            default -> Words.name(view.party().worldId());
        };
        center(g, subtitle + (pages > 1 ? "     " + (page + 1) + " / " + pages : ""), top + 39, MINT);
        if (view.options().isEmpty()) {
            String message = switch (panel()) {
                case RELICS -> "Список реликвий пока пуст";
                default -> "Нет доступных вариантов";
            };
            diamond(g, width / 2, top + tall / 2 - 23, 5, GOLD);
            center(g, message, top + tall / 2, TEXT);
        }
    }

    private int detailTop() { return top + OPTIONS_TOP + SHORT_CARD + 7; }
    private int detailRows() {
        return sharedDetails ? Math.max(1, (close.getY() - 5 - detailTop()) / LINE_HEIGHT) : 2;
    }

    private String footerHint() {
        if (close.isHoveredOrFocused() || view.options().isEmpty()) return "Esc  ·  Назад";
        if (previous != null && previous.isHoveredOrFocused()) return "Предыдущая страница";
        if (nextPage != null && nextPage.isHoveredOrFocused()) return "Следующая страница";
        return panel() == Panel.REWARD ? "Выберите карточку  ·  Esc — назад" : "Подробности  ·  курсор или Tab";
    }

    private Item highlighted(double x, double y) {
        if (getFocused() != null) return getFocused() instanceof Item item ? item : null;
        // Moving down to read or scroll the description must not dismiss it or arm a button.
        boolean reading = sharedDetails && preview != null && x >= left + 16 && x < left + span - 16
                && y >= detailTop() - 7 && y < close.getY();
        for (var widget : children())
            if (widget instanceof Item item && (reading ? item.key.equals(preview) : item.isHovered())) return item;
        return null;
    }

    private boolean turnDetails(int direction) {
        if (preview == null) return false;
        int rows = detailRows();
        for (var widget : children()) {
            if (widget instanceof Item item && item.key.equals(preview) && item.details.size() > rows) {
                detailPage = Math.clamp(detailPage + direction, 0, (item.details.size() - 1) / rows);
                return true;
            }
        }
        return false;
    }

    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) {
        if (dy != 0 && turnDetails(dy > 0 ? -1 : 1)) return true;
        return super.mouseScrolled(x, y, dx, dy);
    }

    @Override public boolean keyPressed(int key, int scan, int mods) {
        if (key == GLFW.GLFW_KEY_PAGE_UP && turnDetails(-1)) return true;
        if (key == GLFW.GLFW_KEY_PAGE_DOWN && turnDetails(1)) return true;
        return super.keyPressed(key, scan, mods);
    }

    @Override public void render(GuiGraphics g, int mx, int my, float delta) {
        super.render(g, mx, my, delta);
        Item item = highlighted(mx, my);
        if (item == null || !item.focusKey().equals(preview)) {
            preview = item == null ? null : item.focusKey();
            detailPage = 0;
        }
        String hint = footerHint();
        if (item != null && !item.details.isEmpty()) {
            if (sharedDetails && !item.isHoveredOrFocused())
                g.renderOutline(item.getX(), item.getY(), item.getWidth(), item.getHeight(), GOLD);
            int rows = detailRows(), total = Math.ceilDiv(item.details.size(), rows);
            detailPage = Math.min(detailPage, total - 1);
            int from = detailPage * rows;
            int count = Math.min(rows, item.details.size() - from);
            if (!sharedDetails && status(g, bottom - 21, "")) return;
            int y = sharedDetails ? detailTop() : bottom - (count == 1 ? 21 : 26);
            int cx = width / 2;
            if (total > 1) {
                String index = (detailPage + 1) + "/" + total;
                if (sharedDetails) hint = "Описание  " + index + "  ·  колёсико или PgUp/PgDn";
                else {
                    cx -= 36;
                    g.drawCenteredString(font, index, left + span - 49, bottom - 26, GOLD);
                    g.drawCenteredString(font, "PgUp/PgDn", left + span - 49, bottom - 16, MUTED);
                }
            }
            for (int i = 0; i < count; i++)
                g.drawCenteredString(font, item.details.get(from + i), cx, y + i * LINE_HEIGHT, TEXT);
            if (!sharedDetails) return;
        } else if (sharedDetails) {
            center(g, "Подробности  ·  курсор или Tab", detailTop() + 14, MUTED);
        }
        status(g, bottom - 21, hint);
    }

    private final class Item extends AbstractButton implements KeyedControl {
        @Override public ChoiceKey focusKey() { return key; }

        final Option option;
        final ChoiceKey key;
        final boolean card, textured, revive;
        final String price;
        final List<FormattedCharSequence> cardLines, details;
        final Component narration;

        Item(int x, int y, int width, int height, Option o, boolean card) {
            super(x, y, width, height, Component.literal(o.name()));
            option = o;
            key = ChoiceKey.of(o);
            this.card = card;
            textured = o.icon().getPath().startsWith("textures/")
                    && minecraft.getResourceManager().getResource(o.icon()).isPresent();
            revive = panel() == Panel.SHOP && !o.target().equals(NONE) && !o.target().equals(view.run().runId());
            active = !readOnly() && o.enabled();
            price = wallet() && o.price() > 0 ? o.price() + " мон." : "";
            String reason = paymentHint();
            String tip = o.name() + (price.isBlank() ? "" : " · " + price)
                    + (o.description().isBlank() ? "" : "\n" + o.description()) + (reason.isBlank() ? "" : "\n" + reason);
            narration = Component.literal(tip);
            boolean inline = card && !sharedDetails;
            cardLines = inline ? font.split(Component.literal(o.description()), width - 2 * CARD_INSET) : List.of();
            int suffix = font.width(selected() ? "Выбрано" : price);
            boolean clipped = font.width(o.name()) > (card ? width - 10 : width - 40 - suffix);
            String summary = clipped ? tip : inline || o.description().isBlank() ? reason
                    : o.description() + (reason.isBlank() ? "" : "  ·  " + reason);
            var lines = font.split(Component.literal(summary), span - 32);
            details = summary.isBlank() ? List.of() : !sharedDetails && lines.size() > 2
                    ? font.split(Component.literal(summary), span - 104) : lines;
        }

        private String paymentHint() {
            if (readOnly()) return "";
            if (selected()) return "Выбрано";
            if (revive && view.party().players().stream().noneMatch(m -> m.id().equals(option.target()) && m.connected()))
                return "Игрок вне сети";
            if (!price.isBlank()) {
                int left = view.run().wallet() - option.price();
                if (active) return "Останется " + left + " мон.";
                if (left < 0) return "Не хватает " + (-left) + " мон.";
            }
            return active ? "" : "Сейчас недоступно";
        }

        private boolean selected() {
            return !active && (panel() == Panel.CHALLENGES || panel() == Panel.TAILOR);
        }

        @Override public void onPress() { if (active) choose(option); }
        @Override public ComponentPath nextFocusPath(FocusNavigationEvent event) {
            // Tab exposes the price shortfall or disabled reason. Activation still requires active.
            return visible && !isFocused() ? ComponentPath.leaf(this) : null;
        }
        @Override protected void updateWidgetNarration(NarrationElementOutput output) {
            defaultButtonNarrationText(output);
            output.add(NarratedElementType.HINT, narration);
        }

        @Override protected void renderWidget(GuiGraphics g, int mx, int my, float delta) {
            int x = getX(), y = getY();
            boolean hot = isHoveredOrFocused();
            boolean selected = selected();
            int color = selected ? MINT : !active && !readOnly() ? 0xffaaa4bd : hot ? GOLD : TEXT;
            int edge = selected ? MINT : hot ? GOLD : active ? LINE : 0xff494160;
            g.fill(x, y, x + width, y + height, edge);
            g.fillGradient(x + 1, y + 1, x + width - 1, y + height - 1, hot ? 0xff453455 : SOFT, INK);
            int cx = card ? x + width / 2 : x + 13, cy = card ? y + layout.iconY() : y + height / 2;
            if (textured) {
                int size = card ? 26 : 14;
                g.blit(option.icon(), cx - size / 2, cy - size / 2, size, size, 0, 0, 32, 32, 32, 32);
            } else if (revive) {
                g.fill(cx - 2, cy - 6, cx + 2, cy + 6, MINT);
                g.fill(cx - 6, cy - 2, cx + 6, cy + 2, MINT);
            } else {
                diamond(g, cx, cy, card ? 9 : 4, selected ? MINT : GOLD);
                diamond(g, cx, cy, card ? 6 : 2, INK);
            }
            if (card) {
                g.drawCenteredString(font, fit(font, option.name(), width - 10), cx, y + layout.nameY(), color);
                for (int i = 0; i < cardLines.size(); i++)
                    g.drawCenteredString(font, cardLines.get(i), cx, y + layout.textY() + layout.step() * i, MUTED);
            } else {
                String note = selected ? "Выбрано" : price;
                int suffix = font.width(note);
                g.drawString(font, fit(font, option.name(), width - 40 - suffix), x + 25, cy - 4, color, false);
                g.drawString(font, note, x + width - suffix - 8, cy - 4, active ? GOLD : selected ? MINT : RED, false);
            }
        }
    }
}
