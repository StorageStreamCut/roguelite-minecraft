package dev.lastcitadel.client.classselect;

import dev.lastcitadel.client.CitadelScreen;
import dev.lastcitadel.client.V3;
import dev.lastcitadel.client.combat.CombatHud;
import dev.lastcitadel.gameplay.Hero;
import java.util.List;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.V3.*;

/** The four C-R04 renders are only previews. No inventory or local class is changed here. */
public final class ClassScreen extends CitadelScreen {
    private static final List<Hero> ORDER = List.of(Hero.WARRIOR, Hero.RANGER, Hero.MAGE, Hero.PRIEST);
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

    @Override protected void build() {
        if (preview == null && minecraft.player != null) preview = Hero.find(self().classId());
        if (preview == null) preview = ORDER.stream().filter(this::enabled).findFirst().orElse(Hero.WARRIOR);
        for (int i = 0; i < ORDER.size(); i++) {
            var h = ORDER.get(i);
            control(82 + i * 367, 154, 335, 371, h, h.title, true,
                    enabled(h) ? "" : "Этот класс сейчас недоступен", () -> select(h)).custom();
        }
        confirm = button(1165, 725, 353, 70, "Подтвердить", enabled(preview), true, "",
                this::acceptPreview).caption("Выбрать класс").keycap("Enter");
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
            focus(ORDER.get(Math.floorMod(ORDER.indexOf(preview) + move, ORDER.size())));
            return true;
        }
        if (key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) return acceptPreview();
        return false;
    }

    @Override protected void content(V3 ui) {
        ui.banner("Казармы  ·  Последняя цитадель", "Выбор класса");
        for (int i = 0; i < ORDER.size(); i++) {
            var h = ORDER.get(i);
            int x = 82 + i * 367;
            boolean selected = h == preview;
            if (selected) ui.art(Art.GLOW, x + 168, 378, 601);
            int shade = switch (h) {
                case WARRIOR -> 0xff471e17;
                case RANGER -> 0xff283a29;
                case MAGE -> 0xff27223e;
                case PRIEST -> 0xff50402b;
            };
            ui.g.fillGradient(x, 154, x + 335, 525, shade, 0xff05080a);
            ui.art(Art.ROSE, x + 167, 312, 262);
            ui.g.fill(x, 154, x + 335, 525, 0xbb090b0f);
            ui.art(Art.GLOW, x + 168, 296, selected ? 405 : 320);
            ui.portrait(h.key, x, 154, 335, 371);
            ui.g.fillGradient(x, 408, x + 335, 525, 0x0006070a, selected ? 0xf13b2813 : 0xf6030607);
            ui.border(x, 154, 335, 371, selected ? PALE : LINE);
            if (!selected && pointedKey() == h) ui.border(x, 154, 335, 371, GOLD);
            if (selected) {
                ui.border(x - 6, 148, 347, 383, GOLD);
                ui.focus(x + 167, 148, 15);
            }
            ui.art(crest(h.key), x + 84, 470, 56);
            ui.title(h.title, x + 126, 456, 37, 201, selected ? PALE : IVORY);
            ui.label(enabled(h) ? style(h) : "Недоступен", x + 126, 492, 19, 195, enabled(h) ? MUTED : RED);
        }
        var h = preview;
        var icons = switch (h) {
            case WARRIOR -> List.of(Art.RAM, Art.BASTION, Art.HARD);
            case RANGER -> List.of(Art.ARROWS, Art.DASH, Art.HUNT);
            case MAGE -> List.of(Art.METEOR, Art.ICE, Art.CHARGE);
            case PRIEST -> List.of(Art.SMITE, Art.SANCTIFY, Art.GRACE);
        };
        for (int j = 0; j < 3; j++) {
            int x = 83 + j * 492;
            ui.medal(icons.get(j), Art.BRASS, x + 39, 614, 75);
            String name = j == 0 ? h.first : j == 1 ? h.second : h.passive;
            String effect = j == 0 ? h.attack : j == 1 ? h.support : h.trait;
            ui.title(name, x + 97, 588, 29, 212, IVORY);
            if (j < 2) {
                ui.key(CombatHud.abilityKey(j), x + 322, 589, 52);
                int ticks = h.baseCooldown(j);
                String cooldown = ticks % 20 == 0 ? String.valueOf(ticks / 20) : Float.toString(ticks / 20f).replace('.', ',');
                ui.label(cooldown + " с", x + 388, 589, 18, 68, GOLD);
            } else ui.right("Пассивная", x + 449, 588, 18, 125, GOLD);
            ui.lines(ui.wrap(effect, 19, 358), x + 97, 625, 19, 27, false, MUTED);
        }
        ui.rule(60, 698, 1480);
        ui.art(crest(h.key), 107, 761, 64);
        ui.eyebrow("На старте", 159, 740, 670);
        ui.title(h.gear, 158, 771, 34, 900, IVORY);
        footer(ui, "Сравнить классы", "К группе", "Класс сохранится до конца забега");
    }
}
