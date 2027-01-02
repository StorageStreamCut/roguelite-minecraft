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

    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }
    @Override protected int centre() { return 461; }
    @Override protected MenuSurface.Style surface() {
        return panel() == Panel.TRAVEL ? MenuSurface.Style.CLEAR : MenuSurface.Style.HALL;
    }

    @Override protected void build() {
        if (panel() == Panel.TRAVEL) return;
        button(36, 269, 125, 25, "В свой мир", true, false, "Выйти из цитадели", () -> send(Verb.EXIT));
        button(170, 269, 125, 25, "К группе", true, true, "", () -> open(Panel.PARTY));
    }

    @Override protected void content(CitadelUi ui) {
        if (panel() == Panel.TRAVEL) {
            String text = "Готовим следующий зал";
            ui.scaled(text, 320 - Math.round(ui.measure(text) * .75f), 180, 400, ui.theme.highlight, 1.5f);
            return;
        }
        boolean victory = view.result() == Result.VICTORY;
        int color = victory ? ui.theme.key : UiTheme.DANGER;
        ui.subheading("Итог забега", 37, 57, 245);
        String title = Words.result(view.result());
        float size = Math.min(3, 268f / Math.max(1, ui.measure(title)));
        ui.scaled(title, 35, 91, 274, victory ? UiTheme.SUCCESS : UiTheme.DANGER, size);
        ui.label(Words.name(view.party().worldId()) + "   /   " + Words.difficulty(view.party().difficulty()),
                37, 123, 275, ui.theme.label);
        String message = victory && !view.message().isBlank() ? "Реликвия  ·  " + view.message()
                : view.result() == Result.DISCONNECTED ? "Время возвращения истекло. Награда недоступна."
                : "Отряд вернулся в цитадель";
        ui.lines(ui.wrap(message, 268), 37, 151, false, ui.theme.paper);
        if (!view.options().isEmpty()) {
            var report = view.options().getFirst();
            ui.section("Испытание «" + report.name() + "»", 37, 197, 264);
            ui.lines(ui.wrap(report.description(), 258), 37, 219, false, ui.theme.paper);
        }
        int y = 163 + (int)(2 * Math.sin((Util.getMillis() % 5000) * Math.PI / 2500));
        MenuSurface.disc(ui, centre(), y, 81, ui.theme.base, color, true);
        ui.art(victory ? CitadelUi.Art.CROWN : CitadelUi.Art.KING, centre(), y, 116);
        MenuSurface.dais(ui, centre(), 270, 103, color);
        footer("Новый забег начнётся с нуля");
    }
}
