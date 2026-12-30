package dev.lastcitadel.client;

import net.minecraft.client.gui.GuiGraphics;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelStyle.*;

/** Entry, roster, the invitation directory and the launch portal share the same party snapshot. */
final class PartyScreen extends CitadelScreen {
    private int page;
    private static final int PAGE = 5;

    PartyScreen(View view) { super(view); }

    @Override protected void build() {
        if (panel() == Panel.NONE) {
            button(width / 2 - 85, bottom - 80, 170, 23, "Войти в цитадель", true, true,
                    "Сохранить снаряжение и переместиться в лобби", () -> send(Verb.ENTER));
            button(width / 2 - 85, bottom - 51, 170, 20, "Остаться в мире", true, false, "", this::onClose);
        } else if (panel() == Panel.DIRECTORY) directory();
        else controls();
    }

    private void directory() {
        var contacts = view.party().contacts();
        int last = Math.max(0, (contacts.size() - 1) / PAGE);
        page = Math.min(page, last);
        int row = (tall - 108) / PAGE;
        for (int i = page * PAGE; i < Math.min(contacts.size(), (page + 1) * PAGE); i++) {
            var c = contacts.get(i);
            boolean join = c.invitedMe();
            boolean eligible = join ? view.party().players().size() == 1 : leader() && view.party().players().size() < 4;
            String name = join ? "Принять · " + c.name() : "Пригласить · " + c.name();
            button(left + 18, top + 50 + i % PAGE * row, span - 36, row - 3, name, eligible, join,
                    join ? "Присоединиться к группе " + c.name() : "Пригласить игрока " + c.name(),
                    () -> send(join ? Verb.JOIN : Verb.INVITE, c.id(), EMPTY, 0));
        }
        button(left + 18, bottom - 49, 30, 18, "<", page > 0, false, "Назад", () -> { page--; rebuildWidgets(); });
        button(left + span - 48, bottom - 49, 30, 18, ">", page < last, false, "Далее", () -> { page++; rebuildWidgets(); });
        button(width / 2 - 82, bottom - 49, 78, 18, "Обновить", true, false, "Обновить список", () -> send(Verb.SYNC));
        button(width / 2 + 4, bottom - 49, 78, 18, "К группе", true, false, "", () -> open(Panel.PARTY));
    }

    private void controls() {
        var me = self();
        var party = view.party();
        int half = span / 2 - 20;
        int x = left + span / 2 + 5;
        int y = top + 53;
        int row = (tall - 117) / 5;
        button(x, y, half, row - 3, Words.name(party.worldId()), leader() && view.options().size() > 1, false,
                "Мир · " + Words.name(party.worldId()), () -> {
                    var worlds = view.options();
                    int current = 0;
                    while (current < worlds.size() && !worlds.get(current).id().equals(party.worldId())) current++;
                    send(Verb.WORLD, NONE, worlds.get((current + 1) % worlds.size()).id(), 0);
                });
        button(x, y + row, half, row - 3, "Сложность · " + Words.difficulty(party.difficulty()), leader(), false,
                "Лидер меняет сложность. Готовность сбросится.", () ->
                        send(Verb.DIFFICULTY, NONE, EMPTY, (party.difficulty().ordinal() + 1) % Difficulty.values().length));
        button(x, y + 2 * row, half, row - 3, me.classId().equals(EMPTY) ? "Выбрать класс" : "Сменить класс",
                true, me.classId().equals(EMPTY), "Выбрать снаряжение для нового забега", () -> open(Panel.CLASS));
        button(x, y + 3 * row, half, row - 3, me.ready() ? "Снять готовность" : "Я готов",
                !me.classId().equals(EMPTY), !me.ready(), me.classId().equals(EMPTY) ? "Сначала выберите класс" : "",
                () -> send(Verb.READY, NONE, EMPTY, me.ready() ? 0 : 1));
        boolean invited = party.contacts().stream().anyMatch(Contact::invitedMe);
        button(x, y + 4 * row, half, row - 3, invited ? "Есть приглашение" : "Игроки", true,
                invited, "Приглашения и другие игроки в лобби", () -> open(Panel.DIRECTORY));

        boolean grouped = party.players().size() > 1;
        boolean launch = leader() && panel() == Panel.PORTAL;
        int w = grouped || launch ? (span - 38) / 3 : (span - 33) / 2;
        button(left + 14, bottom - 53, w, 20, "В свой мир", true, false, "Вернуть инвентарь и выйти из лобби",
                () -> send(Verb.EXIT));
        if (grouped || launch) button(left + 19 + w, bottom - 53, w, 20, grouped ? "Выйти из группы" : "Закрыть",
                true, false, grouped ? "Остаться в лобби одному" : "Esc", () -> {
                    if (grouped) send(Verb.LEAVE); else onClose();
                });
        if (launch) {
            boolean ready = view.run().phase() == Phase.READY;
            button(left + 24 + 2 * w, bottom - 53, w, 20, "Начать", ready, true,
                    ready ? "Отправиться на первый уровень" : Words.partyHint(me, view.run().phase(), true, panel()),
                    () -> send(Verb.START));
        } else {
            button(left + span - 14 - w, bottom - 53, w, 20, "В лобби", true, true, "Продолжить в цитадели", this::onClose);
        }
    }

    @Override protected void content(GuiGraphics g, int mx, int my, float delta) {
        if (panel() == Panel.NONE) {
            int y = top + (tall - 180) / 2;
            diamond(g, width / 2, y + 52, 16, LINE);
            diamond(g, width / 2, y + 52, 14, INK);
            diamond(g, width / 2, y + 52, 6, GOLD);
            center(g, "Проклятое королевство", y + 80, TEXT);
            center(g, "От 1 до 4 игроков", y + 96, MUTED);
            center(g, "Ваши вещи вернутся при выходе.", y + 113, MUTED);
            status(g, bottom - 21, "Esc  ·  Назад");
            return;
        }
        if (panel() == Panel.DIRECTORY) {
            int total = view.party().contacts().size();
            center(g, "В лобби  ·  " + total + "     " + (page + 1) + " / " + Math.max(1, (total + PAGE - 1) / PAGE), top + 38, MUTED);
            if (total == 0) center(g, "Нет свободных игроков и приглашений.", top + tall / 2 - 6, MUTED);
            status(g, bottom - 21, leader() ? "Выберите игрока для приглашения" : "Приглашать может лидер");
            return;
        }
        var party = view.party();
        int x = left + 16, y = top + 53, area = span / 2 - 24;
        g.drawString(font, "Отряд  " + party.players().size() + "/4", x, top + 40, GOLD, false);
        String goal = view.message().isBlank() ? "Забег" : "Цель · " + view.message();
        g.drawString(font, fit(font, goal, area), left + span / 2 + 6, top + 40, GOLD, false);
        int step = (tall - 117) / 4;
        for (int i = 0; i < 4; i++) {
            int yy = y + i * step;
            g.fill(x, yy, x + area, yy + step - 3, 0x9e161328);
            if (i >= party.players().size()) {
                g.drawString(font, "Свободно", x + 7, yy + (step - 9) / 2, 0xff918aa7, false);
                continue;
            }
            var m = party.players().get(i);
            boolean captain = m.id().equals(party.leaderId());
            int mark = m.connected() ? (m.ready() ? MINT : GOLD) : RED;
            g.fill(x, yy, x + 2, yy + step - 3, mark);
            var role = Words.name(m.classId());
            String state = !m.connected() ? "Нет связи" : m.ready() ? "Готов" : "Ждём";
            g.drawString(font, fit(font, (captain ? "★ " : "") + m.name(), area - 12), x + 6, yy + 3,
                    captain ? GOLD : TEXT, false);
            g.drawString(font, fit(font, role, area - font.width(state) - 16), x + 6, yy + step - 14, MUTED, false);
            g.drawString(font, state, x + area - font.width(state) - 5, yy + step - 14, mark, false);
        }
        status(g, bottom - 21, Words.partyHint(self(), view.run().phase(), leader(), panel()));
    }
}
