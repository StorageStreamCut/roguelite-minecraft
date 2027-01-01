package dev.lastcitadel.client.classselect;

import dev.lastcitadel.client.CitadelScreen;
import dev.lastcitadel.client.CitadelUi;
import dev.lastcitadel.client.MenuArt;
import dev.lastcitadel.client.UiTheme;
import dev.lastcitadel.client.combat.CombatHud;
import dev.lastcitadel.gameplay.Hero;
import java.util.List;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** Only the acknowledged SELECT_CLASS request changes the class. Browsing is entirely local. */
public final class ClassScreen extends CitadelScreen {
    private static final List<Hero> ORDER = List.of(Hero.WARRIOR, Hero.RANGER, Hero.MAGE, Hero.PRIEST);
    private enum Browse { BACK, NEXT }
    private static int center(int i) { return 843 + i * 173; }
    private Hero preview;
    private Action confirm;

    public ClassScreen(View view) { super(view); }

    private boolean enabled(Hero hero) {
        return view.run().phase().lobby() && view.options().stream().anyMatch(o -> o.enabled() && o.id().equals(hero.key));
    }

    private static String style(Hero hero) {
        return switch (hero) {
            case WARRIOR -> "Ближний бой";
            case RANGER -> "Дальний бой";
            case MAGE -> "Контроль";
            case PRIEST -> "Поддержка";
        };
    }

    @Override protected Scene background() { return Scene.CLIFF; }

    @Override protected void build() {
        if (preview == null && minecraft.player != null) preview = Hero.find(self().classId());
        if (preview == null) preview = ORDER.stream().filter(this::enabled).findFirst().orElse(Hero.WARRIOR);
        for (int i = 0; i < ORDER.size(); i++) {
            var h = ORDER.get(i);
            control(center(i) - 81, 741, 162, 123, h, h.title, true,
                    enabled(h) ? "" : "Этот класс сейчас недоступен", () -> select(h)).custom();
        }
        control(94, 795, 41, 58, Browse.BACK, "Предыдущий класс", true, "",
                () -> cycle(-1)).custom();
        control(135, 795, 196, 58, Browse.NEXT, "Следующий класс", true, "",
                () -> cycle(1)).custom();
        confirm = button(338, 795, 202, 58, "Подтвердить", enabled(preview), true, "",
                this::acceptPreview).caption("Выбрать").keycap("Enter");
        button(541, 795, 188, 58, "К группе", true, false, "", this::onClose).keycap("Esc").plain();
    }

    private void cycle(int move) {
        select(ORDER.get(Math.floorMod(ORDER.indexOf(preview) + move, ORDER.size())));
    }

    private void select(Hero h) {
        preview = h;
        confirm.active = enabled(h);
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
        if (key == GLFW.GLFW_KEY_LEFT || key == GLFW.GLFW_KEY_RIGHT) {
            int move = key == GLFW.GLFW_KEY_LEFT ? -1 : 1;
            cycle(move);
            focus(preview);
            return true;
        }
        if ((key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER)
                && getFocused() instanceof Action a && a.focusKey() instanceof Hero) return acceptPreview();
        return false;
    }

    @Override protected void status(CitadelUi ui, String message, int color) {
        ui.label(message, 105, 756, 19, 610, color);
    }

    @Override protected void content(CitadelUi ui) {
        var h = preview;
        WeaponPreview.of(h).draw(ui);
        ui.eyebrow("Выбор класса", 105, 73, 505);
        ui.art(crest(h.key), 143, 207, 89);
        ui.title(h.title, 209, 185, 90, 532, ui.theme.paper);
        ui.label(enabled(h) ? style(h) : "Недоступен", 211, 257, 23, 469,
                enabled(h) ? ui.theme.label : UiTheme.DANGER);
        for (int i = 0; i < 3; i++) {
            int y = 347 + i * 96;
            String name = i == 0 ? h.first : i == 1 ? h.second : h.passive;
            String effect = i == 0 ? h.attack : i == 1 ? h.support : h.trait;
            ui.art(MenuArt.skill(h, i), 129, y + 16, 55);
            ui.title(name, 178, y, 35, 348, ui.theme.paper);
            int after = 194 + Math.min(348, ui.titleWidth(name, 35));
            if (i < 2) {
                String key = CombatHud.abilityKey(i);
                int ticks = h.baseCooldown(i);
                String cooldown = ticks % 20 == 0 ? String.valueOf(ticks / 20) : Float.toString(ticks / 20f).replace('.', ',');
                ui.label(key, after, y + 3, 18, 110, ui.theme.key);
                ui.label("·  " + cooldown + " с", after + Math.min(110, ui.labelWidth(key, 18)) + 11,
                        y + 3, 18, 97, ui.theme.subtle);
            } else ui.label("Пассивная", after, y + 3, 18, 148, ui.theme.subtle);
            ui.label(effect, 178, y + 38, 20, 530, ui.theme.label);
        }
        ui.eyebrow("Стартовое снаряжение", 105, 664, 550);
        ui.title(h.gear, 104, 702, 36, 640, ui.theme.paper);
        ui.art(Art.LEFT, 118, 824, 29, pointedKey() == Browse.BACK ? 1f : .8f);
        ui.art(Art.RIGHT, 150, 824, 29, pointedKey() == Browse.NEXT ? 1f : .8f);
        ui.label("Сменить класс", 177, 824, 19, 151,
                pointedKey() instanceof Browse ? ui.theme.highlight : ui.theme.label);
        for (int i = 0; i < ORDER.size(); i++) {
            var candidate = ORDER.get(i);
            boolean selected = candidate == preview, hot = candidate == pointedKey();
            int size = candidate == Hero.PRIEST ? 65 : 81;
            ui.art(WeaponPreview.of(candidate).mark, center(i), 779, selected ? size : size - 7,
                    selected ? 1f : hot ? .86f : enabled(candidate) ? .56f : .28f);
            ui.heading(candidate.title, center(i), 839, selected ? 32 : 29, 162,
                    selected ? ui.theme.highlight : hot ? ui.theme.paper : ui.theme.subtle);
        }
    }
}
