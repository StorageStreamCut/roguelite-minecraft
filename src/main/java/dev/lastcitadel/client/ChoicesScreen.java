package dev.lastcitadel.client;

import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.gui.screens.inventory.tooltip.ClientTooltipPositioner;
import net.minecraft.network.chat.Component;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelStyle.*;

/** The server is the sole source of prices, eligibility, effects and recipient IDs. */
final class ChoicesScreen extends CitadelScreen {
    private static final int PAGE = 5;
    private static final int OPTIONS_TOP = 53;
    private int page, pages;
    private AbstractButton close;
    ChoicesScreen(View view) { super(view); }

    private boolean readOnly() { return panel() == Panel.RELICS || panel() == Panel.ARMORY; }
    private boolean wallet() { return panel() == Panel.SHOP || panel() == Panel.EVENT; }

    @Override protected ClientTooltipPositioner tooltipPositioner(ClientTooltipPositioner anchor) {
        if (panel() == Panel.REWARD && close != null)
            return TooltipBounds.wrap(anchor, top + OPTIONS_TOP, close.getRectangle());
        return super.tooltipPositioner(anchor);
    }

    @Override protected void build() {
        var items = view.options();
        pages = Math.max(1, (items.size() + PAGE - 1) / PAGE);
        page = Math.min(page, pages - 1);
        boolean cards = panel() == Panel.REWARD && items.size() <= 3;
        int area = tall - 112;
        int x = left + 16, y = top + OPTIONS_TOP;
        for (int i = page * PAGE; i < Math.min(items.size(), (page + 1) * PAGE); i++) {
            int w = cards ? (span - 27) / items.size() : span - 32;
            int h = cards ? area : area / PAGE;
            addRenderableWidget(new Item(x + (cards ? i * w : 0), y + (cards ? 0 : (i % PAGE) * h),
                    cards ? w - 5 : w, h - 3, items.get(i), cards));
        }
        if (pages > 1) {
            button(x, bottom - 50, 42, 19, "<", page > 0, false, "Назад", () -> { page--; rebuildWidgets(); });
            button(left + span - 58, bottom - 50, 42, 19, ">", page + 1 < pages, false, "Далее",
                    () -> { page++; rebuildWidgets(); });
        }
        close = button(width / 2 - 60, bottom - 50, 120, 19, "Закрыть", true, false, "Esc", this::onClose);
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
            case SHOP, EVENT -> "Общий кошелёк  ·  " + view.run().wallet();
            case REWARD -> "Личная награда  ·  один вариант";
            case RELICS, ARMORY -> "Коллекция  ·  только просмотр";
            case TAILOR -> "Открытые украшения";
            case CHALLENGES -> "Выберите цель для следующего забега";
            default -> Words.name(view.party().worldId());
        };
        center(g, subtitle + (pages > 1 ? "     " + (page + 1) + " / " + pages : ""), top + 39, MINT);
        if (view.options().isEmpty()) {
            String message = switch (panel()) {
                case RELICS -> "Список реликвий пока пуст";
                case TRAINING -> "Здесь можно освоиться перед походом";
                case TAVERN -> "Безопасное место для встречи с отрядом";
                default -> "Нет доступных вариантов";
            };
            diamond(g, width / 2, top + tall / 2 - 23, 5, GOLD);
            center(g, message, top + tall / 2, TEXT);
        }
        status(g, bottom - 21, view.options().isEmpty() ? "Esc  ·  Назад" : "Наведите курсор для подробностей");
    }

    private final class Item extends AbstractButton implements KeyedControl {
        @Override public Object focusKey() { return ChoiceKey.of(option); }

        final Option option;
        final boolean card, textured, revive;
        final String price;

        Item(int x, int y, int width, int height, Option o, boolean card) {
            super(x, y, width, height, Component.literal(o.name()));
            option = o;
            this.card = card;
            textured = o.icon().getPath().startsWith("textures/")
                    && minecraft.getResourceManager().getResource(o.icon()).isPresent();
            revive = panel() == Panel.SHOP && !o.target().equals(NONE) && !o.target().equals(view.run().runId());
            active = !readOnly() && o.enabled();
            price = wallet() && o.price() > 0 ? o.price() + " мон." : "";
            String reason = active || readOnly() ? "" : wallet() && o.price() > view.run().wallet()
                    ? Words.result(Result.NO_FUNDS) : panel() == Panel.TAILOR || panel() == Panel.CHALLENGES
                    ? "Выбрано" : "Сейчас недоступно";
            String tip = o.name() + (price.isBlank() ? "" : " · " + price)
                    + (o.description().isBlank() ? "" : "\n" + o.description()) + (reason.isBlank() ? "" : "\n" + reason);
            setTooltip(Tooltip.create(Component.literal(tip)));
        }

        @Override public void onPress() { if (active) choose(option); }
        @Override protected void updateWidgetNarration(NarrationElementOutput output) {
            defaultButtonNarrationText(output);
        }

        @Override protected void renderWidget(GuiGraphics g, int mx, int my, float delta) {
            int x = getX(), y = getY();
            boolean hot = isHoveredOrFocused();
            boolean selected = !active && (panel() == Panel.CHALLENGES || panel() == Panel.TAILOR);
            int color = selected ? MINT : !active && !readOnly() ? 0xffaaa4bd : hot ? GOLD : TEXT;
            int edge = selected ? MINT : hot ? GOLD : active ? LINE : 0xff494160;
            g.fill(x, y, x + width, y + height, edge);
            g.fillGradient(x + 1, y + 1, x + width - 1, y + height - 1, hot ? 0xff453455 : SOFT, INK);
            int cx = card ? x + width / 2 : x + 13, cy = card ? y + 22 : y + height / 2;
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
                g.drawCenteredString(font, fit(font, option.name(), width - 10), cx, y + 40, color);
                var lines = font.split(Component.literal(option.description()), width - 12);
                for (int i = 0; i < Math.min(lines.size(), (height - 60) / 11); i++)
                    g.drawCenteredString(font, lines.get(i), cx, y + 57 + 11 * i, MUTED);
            } else {
                String note = selected ? "Выбрано" : price;
                int suffix = font.width(note);
                g.drawString(font, fit(font, option.name(), width - 40 - suffix), x + 25, cy - 4, color, false);
                g.drawString(font, note, x + width - suffix - 8, cy - 4, active ? GOLD : selected ? MINT : RED, false);
            }
        }
    }
}
