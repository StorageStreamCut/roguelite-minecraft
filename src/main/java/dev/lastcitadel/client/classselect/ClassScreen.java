package dev.lastcitadel.client.classselect;

import dev.lastcitadel.client.CitadelScreen;
import dev.lastcitadel.client.CitadelUi;
import dev.lastcitadel.client.MenuArt;
import dev.lastcitadel.client.MenuSurface;
import net.minecraft.Util;
import dev.lastcitadel.client.combat.CombatHud;
import dev.lastcitadel.gameplay.Hero;
import java.util.List;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

/** Class tab. The preview stays local until a validated SELECT_CLASS returns us to the roster. */
public final class ClassScreen extends CitadelScreen {
    private static final List<Hero> ORDER = List.of(Hero.WARRIOR, Hero.RANGER, Hero.MAGE, Hero.PRIEST);
    private Hero preview;
    private Action confirm, exchange;
    private boolean dagger;
    private long swappedAt = -5000;

    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }
    @Override protected int centre() { return 290; }


    public ClassScreen(View view) { super(view); }

    private boolean enabled(Hero hero) {
        return view.run().phase().lobby() && view.options().stream().anyMatch(o -> o.enabled() && o.id().equals(hero.key));
    }

    @Override protected void build() {
        groupTabs();
        if (preview == null) preview = Hero.find(self().classId());
        if (preview == null) preview = ORDER.stream().filter(this::enabled).findFirst().orElse(Hero.WARRIOR);
        for (int i = 0; i < ORDER.size(); i++) {
            var h = ORDER.get(i);
            control(27, 99 + i * 43, 149, 36, h, h.title, true,
                    enabled(h) ? "" : "Этот класс сейчас недоступен", () -> select(h)).custom();
        }
        rotateModel(180, 39, 222, 245);
        button(27, 295, 119, 23, "Назад", true, false, "К группе", this::onClose);
        exchange = button(212, 295, 156, 23, "Сменить оружие", true, false,
                "Осмотреть оба оружия Следопыта", this::swap);
        confirm = button(420, 294, 187, 25, "Подтвердить", enabled(preview), true, "",
                this::acceptPreview);
        select(preview);
    }

    private void select(Hero h) {
        if (preview != h) {
            previewAngle = 0;
            dagger = false;
            swappedAt = -5000;
        }
        exchange.active = exchange.visible = h == Hero.RANGER;
        exchange.caption(dagger ? "Взять лук" : "Взять кинжал");
        preview = h;
        confirm.active = enabled(h);
        confirm.caption(confirm.active ? "Выбрать  ·  " + h.title : "Недоступно");
    }

    private void swap() {
        if (Util.getMillis() - swappedAt < 1180) return;
        dagger = !dagger;
        swappedAt = Util.getMillis();
        exchange.caption(dagger ? "Взять лук" : "Взять кинжал");
    }

    @Override protected void inspect(Object key) {
        if (key instanceof Hero h) select(h);
    }

    @Override public void onClose() { open(Panel.PARTY); }

    @Override protected boolean acceptPreview() {
        if (enabled(preview)) send(Verb.SELECT_CLASS, NONE, preview.key, 0);
        return true;
    }

    @Override protected boolean navigate(int key) {
        if (key == GLFW.GLFW_KEY_LEFT || key == GLFW.GLFW_KEY_RIGHT
                || key == GLFW.GLFW_KEY_UP || key == GLFW.GLFW_KEY_DOWN) {
            int move = key == GLFW.GLFW_KEY_LEFT || key == GLFW.GLFW_KEY_UP ? -1 : 1;
            focus(ORDER.get(Math.floorMod(ORDER.indexOf(preview) + move, ORDER.size())));
            return true;
        }
        if ((key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER)
                && getFocused() instanceof Action a && a.focusKey() instanceof Hero) return acceptPreview();
        return false;
    }

    private static String role(Hero hero) {
        return switch (hero) {
            case WARRIOR -> "Передовая";
            case RANGER -> "Манёвренность";
            case MAGE -> "Контроль";
            case PRIEST -> "Поддержка";
        };
    }

    private static String description(Hero hero) {
        return switch (hero) {
            case WARRIOR -> "Принимает удары на щит и прорывает строй врагов.";
            case RANGER -> "Держит дистанцию с луком. Вблизи переходит на кинжал.";
            case MAGE -> "Замедляет натиск врагов и бьёт по скоплениям целей.";
            case PRIEST -> "Исцеляет отряд и направляет свет парящей книги на врагов.";
        };
    }

    @Override protected void content(CitadelUi ui) {
        ui.title("Выбор класса", 27, 68, 171);
        for (int i = 0; i < ORDER.size(); i++) {
            var h = ORDER.get(i);
            int y = 99 + i * 43;
            boolean selected = h == preview;
            ui.row(27, y, 149, 36, selected, h == pointedKey());
            ui.art(CitadelUi.crest(h.key), 49, y + 18, 27);
            ui.scaled(h.title, 70, y + 12, 98, !enabled(h) ? ui.theme.subtle
                    : selected ? ui.theme.key : ui.theme.paper, 1.35f);
            ui.label(role(h), 70, y + 26, 105, ui.theme.subtle);
        }
        var h = preview;
        int tint = CombatHud.tint(h);
        MenuSurface.dais(ui, centre(), 269, 89, tint);
        WeaponPreview.character(ui, h, centre(), 267, h == Hero.MAGE ? 87 : 95,
                previewAngle + (h == Hero.PRIEST ? 17 : h == Hero.WARRIOR ? 24 : -18), dagger, Util.getMillis() - swappedAt);
        ui.subheading(h == Hero.PRIEST ? "Парящая книга" : h.gear, 420, 55, 190);
        ui.title(h.title, 420, 78, 186);
        ui.lines(ui.wrap(description(h), 190), 420, 101, false, ui.theme.label);
        for (int i = 0; i < 3; i++) {
            int y = 147 + i * 48;
            String name = i == 0 ? h.first : i == 1 ? h.second : h.passive;
            String effect = i == 0 ? h.attack : i == 1 ? h.support : h.trait;
            ui.art(MenuArt.skill(h, i), 433, y + 8, 24);
            String key = "Пассивно";
            if (i < 2) {
                int ticks = h.baseCooldown(i);
                String cooldown = ticks % 20 == 0 ? String.valueOf(ticks / 20) : Float.toString(ticks / 20f).replace('.', ',');
                key = CombatHud.abilityKey(i) + " · " + cooldown + " с";
            }
            ui.label(name, 453, y, 89, ui.theme.paper);
            ui.right(key, 610, y, 64, ui.theme.key);
            ui.lines(ui.wrap(effect, 156), 453, y + 13, false, ui.theme.label);
        }
        footer(self().ready() ? "Выбор класса сбросит готовность" : "← →  Класс     Мышь  Повернуть     Enter  Выбрать     Esc  К группе");
    }
}
