package dev.lastcitadel.client;

import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** Information and entry points only. Training and target scoring stay with gameplay. */
final class StationScreen extends CitadelScreen {
    StationScreen(View view) { super(view); }

    @Override protected Scene background() { return Scene.KEEP; }

    @Override protected void build() {
        if (panel() == Panel.TRAINING) {
            button(100, 707, 413, 66, "К мишеням", true, true, "", this::onClose);
        } else {
            button(94, 707, 260, 66, "Игроки", true, invitations() > 0, "", () -> open(Panel.DIRECTORY));
            button(373, 707, 260, 66, "К группе", true, invitations() == 0, "", () -> open(Panel.PARTY));
            button(650, 707, 218, 66, "Закрыть", true, false, "", this::onClose);
        }
    }

    private long invitations() { return view.party().contacts().stream().filter(Contact::invitedMe).count(); }

    @Override protected void content(CitadelUi ui) {
        boolean training = panel() == Panel.TRAINING;
        ui.header(training ? Art.SWORD : Art.GROUP, "Последняя цитадель", title.getString());

        if (training) {
            ui.title("Проверка меткости", 104, 314, 54, 630, ui.theme.highlight);
            ui.label("Подойдите к мишени с пустой рукой.", 104, 406, 23, 655, ui.theme.paper);
            ui.label("Прицельтесь и нажмите " + minecraft.options.keyUse.getTranslatedKeyMessage().getString(),
                    104, 462, 23, 675, ui.theme.paper);
            ui.label("Попадание в центр даёт 3 очка.", 104, 537, 23, 670, ui.theme.key);
            footer(ui, "Перейти", "Вернуться во двор", "");
            return;
        }
        var party = view.party();
        int count = party.players().size();
        long ready = party.players().stream().filter(m -> m.connected() && m.ready()).count();
        ui.title("Ваш отряд", 104, 314, 54, 634, ui.theme.paper);
        ui.label("В отряде  " + count + " / 4    ·    Готовы  " + ready + " / " + count, 104, 406, 24, 654, ui.theme.highlight);
        String captain = party.players().stream().filter(m -> m.id().equals(party.leaderId()))
                .map(Member::name).findFirst().orElse("");
        ui.label("Лидер  ·  " + captain, 104, 462, 23, 684, ui.theme.label);
        long inbox = invitations();
        String activity = inbox > 0 ? "Входящие приглашения  ·  " + inbox
                : count == 4 ? "Отряд в полном составе" : "Свободные игроки  ·  " + party.contacts().size();
        ui.label(activity, 104, 540, 23, 688, inbox > 0 ? UiTheme.SUCCESS : ui.theme.paper);
        footer(ui, "Перейти", "Закрыть", inbox > 0 ? "Откройте «Игроки», чтобы принять приглашение"
                : leader() && count < 4 ? "Пригласите союзников через «Игроки»" : "Класс и готовность — в меню группы");
    }
}
