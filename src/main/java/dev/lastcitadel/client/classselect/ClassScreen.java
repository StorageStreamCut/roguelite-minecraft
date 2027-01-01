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

/** Class tab. The preview stays local until a validated SELECT_CLASS returns us to the roster. */
public final class ClassScreen extends CitadelScreen {
    private static final List<Hero> ORDER = List.of(Hero.WARRIOR, Hero.RANGER, Hero.MAGE, Hero.PRIEST);
    private Hero preview;
    private Action confirm;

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
            control(7, 28 + i * 27, 96, 25, h, h.title, true,
                    enabled(h) ? "" : "Этот класс сейчас недоступен", () -> select(h)).custom();
        }
        rotateModel(110, 26, 67, 38);
        button(7, 138, 96, 19, "Назад", true, false, "К группе", this::onClose);
        confirm = button(110, 138, 206, 19, "Подтвердить", enabled(preview), true, "",
                this::acceptPreview);
        select(preview);
    }

    private void select(Hero h) {
        if (preview != h) previewAngle = 0;
        preview = h;
        confirm.active = enabled(h);
        confirm.caption(confirm.active ? "Выбрать  ·  " + h.title : "Недоступно");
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

    @Override protected void content(CitadelUi ui) {
        for (int i = 0; i < ORDER.size(); i++) {
            var h = ORDER.get(i);
            int y = 28 + i * 27;
            boolean selected = h == preview;
            ui.row(7, y, 96, 25, selected, h == pointedKey());
            WeaponPreview.kit(ui, h, 25, y + 12, 19);
            ui.label(h.title, 44, y + 12, 56, !enabled(h) ? ui.theme.subtle : selected ? ui.theme.key : ui.theme.paper);
        }
        var h = preview;
        WeaponPreview.kit(ui, h, 144, 45, 37, previewAngle);
        String style = switch (h) {
            case WARRIOR -> "Ближний бой";
            case RANGER -> "Дальний бой";
            case MAGE -> "Контроль";
            case PRIEST -> "Поддержка";
        };
        ui.label(style, 180, 39, 136, ui.theme.key);
        ui.label(h.gear, 180, 52, 136, ui.theme.paper);
        for (int i = 0; i < 3; i++) {
            int y = 71 + i * 23;
            String name = i == 0 ? h.first : i == 1 ? h.second : h.passive;
            String effect = i == 0 ? h.attack : i == 1 ? h.support : h.trait;
            ui.art(MenuArt.skill(h, i), 117, y, 13);
            String key = "Пассивно";
            if (i < 2) {
                int ticks = h.baseCooldown(i);
                String cooldown = ticks % 20 == 0 ? String.valueOf(ticks / 20) : Float.toString(ticks / 20f).replace('.', ',');
                key = CombatHud.abilityKey(i) + " · " + cooldown + " с";
            }
            ui.label(name, 128, y, 102, ui.theme.paper);
            ui.right(key, 315, y, 84, ui.theme.key);
            ui.label(effect, 111, y + 10, 205, ui.theme.label);
        }
        footer(self().ready() ? "Выбор класса сбросит готовность" : "← →  Класс     Enter  Выбрать     Esc  К группе");
    }
}
