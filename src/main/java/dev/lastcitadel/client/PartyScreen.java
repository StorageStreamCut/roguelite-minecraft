package dev.lastcitadel.client;

import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.V3.*;

/** Entry, roster, invitation directory and launch portal use one server party snapshot. */
final class PartyScreen extends CitadelScreen {
    private int page;
    private static final int PAGE = 5;

    PartyScreen(View view) { super(view); }
    @Override protected ResourceLocation background() { return KEEP; }

    @Override protected void build() {
        if (panel() == Panel.NONE) {
            button(100, 558, 470, 72, "Войти в цитадель", true, true, "", () -> send(Verb.ENTER));
            button(100, 650, 470, 60, "Остаться в мире", true, false, "", this::onClose);
        } else if (panel() == Panel.DIRECTORY) directory();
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
            control(80, 246 + i % PAGE * 79, 628, 73, c.id(), name, eligible, hint,
                    () -> send(join ? Verb.JOIN : Verb.INVITE, c.id(), EMPTY, 0)).primary(join);
        }
        if (last > 0) {
            button(80, 714, 64, 58, "<", page > 0, false, "Назад", () -> { page--; refreshControls(); });
            button(152, 714, 64, 58, ">", page < last, false, "Далее", () -> { page++; refreshControls(); });
        }
        button(234, 714, 215, 58, "Обновить", true, false, "Обновить список", () -> send(Verb.SYNC));
        button(464, 714, 244, 58, "К группе", true, true, "", () -> open(Panel.PARTY));
    }

    private void difficulty(int step) {
        int n = Difficulty.values().length;
        send(Verb.DIFFICULTY, NONE, EMPTY, Math.floorMod(view.party().difficulty().ordinal() + step, n));
    }

    private void controls() {
        var me = self();
        var party = view.party();
        boolean invited = party.contacts().stream().anyMatch(Contact::invitedMe);
        button(80, 624, 286, 58, invited ? "Есть приглашение" : "Игроки", true,
                invited, "Приглашения и другие игроки в лобби", () -> open(Panel.DIRECTORY)).badge(Art.GROUP);
        button(384, 624, 307, 58, me.classId().equals(EMPTY) ? "Выбрать класс" : "Сменить класс",
                true, me.classId().equals(EMPTY), "Посмотреть снаряжение и умения", () -> open(Panel.CLASS)).badge(Art.CREST);
        if (leader() && view.options().size() > 1) {
            button(950, 479, 568, 70, Words.name(party.worldId()), true, false, "Сменить мир", () -> {
                var worlds = view.options();
                int current = 0;
                while (current < worlds.size() && !worlds.get(current).id().equals(party.worldId())) current++;
                send(Verb.WORLD, NONE, worlds.get((current + 1) % worlds.size()).id(), 0);
            });
        }
        if (leader()) {
            button(1265, 565, 55, 55, "Предыдущая сложность", true, false, "Предыдущая сложность",
                    () -> difficulty(-1)).caption("‹").plain();
            button(1461, 565, 55, 55, "Следующая сложность", true, false, "Следующая сложность",
                    () -> difficulty(1)).caption("›").plain();
        }
        button(905, 726, 285, 67, me.ready() ? "Снять готовность" : "Я готов",
                !me.classId().equals(EMPTY), !me.ready(), me.classId().equals(EMPTY) ? "Сначала выберите класс" : "",
                () -> send(Verb.READY, NONE, EMPTY, me.ready() ? 0 : 1)).badge(me.ready() ? null : Art.TICK);
        boolean launch = canStart();
        button(1210, 726, 309, 67, "Начать", launch, true,
                launch ? "Отправиться на первый уровень" : launchHint(), () -> send(Verb.START)).caption("Начать забег")
                .badge(launch ? null : Art.LOCK).keycap(launch ? "Enter" : null);
        if (party.players().size() > 1)
            button(1014, 835, 251, 50, "Выйти из группы", true, false, "", () -> send(Verb.LEAVE)).plain();
        button(1300, 835, 218, 50, "В свой мир", true, false, "", () -> send(Verb.EXIT)).plain();
        button(407, 835, 283, 50, "В лобби", true, false, "", this::onClose).plain().caption("Закрыть").keycap("Esc");
    }

    private boolean canStart() {
        return panel() == Panel.PORTAL && leader() && view.run().phase() == Phase.READY;
    }

    @Override protected boolean acceptPreview() {
        if (!canStart()) return false;
        send(Verb.START);
        return true;
    }

    @Override protected void status(V3 ui, String message, int color) {
        if (panel() != Panel.PARTY && panel() != Panel.PORTAL) {
            super.status(ui, message, color);
            return;
        }
        // The right side of the footer contains two real exit buttons.
        ui.g.fill(136, 764, 883, 805, 0xff05090b);
        ui.label(message, 144, 780, 19, 728, color);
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

    @Override protected void content(V3 ui) {
        if (panel() == Panel.NONE) {
            ui.eyebrow("Проклятое королевство", 104, 237, 680);
            ui.title("Последняя цитадель", 99, 314, 75, 720, IVORY);
            ui.rule(87, 382, 595);
            ui.label("От 1 до 4 игроков", 105, 432, 25, 490, PALE);
            ui.label("Ваши вещи вернутся при выходе.", 105, 478, 21, 570, MUTED);
            footer(ui, "Перейти", "Назад", "");
            return;
        }
        var party = view.party();
        if (panel() == Panel.DIRECTORY) {
            ui.header(Art.BANNER, "Последняя цитадель", "Игроки в цитадели");
            int total = party.contacts().size();
            ui.eyebrow("Игроки  ·  " + total, 84, 199, 390);
            ui.right((page + 1) + " / " + Math.max(1, (total + PAGE - 1) / PAGE), 685, 199, 18, 200, IVORY);
            if (total == 0) ui.title("Нет свободных игроков и приглашений", 84, 380, 34, 647, MUTED);
            var incoming = party.contacts().stream().filter(Contact::invitedMe).count();
            footer(ui, "Перейти", "К группе", incoming > 0 ? "Входящие приглашения  ·  " + incoming
                    : !leader() ? "Приглашать может лидер" : party.players().size() == 4 ? "Отряд в полном составе"
                    : !view.options().isEmpty() ? "Ожидаем ответа  ·  " + view.options().size()
                    : total == 0 ? "Список обновится автоматически" : "Выберите игрока для приглашения");
            return;
        }

        ui.header(Art.BANNER, "Последняя цитадель", "Сбор группы");
        int count = party.players().size();
        long ready = party.players().stream().filter(m -> m.ready() && m.connected()).count();
        ui.eyebrow("Состав  ·  " + count + " / 4", 84, 194, 320);
        ui.right("ГОТОВЫ  ·  " + ready + " / " + count, 680, 194, 18, 290, IVORY);
        for (int i = 0; i < 4; i++) {
            int y = 221 + i * 95;
            ui.rule(61, y, 663);
            if (i >= count) {
                ui.diamond(128, y + 48, 9, LINE);
                ui.label("Свободное место", 187, y + 48, 19, 278, DIM);
                continue;
            }
            var m = party.players().get(i);
            boolean captain = m.id().equals(party.leaderId());
            boolean mine = m.id().equals(self().id());
            if (mine) ui.wash(58, y + 2, 650, 91);
            ui.art(Art.GLOW, 128, y + 48, 107);
            if (m.classId().equals(EMPTY)) ui.art(Art.ROSE, 128, y + 48, 65);
            else ui.portrait(m.classId(), 87, y + 13, 83, 92);
            ui.art(Art.BRASS, 128, y + 48, 101);
            ui.title(m.name(), 186, y + 34, 34, 254, IVORY);
            int afterName = 202 + Math.min(254, ui.titleWidth(m.name(), 34));
            if (captain) ui.art(Art.CROWN, afterName + 12, y + 36, 31);
            if (mine) ui.label("Вы", afterName + (captain ? 38 : 0), y + 35, 18, 42, GOLD);
            ui.art(crest(m.classId()), 196, y + 69, 26);
            ui.label(Words.name(m.classId()), 219, y + 69, 18, 270, MUTED);
            String state = !m.connected() ? "Нет связи" : m.ready() ? "Готов" : "Не готов";
            ui.art(!m.connected() ? Art.WARNING : m.ready() ? Art.TICK : Art.SAND,
                    663 - ui.labelWidth(state, 19), y + 48, 24);
            ui.right(state, 680, y + 48, 19, 132, !m.connected() ? RED : m.ready() ? GREEN : GOLD);
        }
        ui.rule(62, 601, 670);
        ui.right("МИР ЗАБЕГА", 1517, 471, 18, 330, GOLD);
        if (!leader() || view.options().size() <= 1)
            ui.heading(Words.name(party.worldId()), 1254, 519, 53, 555, IVORY);
        ui.rule(874, 560, 679);
        ui.label("Сложность", 937, 593, 22, 305, IVORY);
        ui.wash(1250, 568, 281, 49);
        ui.center(Words.difficulty(party.difficulty()), 1391, 593, 21, 145, PALE);
        String captain = party.players().stream().filter(m -> m.id().equals(party.leaderId()))
                .map(Member::name).findFirst().orElse("лидер");
        ui.right(leader() ? "Смена сложности сбросит готовность всех игроков." : "Сложность выбирает лидер  ·  " + captain,
                1516, 641, 18, 630, MUTED);
        if (!view.message().isBlank()) ui.right("Цель  ·  " + view.message(), 1516, 677, 18, 625, GOLD);
        ui.rule(0, 697, 1600);
        ui.art(ready == count ? Art.BANNER : Art.GLASS, 103, 758, 49);
        ui.title(ready == count ? "Все готовы" : "Ждём готовности", 143, 746, 34, 640, IVORY);
        ui.label(launchHint(), 144, 780, 19, 728, MUTED);
        ui.rule(0, 822, 1600);
        ui.key("Tab", 80, 861, 46);
        ui.label("Перейти", 139, 861, 18, 216, IVORY);
    }
}
