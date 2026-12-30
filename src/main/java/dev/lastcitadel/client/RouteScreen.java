package dev.lastcitadel.client;

import dev.lastcitadel.client.RouteLayout.Star;
import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.client.gui.ComponentPath;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.narration.NarratedElementType;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.gui.navigation.FocusNavigationEvent;
import net.minecraft.network.chat.Component;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelStyle.*;

/** No generation state on the client. The path, visible types and outgoing edges come from this view only. */
final class RouteScreen extends CitadelScreen {
    private final Map<Integer, Star> stars = new LinkedHashMap<>();
    private boolean choose;
    private int stages;

    RouteScreen(View view) { super(view); }

    @Override protected void build() {
        choose = leader() && self().life() == Life.ALIVE;
        stars.clear();
        stages = view.run().route().stream().mapToInt(RouteNode::layer).max().orElse(0) + 1;
        for (var star : RouteLayout.place(view.run().route(), width, height)) {
            stars.put(star.node().id(), star);
        }
        for (var star : stars.values()) addRenderableWidget(new Node(star));
        button(width - 79, height - 33, 65, 19, "Закрыть", true, false, "", this::onClose);
    }

    @Override public void renderBackground(GuiGraphics g, int mx, int my, float delta) {
        field(g, width, height, true);
        content(g, mx, my, delta);
    }

    @Override protected void content(GuiGraphics g, int mx, int my, float delta) {
        center(g, title.getString(), 12, GOLD);
        String context = view.message().isBlank() ? Words.name(view.party().worldId()) : view.message();
        center(g, "Этап " + view.run().stage() + " / " + stages + "  ·  " + context, 26, MUTED);
        rule(g, 17, 42, width - 34);
        Node preview = getFocused() instanceof Node n ? n : null;
        if (preview == null) {
            for (var child : children())
                if (child instanceof Node n && n.contains(mx, my)) { preview = n; break; }
        }
        // Paint subdued links first, so that crossings cannot erase the chosen path.
        links(g, preview, false);
        links(g, preview, true);
        rule(g, 17, height - 44, width - 34);

        String header = choose ? "Выберите следующий узел" : "Маршрут выбирает лидер";
        String hint = "Tab  ·  Сменить узел     Esc  ·  Назад";
        if (preview != null) {
            header = preview.getMessage().getString() + "  ·  Этап " + (preview.star.node().layer() + 1);
            hint = preview.state;
        }
        int space = width - 108;
        g.drawString(font, fit(font, header, space), 16, height - 34, preview == null ? TEXT : GOLD, false);
        String error = notice.visible(ticks);
        boolean waiting = waitingForServer();
        String status = waiting ? "Ждём ответ сервера…" : !error.isBlank() ? error : hint;
        g.drawString(font, fit(font, status, space), 16, height - 19, waiting ? GOLD : error.isBlank() ? MUTED : RED, false);
    }

    private void links(GuiGraphics g, Node preview, boolean foreground) {
        for (var src : stars.values()) {
            for (int id : src.node().edges()) {
                var dst = stars.get(id);
                if (dst == null) continue;
                boolean visited = src.node().visited() && dst.node().visited();
                boolean next = src.node().id() == view.run().current() && dst.node().available();
                if ((visited || next) != foreground) continue;
                boolean selected = next && preview != null && preview.star == dst;
                int color = selected ? TEXT : visited ? MINT : next ? GOLD : 0xff50466a;
                line(g, src.x(), src.y(), dst.x(), dst.y(), color, selected ? 3 : foreground ? 2 : 1);
            }
        }
    }

    private final class Node extends AbstractButton implements KeyedControl {
        @Override public Object focusKey() { return star.node().id(); }

        private final Star star;
        private final String state;
        private final String caption;
        private final int captionHalf;

        Node(Star star) {
            super(star.x() - star.radius(), star.y() - star.radius(), 2 * star.radius() + 1, 2 * star.radius() + 1,
                    Component.literal(Words.node(star.node().type())));
            this.star = star;
            var node = star.node();
            active = node.available() && choose;
            boolean current = node.id() == view.run().current();
            state = current ? "Вы здесь" : node.visited() ? "Пройдено"
                    : active ? "ЛКМ или Enter  ·  Выбрать" : node.available() ? "Маршрут выбирает лидер" : "Недоступно";
            caption = current ? "Вы здесь" : getMessage().getString();
            int textWidth = font.width(caption);
            captionHalf = (node.available() || current || node.type() == NodeType.FINAL_BOSS)
                    && labelFits(star, textWidth) ? textWidth / 2 + 3 : 0;
        }

        boolean contains(int x, int y) {
            return Math.abs(x - star.x()) <= star.radius() && Math.abs(y - star.y()) <= star.radius();
        }

        @Override public ComponentPath nextFocusPath(FocusNavigationEvent event) {
            // Spectators and party members can inspect the same exits without a vote.
            if (star.node().available() && visible && !isFocused()) return ComponentPath.leaf(this);
            return super.nextFocusPath(event);
        }

        @Override public void onPress() {
            if (active) send(Verb.SELECT_NODE, NONE, EMPTY, star.node().id());
        }
        @Override protected void updateWidgetNarration(NarrationElementOutput output) {
            defaultButtonNarrationText(output);
            output.add(NarratedElementType.HINT, Component.literal(state));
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
            } else if (current) {
                diamond(g, x, y, Math.max(3, r / 2), MINT);
                diamond(g, x, y, Math.max(1, r / 2 - 2), INK);
            } else if (n.visited()) {
                diamond(g, x, y, Math.max(2, r / 3), color);
            } else if (n.available() && n.type() != null) {
                if (r >= 7) symbol(g, n.type(), x, y, color);
                else diamond(g, x, y, 2, color);
            }
            if (captionHalf > 0) {
                int labelY = y + size + 7;
                g.fill(x - captionHalf, labelY - 2, x + captionHalf + 1, labelY + 10, 0xee110f21);
                g.drawCenteredString(font, caption, x, labelY, color);
            }
        }
    }

    private boolean labelFits(Star star, int textWidth) {
        int half = textWidth / 2 + 5;
        int y = star.y() + star.radius() + 7;
        if (star.x() - half < 4 || star.x() + half >= width - 4 || y + 12 >= height - 44) return false;
        for (var other : stars.values()) {
            if (star == other) continue;
            int dx = Math.abs(other.x() - star.x());
            if (dx != 0 && dx < 2 * half) return false;
            if (dx == 0 && other.y() > star.y() && other.y() - other.radius() - 4 <= y + 12) return false;
        }
        return true;
    }

    /** Nine-pixel route symbols. Chest tiers have both a material colour and a stud count. */
    private void symbol(GuiGraphics g, NodeType kind, int x, int y, int color) {
        if (kind.chest()) {
            int studs = kind == NodeType.CHEST_GOLD ? 3 : kind == NodeType.CHEST_SILVER ? 2 : 1;
            int metal = studs == 3 ? GOLD : studs == 2 ? 0xffd0e3ff : 0xffde9b71;
            g.renderOutline(x - 4, y - 3, 9, 7, metal);
            g.fill(x - 3, y - 1, x + 4, y, metal);
            for (int i = 0; i < studs; i++) {
                int at = x + 2 * i - (studs - 1);
                g.fill(at, y + 1, at + 1, y + 2, TEXT);
            }
        } else if (kind == NodeType.BATTLE) {
            for (int i = -3; i <= 3; i++) {
                g.fill(x + i, y + i, x + i + 1, y + i + 1, color);
                g.fill(x - i, y + i, x - i + 1, y + i + 1, color);
            }
            g.fill(x - 4, y + 1, x - 1, y + 2, color);
            g.fill(x + 2, y + 1, x + 5, y + 2, color);
        } else if (kind == NodeType.REST) {
            g.fill(x - 1, y - 4, x + 2, y + 5, MINT);
            g.fill(x - 4, y - 1, x + 5, y + 2, MINT);
        } else if (kind == NodeType.MINIBOSS) {
            g.fill(x - 3, y - 3, x + 4, y + 2, RED);
            g.fill(x - 2, y, x + 3, y + 4, RED);
            g.fill(x - 2, y - 1, x, y + 1, INK);
            g.fill(x + 1, y - 1, x + 3, y + 1, INK);
            g.fill(x, y + 2, x + 1, y + 4, INK);
        } else if (kind == NodeType.MERCHANT) {
            disc(g, x, y, 4, GOLD);
            disc(g, x, y, 3, 0xff794724);
            diamond(g, x, y, 2, GOLD);
        } else {
            g.drawCenteredString(font, "?", x, y - 4, color);
        }
    }

    private static void disc(GuiGraphics g, int x, int y, int r, int color) {
        for (int row = -r; row <= r; row++) {
            int dx = (int) Math.round(Math.sqrt(r * r - row * row));
            g.fill(x - dx, y + row, x + dx + 1, y + row + 1, color);
        }
    }
}
