package dev.lastcitadel.client;

import static dev.lastcitadel.api.Contract.*;

/** Instructions only. Training and scoring stay with gameplay. */
final class StationScreen extends CitadelScreen {
    StationScreen(View view) { super(view); }

    @Override protected int panelWidth() { return 254; }
    @Override protected int panelHeight() { return 110; }

    @Override protected void build() {
        button(71, 68, 112, 19, "К мишеням", true, true, "", this::onClose);
    }

    @Override protected void content(CitadelUi ui) {
        ui.header(title.getString());
        ui.label("Подойдите к мишени с пустой рукой.", 10, 32, 234, ui.theme.paper);
        ui.label("Прицельтесь и нажмите " + minecraft.options.keyUse.getTranslatedKeyMessage().getString(),
                10, 44, 234, ui.theme.label);
        ui.label("Попадание в центр даёт 3 очка.", 10, 56, 234, ui.theme.key);
        footer("Esc  ·  Вернуться во двор");
    }
}
