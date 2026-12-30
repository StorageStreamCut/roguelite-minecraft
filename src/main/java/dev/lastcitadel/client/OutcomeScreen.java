package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelStyle.*;

final class OutcomeScreen extends CitadelScreen {
    private final TerrainWait terrain = new TerrainWait();

    OutcomeScreen(View view) { super(view); }

    @Override void update(View next) {
        if (next.panel() == Panel.TRAVEL) terrain.depart();
        // RESULT uses the same wire field for the personal outcome and command failures.
        // A late reply still acknowledges a click and carries the current party revision.
        if (panel() == Panel.RESULT && next.panel() == Panel.RESULT && !next.requestId().equals(NONE)
                && view.run().phase().lobby() && view.party().partyId().equals(next.party().partyId())) {
            if (next.result() != view.result()) {
                notice = notice.receive(next.requestId(), next.result(), ticks);
                next = new View(next.requestId(), next.revision(), next.party(), next.run(), next.panel(),
                        view.result(), view.message(), next.options());
            } else notice = ScreenNotice.CLEAR;
        }
        super.update(next);
    }

    /** A same-dimension move can arrive several frames before the new section is rendered. */
    boolean awaitTerrain(View next) {
        if (panel() != Panel.TRAVEL || next.panel() != Panel.NONE
                || !terrain.arrive(view.run(), next.run(), Util.getMillis())) return false;
        // A delayed rejection also contains the current node. Keep waiting for its section.
        notice = notice.receive(next.requestId(), next.result(), ticks);
        return true;
    }

    @Override public void tick() {
        super.tick();
        if (!terrain.active() || minecraft.screen != this) return;
        var p = minecraft.player;
        var level = minecraft.level;
        // A fallen teammate travels with the party and needs the new section rendered too.
        if (p == null || level == null || !p.isAlive()
                || level.isLoaded(p.blockPosition()) && minecraft.levelRenderer.isSectionCompiled(p.blockPosition())) {
            minecraft.setScreen(null);
        } else if (terrain.timedOut(Util.getMillis())) {
            LastCitadel.LOG.warn("Last Citadel terrain wait expired run={} pos={}", view.run().runId(), p.blockPosition());
            minecraft.setScreen(null);
        }
    }

    @Override public void onClose() {
        // The server already closed TRAVEL at arrival. Its old revision can no longer be sent.
        if (terrain.active()) minecraft.setScreen(null);
        else super.onClose();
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
            center(g, terrain.active() ? "Загружаем местность" : view.run().phase() == Phase.RETURNING
                    ? "Возвращение в цитадель" : "Готовим следующий зал", mid, TEXT);
            if (!view.message().isBlank()) center(g, view.message(), mid + 18, TEXT);
            status(g, mid + 38, terrain.active() ? "Esc  ·  Скрыть экран загрузки" : "Ожидаем группу");
            return;
        }
        boolean victory = view.result() == Result.VICTORY;
        boolean challenge = !view.options().isEmpty();
        if (challenge) mid -= 9;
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
        if (challenge) {
            var report = view.options().getFirst();
            center(g, "Испытание «" + report.name() + "»", mid + 44, GOLD);
            center(g, report.description(), mid + 56, TEXT);
        }
        status(g, bottom - 21, "Новый забег начнётся с нуля");
    }
}
