package dev.lastcitadel.client;

import net.minecraft.client.gui.GuiGraphics;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelStyle.*;

/** The inn leads to the existing party actions. Target scoring stays in gameplay. */
final class StationScreen extends CitadelScreen {
    StationScreen(View view) { super(view); }

    @Override protected void build() {
        int y = bottom - 53;
        if (panel() == Panel.TRAINING) {
            button(width / 2 - 67, y, 134, 21, "К мишеням", true, true, "", this::onClose);
            return;
        }
        int w = (span - 42) / 3;
        int x = width / 2 - w / 2;
        button(x - w - 5, y, w, 21, "Игроки", true, invitations() > 0, "", () -> open(Panel.DIRECTORY));
        button(x, y, w, 21, "К группе", true, invitations() == 0, "", () -> open(Panel.PARTY));
        button(x + w + 5, y, w, 21, "Закрыть", true, false, "", this::onClose);
    }

    private long invitations() { return view.party().contacts().stream().filter(Contact::invitedMe).count(); }

    @Override protected void content(GuiGraphics g, int mx, int my, float delta) {
        int mid = top + (tall - 22) / 2;
        if (panel() == Panel.TRAINING) {
            int x = width / 2, y = mid - 37;
            for (int r = 18; r >= 2; r -= 4)
                g.fill(x - r, y - r, x + r + 1, y + r + 1, r % 8 == 2 ? RED : INK);
            center(g, "Проверка меткости", mid - 8, GOLD);
            center(g, "Подойдите к мишени с пустой рукой.", mid + 10, TEXT);
            var use = minecraft.options.keyUse.getTranslatedKeyMessage().getString();
            center(g, "Прицельтесь и нажмите " + use, mid + 24, TEXT);
            center(g, "Попадание в центр даёт 3 очка.", mid + 41, MINT);
            status(g, bottom - 20, "Esc  ·  Вернуться во двор");
            return;
        }

        var party = view.party();
        int count = party.players().size();
        long ready = party.players().stream().filter(Member::ready).count();
        for (int i = 0; i < 4; i++) {
            int x = width / 2 + (2 * i - 3) * 13, y = mid - 43;
            int color = i >= count ? LINE : party.players().get(i).ready() ? MINT : GOLD;
            diamond(g, x, y, 9, color);
            diamond(g, x, y, 7, INK);
            if (i < count) diamond(g, x, y, 4, color);
        }
        center(g, "В отряде  " + count + " / 4    ·    Готовы  " + ready + " / " + count, mid - 19, TEXT);
        String captain = party.players().stream().filter(m -> m.id().equals(party.leaderId()))
                .map(Member::name).findFirst().orElse("");
        center(g, "Лидер  ·  " + captain, mid - 3, GOLD);
        rule(g, left + 38, mid + 15, span - 76);
        long inbox = invitations();
        String activity = inbox > 0 ? "Входящие приглашения  ·  " + inbox
                : count == 4 ? "Отряд в полном составе" : "Свободные игроки  ·  " + party.contacts().size();
        center(g, activity, mid + 29, inbox > 0 ? MINT : TEXT);
        status(g, bottom - 20, inbox > 0 ? "Откройте «Игроки», чтобы принять приглашение"
                : leader() && count < 4 ? "Пригласите союзников через «Игроки»" : "Класс и готовность — в меню группы");
    }
}
