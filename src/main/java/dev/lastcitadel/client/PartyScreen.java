package dev.lastcitadel.client;

import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** Entry, roster and invitations. The live player on the right is a local inspection target. */
final class PartyScreen extends CitadelScreen {
    private static final int PAGE = 5;
    private int page;

    PartyScreen(View view) { super(view); }

    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }
    @Override protected int centre() { return 457; }

    @Override protected void build() {
        if (panel() == Panel.NONE) {
            button(36, 212, 153, 26, "Войти в цитадель", true, true, "", () -> send(Verb.ENTER));
            button(194, 212, 123, 26, "Остаться в мире", true, false, "", this::onClose);
        } else {
            groupTabs();
            if (panel() == Panel.DIRECTORY) directory();
            else controls();
        }
        rotateModel(349, 43, 216, 245);
    }

    private void directory() {
        var contacts = view.party().contacts();
        int last = Math.max(0, (contacts.size() - 1) / PAGE);
        page = Math.min(page, last);
        for (int i = page * PAGE; i < Math.min(contacts.size(), (page + 1) * PAGE); i++) {
            var c = contacts.get(i);
            boolean join = c.invitedMe();
            boolean sent = !join && view.options().stream().anyMatch(o -> o.target().equals(c.id()));
            boolean eligible = join ? view.party().players().size() == 1
                    : !sent && leader() && view.party().players().size() < 4;
            String name = (join ? "Принять · " : sent ? "Приглашён · " : "Пригласить · ") + c.name();
            String hint = join ? eligible ? "Присоединиться к группе " + c.name() : "Сначала выйдите из своей группы"
                    : sent ? "Ждём ответа от " + c.name() : !leader() ? "Приглашать может лидер"
                    : !eligible ? "В отряде уже четыре игрока" : "Пригласить игрока " + c.name();
            control(27, 98 + i % PAGE * 35, 285, 30, c.id(), name, eligible, hint,
                    () -> send(join ? Verb.JOIN : Verb.INVITE, c.id(), EMPTY, 0)).custom();
        }
        if (last > 0) {
            button(26, 294, 26, 22, "<", page > 0, false, "Назад", () -> { page--; refreshControls(); });
            button(96, 294, 26, 22, ">", page < last, false, "Далее", () -> { page++; refreshControls(); });
        }
        button(132, 294, 92, 22, "Обновить", true, false, "Обновить список", () -> send(Verb.SYNC));
        button(230, 294, 82, 22, "Назад", true, false, "К группе", this::onClose);
    }

    private void difficulty(int step) {
        int n = Difficulty.values().length;
        send(Verb.DIFFICULTY, NONE, EMPTY, Math.floorMod(view.party().difficulty().ordinal() + step, n));
    }

    private void controls() {
        var me = self();
        var party = view.party();
        if (leader() && view.options().size() > 1) {
            button(25, 228, 144, 21, Words.name(party.worldId()), true, false, "Сменить мир", () -> {
                var worlds = view.options();
                int current = 0;
                while (current < worlds.size() && !worlds.get(current).id().equals(party.worldId())) current++;
                send(Verb.WORLD, NONE, worlds.get((current + 1) % worlds.size()).id(), 0);
            });
        }
        if (leader()) {
            String hint = "Смена сложности сбросит готовность всей группы";
            button(178, 228, 22, 21, "Предыдущая сложность", true, false, hint,
                    () -> difficulty(-1)).caption("<");
            button(288, 228, 22, 21, "Следующая сложность", true, false, hint,
                    () -> difficulty(1)).caption(">");
        }
        boolean chosen = !me.classId().equals(EMPTY);
        button(25, 266, 144, 24, me.ready() ? "Снять готовность" : "Я готов",
                chosen, !me.ready(), chosen ? "" : "Сначала выберите класс",
                () -> send(Verb.READY, NONE, EMPTY, me.ready() ? 0 : 1));
        button(177, 266, 134, 24, "В лобби", true, false, "", this::onClose).caption("Закрыть");
        button(25, 302, 100, 19, "В свой мир", true, false, "Покинуть цитадель и вернуть свои вещи",
                () -> send(Verb.EXIT)).plain();
        if (party.players().size() > 1)
            button(177, 302, 134, 19, "Выйти из группы", true, false, "", () -> send(Verb.LEAVE)).plain();
    }

    private String launchHint() {
        var me = self();
        if (me.ready() && view.run().phase() != Phase.READY) {
            for (var member : view.party().players()) {
                if (!member.connected()) return "Нет связи с " + member.name();
                if (member.classId().equals(EMPTY)) return member.name() + " выбирает класс";
                if (!member.ready()) return member.name() + " ещё не готов";
            }
        }
        return Words.partyHint(me, view.run().phase(), leader(), panel());
    }

    @Override public void onClose() {
        if (panel() == Panel.DIRECTORY) open(Panel.PARTY);
        else super.onClose();
    }

    @Override protected void content(CitadelUi ui) {
        PlayerPreview.draw(ui, centre(), 270, previewAngle);
        ui.center(minecraft.player == null ? "" : minecraft.player.getGameProfile().getName(),
                centre(), 298, 230, ui.theme.paper);
        if (panel() == Panel.NONE) {
            ui.subheading("Проклятое королевство   /   1–4 игрока", 37, 100, 285);
            ui.title(title.getString(), 36, 131, 295);
            ui.label("Соберите группу и выберите класс в цитадели.", 37, 166, 285, ui.theme.paper);
            ui.label("Ваши вещи вернутся при выходе.", 37, 182, 285, ui.theme.label);
            footer("Мышь   Повернуть персонажа       Esc   Остаться в мире");
            return;
        }
        var party = view.party();
        int count = party.players().size();
        if (panel() == Panel.DIRECTORY) {
            int total = party.contacts().size();
            ui.title("Игроки", 26, 61, 190);
            ui.section("В цитадели   " + total, 27, 84, 280);
            if (total > PAGE) ui.center((page + 1) + "/" + Math.ceilDiv(total, PAGE), 74, 305, 42, ui.theme.paper);
            if (total == 0) {
                ui.art(Art.GROUP, 55, 180, 39);
                ui.label("Нет свободных игроков и приглашений", 92, 180, 224, ui.theme.label);
            }
            for (int i = page * PAGE; i < Math.min(total, (page + 1) * PAGE); i++) {
                var c = party.contacts().get(i);
                int y = 113 + i % PAGE * 35;
                boolean sent = view.options().stream().anyMatch(o -> o.target().equals(c.id()));
                boolean hot = c.id().equals(pointedKey());
                ui.row(27, y - 15, 285, 30, c.invitedMe(), hot);
                ui.art(c.invitedMe() ? Art.BANNER : Art.GROUP, 44, y, 19);
                ui.label(c.name(), 64, y, 137, ui.theme.paper);
                ui.right(c.invitedMe() ? "Принять" : sent ? "Приглашён" : "Пригласить", 301, y, 94,
                        c.invitedMe() ? UiTheme.SUCCESS : sent ? ui.theme.subtle : ui.theme.key);
            }
            footer(!leader() ? "Приглашать может лидер" : count == 4 ? "Группа в полном составе"
                    : total == 0 ? "Список обновится автоматически" : "Tab   Выбор     Esc   К группе");
            return;
        }
        ui.title("Отряд", 26, 60, 120);
        long ready = party.players().stream().filter(m -> m.ready() && m.connected()).count();
        ui.right("Готовы  " + ready + " / " + count, 309, 61, 120, ui.theme.key);
        for (int i = 0; i < 4; i++) {
            int y = 94 + i * 30;
            if (i >= count) {
                MenuSurface.diamond(ui, 42, y, 2, ui.theme.steel);
                ui.label("Свободное место", 62, y, 160, ui.theme.subtle);
                continue;
            }
            var m = party.players().get(i);
            boolean captain = m.id().equals(party.leaderId());
            ui.art(crest(m.classId()), 42, y, 25);
            ui.label(m.name(), 62, y - 6, 125, m.id().equals(self().id()) ? ui.theme.highlight : ui.theme.paper);
            ui.label(Words.name(m.classId()) + (captain ? "   ·   Лидер" : ""), 62, y + 6, 158, ui.theme.label);
            if (captain) ui.art(Art.CROWN, 68 + Math.min(ui.measure(m.name()), 125) + 4, y - 6, 13);
            String state = !m.connected() ? "Нет связи" : m.ready() ? "Готов" : "Не готов";
            ui.right(state, 309, y, 82, !m.connected() ? UiTheme.DANGER : m.ready() ? UiTheme.SUCCESS : ui.theme.key);
        }
        ui.section("Мир", 27, 216, 140);
        ui.section("Сложность", 178, 216, 130);
        if (!leader() || view.options().size() <= 1)
            ui.label(Words.name(party.worldId()), 27, 239, 141, ui.theme.paper);
        ui.center(Words.difficulty(party.difficulty()), 244, 239, 80, ui.theme.paper);
        if (!view.message().isBlank()) ui.center(view.message(), centre(), 316, 258, ui.theme.key);
        else if (!leader()) ui.center("Сложность выбирает лидер", centre(), 316, 215, ui.theme.label);
        footer(launchHint());
    }
}
