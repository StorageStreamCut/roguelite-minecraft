package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import net.minecraft.Util;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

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
        button(424, 704, 356, 70, "В свой мир", true, false, "", () -> send(Verb.EXIT));
        button(820, 704, 356, 70, "К группе", true, true, "", () -> open(Panel.PARTY));
    }

    @Override protected void content(CitadelUi ui) {
        if (panel() == Panel.TRAVEL) {
            ui.art(Art.ROSE, 800, 370, 220);
            for (int i = 0; i < 5; i++)
                ui.art(Art.STAR, 800 + (i - 2) * 35, 686, 17, (ticks / 4) % 5 == i ? 1f : .38f);
            ui.heading(terrain.active() ? "Загружаем местность" : view.run().phase() == Phase.RETURNING
                    ? "Возвращение в цитадель" : "Готовим следующий зал", 800, 550, 56, 1200, ui.theme.paper);
            ui.center(view.message(), 800, 625, 23, 1216, ui.theme.highlight);
            ui.center(terrain.active() ? "Esc     Скрыть экран загрузки" : "Ожидаем группу", 800, 854, 19, 840, ui.theme.label);
            return;
        }
        boolean victory = view.result() == Result.VICTORY;
        ui.banner(Words.name(view.party().worldId()) + "  ·  " + Words.difficulty(view.party().difficulty()), "Итог забега");
        ui.art(victory ? Art.BANNER : Art.KING, 800, 261, 191);
        ui.heading(Words.result(view.result()), 800, 421, 76, 1100, victory ? ui.theme.key : UiTheme.DANGER);
        if (victory && !view.message().isBlank()) {
            ui.center("Реликвия в коллекции", 800, 496, 19, 840, ui.theme.label);
            ui.heading(view.message(), 800, 540, 39, 1140, ui.theme.highlight);
        } else if (view.result() == Result.DISCONNECTED) {
            ui.center("Время возвращения истекло", 800, 496, 23, 1000, ui.theme.label);
            ui.center("Награда за этот забег недоступна", 800, 540, 23, 1000, ui.theme.paper);
        } else ui.center("Отряд вернулся в цитадель", 800, 516, 25, 1000, ui.theme.paper);
        if (!view.options().isEmpty()) {
            var report = view.options().getFirst();
            ui.center("Испытание «" + report.name() + "»", 800, 607, 22, 1112, ui.theme.key);
            ui.center(report.description(), 800, 643, 22, 1128, ui.theme.paper);
        }
        footer(ui, "Перейти", "Закрыть", "Новый забег начнётся с нуля");
    }
}
