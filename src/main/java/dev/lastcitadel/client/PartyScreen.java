package dev.lastcitadel.client;

import dev.lastcitadel.client.classselect.WeaponPreview;
import dev.lastcitadel.gameplay.Hero;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** Entry, roster, invitation directory and launch portal use one server party snapshot. */
final class PartyScreen extends CitadelScreen {
    private int page;
    private static final int PAGE = 5;

    PartyScreen(View view) { super(view); }

    @Override protected int panelWidth() { return panel() == Panel.NONE ? 248 : super.panelWidth(); }
    @Override protected int panelHeight() { return panel() == Panel.NONE ? 102 : super.panelHeight(); }

    @Override protected void build() {
        if (panel() == Panel.NONE) {
            button(9, 60, 113, 20, "Войти в цитадель", true, true, "", () -> send(Verb.ENTER));
            button(126, 60, 113, 20, "Остаться в мире", true, false, "", this::onClose);
            return;
        }
        groupTabs();
        if (panel() == Panel.DIRECTORY) directory();
        else controls();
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
            control(8, 41 + i % PAGE * 19, 308, 17, c.id(), name, eligible, hint,
                    () -> send(join ? Verb.JOIN : Verb.INVITE, c.id(), EMPTY, 0)).primary(join);
        }
        if (last > 0) {
            button(8, 138, 25, 19, "<", page > 0, false, "Назад", () -> { page--; refreshControls(); });
            button(77, 138, 25, 19, ">", page < last, false, "Далее", () -> { page++; refreshControls(); });
        }
        button(110, 138, 99, 19, "Обновить", true, false, "Обновить список", () -> send(Verb.SYNC));
        button(213, 138, 103, 19, "Назад", true, false, "К группе", this::onClose);
    }

    private void difficulty(int step) {
        int n = Difficulty.values().length;
        send(Verb.DIFFICULTY, NONE, EMPTY, Math.floorMod(view.party().difficulty().ordinal() + step, n));
    }

    private void controls() {
        var me = self();
        var party = view.party();
        if (leader() && view.options().size() > 1) {
            button(172, 25, 144, 16, Words.name(party.worldId()), true, false, "Сменить мир", () -> {
                var worlds = view.options();
                int current = 0;
                while (current < worlds.size() && !worlds.get(current).id().equals(party.worldId())) current++;
                send(Verb.WORLD, NONE, worlds.get((current + 1) % worlds.size()).id(), 0);
            });
        }
        if (leader()) {
            String hint = "Смена сложности сбросит готовность всей группы";
            button(172, 45, 22, 17, "Предыдущая сложность", true, false, hint,
                    () -> difficulty(-1)).caption("<");
            button(294, 45, 22, 17, "Следующая сложность", true, false, hint,
                    () -> difficulty(1)).caption(">");
        }
        boolean chosen = !me.classId().equals(EMPTY);
        button(172, 112, 144, 19, me.ready() ? "Снять готовность" : "Я готов",
                chosen, !me.ready(), chosen ? "" : "Сначала выберите класс",
                () -> send(Verb.READY, NONE, EMPTY, me.ready() ? 0 : 1));
        button(8, 138, 85, 19, "В свой мир", true, false, "Покинуть цитадель и вернуть свои вещи",
                () -> send(Verb.EXIT)).plain();
        if (party.players().size() > 1)
            button(96, 138, 110, 19, "Выйти из группы", true, false, "", () -> send(Verb.LEAVE)).plain();
        if (panel() == Panel.PORTAL) {
            button(209, 138, 107, 19, "Начать", canStart(), true, canStart() ? "Войти в первый зал" : launchHint(),
                    () -> send(Verb.START)).caption("Начать забег");
        } else {
            button(209, 138, 107, 19, "В лобби", true, false, "", this::onClose).caption("Закрыть");
        }
    }

    private boolean canStart() {
        return panel() == Panel.PORTAL && leader() && view.run().phase() == Phase.READY;
    }

    @Override protected boolean acceptPreview() {
        if (!canStart()) return false;
        send(Verb.START);
        return true;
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
        if (panel() == Panel.NONE) {
            ui.header(title.getString());
            ui.label("Проклятое королевство  ·  1–4 игрока", 10, 32, 228, ui.theme.key);
            ui.label("Ваши вещи вернутся при выходе.", 10, 45, 228, ui.theme.label);
            return;
        }
        var party = view.party();
        int count = party.players().size();
        if (panel() == Panel.DIRECTORY) {
            int total = party.contacts().size();
            ui.label("Игроки в цитадели  ·  " + total, 10, 32, 217, ui.theme.key);
            if (total > PAGE) ui.center((page + 1) + "/" + Math.ceilDiv(total, PAGE), 55, 147, 42, ui.theme.paper);
            if (total == 0) ui.center("Нет свободных игроков и приглашений", 162, 85, 304, ui.theme.label);
            footer(!leader() ? "Приглашать может лидер" : count == 4 ? "Группа в полном составе"
                    : total == 0 ? "Список обновится автоматически" : "Tab  ·  Выбор     Esc  ·  К группе");
            return;
        }

        long ready = party.players().stream().filter(m -> m.ready() && m.connected()).count();
        ui.label("Состав " + count + "/4", 10, 33, 75, ui.theme.key);
        ui.right("Готовы " + ready + "/" + count, 159, 33, 73, ui.theme.label);
        for (int i = 0; i < 4; i++) {
            int y = 52 + i * 22;
            if (i >= count) {
                ui.label("–", 15, y, 10, ui.theme.subtle);
                ui.label("Свободное место", 31, y, 120, ui.theme.subtle);
                continue;
            }
            var m = party.players().get(i);
            boolean captain = m.id().equals(party.leaderId());
            ui.art(captain ? Art.CROWN : crest(m.classId()), 18, y, 16);
            ui.label(m.name(), 31, y - 5, 129, m.id().equals(self().id()) ? ui.theme.highlight : ui.theme.paper);
            ui.label(Words.name(m.classId()), 31, y + 5, 71, ui.theme.label);
            String state = !m.connected() ? "Нет связи" : m.ready() ? "Готов" : "Не готов";
            ui.right(state, 159, y + 5, 56, !m.connected() ? UiTheme.DANGER : m.ready() ? UiTheme.SUCCESS : ui.theme.key);
        }
        if (!leader() || view.options().size() <= 1)
            ui.center(Words.name(party.worldId()), 244, 33, 144, ui.theme.key);
        ui.center(Words.difficulty(party.difficulty()), 244, 53, 96, ui.theme.paper);
        Hero hero = Hero.find(self().classId());
        if (hero == null) ui.center("Выберите класс", 244, 80, 144, ui.theme.label);
        else {
            WeaponPreview.kit(ui, hero, 204, 80, 30);
            ui.label(hero.title, 235, 80, 80, ui.theme.paper);
        }
        if (!view.message().isBlank()) ui.center(view.message(), 244, 102, 144, ui.theme.key);
        else if (!leader()) ui.center("Сложность у лидера", 244, 102, 144, ui.theme.label);
        footer(launchHint());
    }
}
