package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import net.minecraft.Util;
import static dev.lastcitadel.api.Contract.*;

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

    @Override protected int panelWidth() { return panel() == Panel.TRAVEL ? 224 : 282; }
    @Override protected int panelHeight() { return panel() == Panel.TRAVEL ? 62 : 148; }

    @Override protected void build() {
        if (panel() == Panel.TRAVEL) return;
        button(9, 108, 128, 19, "В свой мир", true, false, "", () -> send(Verb.EXIT));
        button(145, 108, 128, 19, "К группе", true, true, "", () -> open(Panel.PARTY));
    }

    @Override protected void content(CitadelUi ui) {
        if (panel() == Panel.TRAVEL) {
            String state = terrain.active() ? "Загружаем местность" : view.run().phase() == Phase.RETURNING
                    ? "Возвращение в цитадель" : "Готовим следующий зал";
            ui.center(state, 112, 14, 208, ui.theme.paper);
            ui.center(view.message().isBlank() ? "· · ·" : view.message(), 112, 31, 208, ui.theme.key);
            footer(terrain.active() ? "Esc  ·  Скрыть экран загрузки" : "Ожидаем группу");
            return;
        }
        boolean victory = view.result() == Result.VICTORY;
        ui.header(title.getString());
        ui.center(Words.name(view.party().worldId()) + "  ·  " + Words.difficulty(view.party().difficulty()),
                141, 33, 263, ui.theme.label);
        ui.center(Words.result(view.result()), 141, 50, 263, victory ? UiTheme.SUCCESS : UiTheme.DANGER);
        String message = victory && !view.message().isBlank() ? "Реликвия  ·  " + view.message()
                : view.result() == Result.DISCONNECTED ? "Время возвращения истекло. Награда недоступна."
                : "Отряд вернулся в цитадель";
        ui.center(message, 141, 64, 263, ui.theme.paper);
        if (!view.options().isEmpty()) {
            var report = view.options().getFirst();
            ui.center("Испытание «" + report.name() + "»", 141, 82, 263, ui.theme.key);
            ui.center(report.description(), 141, 95, 263, ui.theme.paper);
        }
        footer("Новый забег начнётся с нуля");
    }
}
