package dev.lastcitadel.client;

import net.minecraft.client.gui.GuiGraphics;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelStyle.*;

final class OutcomeScreen extends CitadelScreen {
    private int arrivedAt = -1;

    OutcomeScreen(View view) { super(view); }

    /** A same-dimension move can arrive several frames before the new section is rendered. */
    boolean awaitTerrain(View next) {
        if (panel() != Panel.TRAVEL || next.result() != Result.OK || next.run().phase() != Phase.ACTIVE_NODE
                || !view.run().runId().equals(next.run().runId()) || next.run().current() == view.run().current())
            return false;
        if (arrivedAt < 0) arrivedAt = ticks;
        return true;
    }

    @Override public void tick() {
        super.tick();
        if (arrivedAt < 0 || minecraft.screen != this) return;
        var p = minecraft.player;
        var level = minecraft.level;
        // A fallen teammate travels with the party and needs the new section rendered too.
        if (p == null || level == null || !p.isAlive() || ticks - arrivedAt >= 60
                || level.isLoaded(p.blockPosition()) && minecraft.levelRenderer.isSectionCompiled(p.blockPosition()))
            minecraft.setScreen(null);
    }

    @Override protected void build() {
        if (panel() == Panel.TRAVEL) return;
        button(width / 2 - 119, bottom - 54, 114, 22, "В свой мир", true, false, "", () -> send(Verb.EXIT));
        button(width / 2 + 5, bottom - 54, 114, 22, "К группе", true, true, "", () -> open(Panel.PARTY));
    }

    @Override protected void content(GuiGraphics g, int mx, int my, float delta) {
        int mid = top + tall / 2;
        if (panel() == Panel.TRAVEL) {
            for (int i = 0; i < 5; i++)
                diamond(g, width / 2 + (i - 2) * 21, mid - 24, 4, (ticks / 4) % 5 == i ? GOLD : LINE);
            center(g, arrivedAt >= 0 ? "Загружаем местность" : view.run().phase() == Phase.RETURNING
                    ? "Возвращение в цитадель" : "Готовим следующий зал", mid, TEXT);
            status(g, mid + 24, "Ожидаем группу");
            return;
        }
        boolean victory = view.result() == Result.VICTORY;
        int color = victory ? GOLD : RED;
        diamond(g, width / 2, mid - 55, 12, color);
        diamond(g, width / 2, mid - 55, 9, INK);
        diamond(g, width / 2, mid - 55, 4, color);
        center(g, Words.result(view.result()), mid - 29, color);
        center(g, Words.name(view.party().worldId()) + "  ·  " + Words.difficulty(view.party().difficulty()), mid - 8, TEXT);
        if (victory && !view.message().isBlank()) {
            center(g, "Реликвия в коллекции", mid + 14, MUTED);
            center(g, view.message(), mid + 29, MINT);
        } else if (view.result() == Result.DISCONNECTED) {
            center(g, "Время возвращения истекло", mid + 14, MUTED);
            center(g, "Награда за этот забег недоступна", mid + 29, TEXT);
        } else center(g, "Отряд вернулся в цитадель", mid + 17, MUTED);
        status(g, bottom - 21, "Новый забег начнётся с нуля");
    }
}
