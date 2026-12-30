package dev.lastcitadel.client;

import dev.lastcitadel.client.RouteLayout.Star;
import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.components.Tooltip;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.network.chat.Component;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelStyle.*;

/** No generation state on the client. The path, visible types and outgoing edges come from this view only. */
final class RouteScreen extends CitadelScreen {
    private final Map<Integer, Star> stars = new LinkedHashMap<>();
    private boolean choose;

    RouteScreen(View view) { super(view); }

    @Override protected void build() {
        choose = leader() && self().life() == Life.ALIVE;
        stars.clear();
        for (var star : RouteLayout.place(view.run().route(), width, height)) {
            stars.put(star.node().id(), star);
            addRenderableWidget(new Node(star));
        }
        button(width - 79, height - 33, 65, 19, "Закрыть", true, false, "Esc", this::onClose);
    }

    @Override public void renderBackground(GuiGraphics g, int mx, int my, float delta) {
        field(g, width, height, true);
        content(g, mx, my, delta);
    }

    @Override protected void content(GuiGraphics g, int mx, int my, float delta) {
        center(g, title.getString(), 12, GOLD);
        center(g, "Этап " + view.run().stage() + "  ·  " + Words.name(view.party().worldId()), 26, MUTED);
        rule(g, 17, 42, width - 34);
        for (var src : stars.values()) {
            for (int id : src.node().edges()) {
                var dst = stars.get(id);
                if (dst == null) continue;
                boolean visited = src.node().visited() && dst.node().visited();
                boolean next = src.node().id() == view.run().current() && dst.node().available();
                line(g, src.x(), src.y(), dst.x(), dst.y(), visited ? MINT : next ? GOLD : 0xff51476b,
                        visited || next ? 2 : 1);
            }
        }
        rule(g, 17, height - 44, width - 34);
        g.drawString(font, fit(font, choose ? "Выберите следующий узел" : "Маршрут выбирает лидер", width - 110),
                16, height - 32, TEXT, false);
        status(g, height - 16, "");
    }

    private final class Node extends AbstractButton implements KeyedControl {
        @Override public Object focusKey() { return star.node().id(); }

        private final Star star;

        Node(Star star) {
            super(star.x() - star.radius(), star.y() - star.radius(), 2 * star.radius() + 1, 2 * star.radius() + 1,
                    Component.literal(Words.node(star.node().type())));
            this.star = star;
            var node = star.node();
            active = node.available() && choose;
            String state = node.id() == view.run().current() ? "Вы здесь" : node.visited() ? "Пройдено"
                    : active ? "Выбрать" : node.available() ? "Ожидаем лидера" : "Недоступно";
            setTooltip(Tooltip.create(Component.literal(getMessage().getString() + "  ·  " + state)));
        }

        @Override public void onPress() {
            if (active) send(Verb.SELECT_NODE, NONE, EMPTY, star.node().id());
        }
        @Override protected void updateWidgetNarration(NarrationElementOutput output) {
            defaultButtonNarrationText(output);
        }

        @Override protected void renderWidget(GuiGraphics g, int mx, int my, float delta) {
            var n = star.node();
            int x = star.x(), y = star.y(), r = star.radius();
            boolean current = n.id() == view.run().current();
            boolean boss = n.type() == NodeType.FINAL_BOSS;
            boolean hot = isHoveredOrFocused();
            int color = hot ? TEXT : n.available() ? GOLD : n.visited() ? MINT : boss ? RED : 0xff8278a1;
            if (n.available() || current) {
                diamond(g, x, y, r + 4, hot ? 0xaff6d595 : current ? 0x6a93dfcc : 0x66f6d595);
                diamond(g, x, y, r + 1, color);
            }
            int size = n.type() == null ? Math.max(4, r / 2) : r;
            disc(g, x, y, size, color);
            disc(g, x, y, size - (r > 9 ? 2 : 1), hot && active ? 0xff4b334b : INK);
            if (boss) {
                int s = Math.min(5, r - 2);
                for (int i = -s; i <= s; i++) {
                    int h = Math.abs(i) == s || i == 0 ? s : s / 2;
                    g.fill(x + i, y - h, x + i + 1, y + s - 1, RED);
                }
                g.fill(x - s, y + s, x + s + 1, y + s + 1, GOLD);
            } else if (current || n.visited()) {
                diamond(g, x, y, Math.max(2, r / 3), color);
            } else if (n.available()) {
                String symbol = switch (n.type()) {
                    case BATTLE -> "Б";
                    case MERCHANT -> "Т";
                    case REST -> "О";
                    case EVENT -> "?";
                    case CHEST_BRONZE -> "I";
                    case CHEST_SILVER -> "II";
                    case CHEST_GOLD -> "III";
                    case MINIBOSS -> "М";
                    default -> "";
                };
                if (r >= 7) g.drawCenteredString(font, symbol, x, y - 4, color);
                else diamond(g, x, y, 2, color);
            }
            if ((n.available() || current || boss) && stars.size() <= 5) {
                String caption = current ? "Вы здесь" : Words.node(n.type());
                g.drawCenteredString(font, fit(font, caption, Math.min(116, RouteScreen.this.width / 4)), x, y + size + 12, color);
            }
        }
    }

    private static void disc(GuiGraphics g, int x, int y, int r, int color) {
        for (int row = -r; row <= r; row++) {
            int dx = (int) Math.round(Math.sqrt(r * r - row * row));
            g.fill(x - dx, y + row, x + dx + 1, y + row + 1, color);
        }
    }
}
