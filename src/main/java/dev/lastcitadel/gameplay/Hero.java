package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay.*;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

/** Shared catalogue, free of client types. Numbers are interpreted only by the server. */
public enum Hero {
    WARRIOR("warrior", "Воин", "Меч и щит", "Таран", "Бастион", "Закалённый",
            "Рывок оглушает и отбрасывает", "Защита и провокация", "Блок усиливает следующий удар", "sword_shield"),
    RANGER("ranger", "Следопыт", "Короткий лук и кинжал", "Шквал стрел", "Ускользание", "Охотник",
            "Веер пробивающих стрел", "Перекат с неуязвимостью", "Серия по одной цели сильнее", "short_bow", "dagger"),
    MAGE("mage", "Маг", "Посох", "Метеор", "Ледяное кольцо", "Перегрузка",
            "Взрыв в точке прицела", "Заморозка ближних врагов", "Каждое третье попадание взрывается", "staff"),
    PRIEST("priest", "Жрец", "Боевой жезл", "Кара", "Освящение", "Благодать",
            "Волна света перед собой", "Лечение группы в круге", "Добивание восстанавливает здоровье", "wand");

    public final ResourceLocation key;
    public final String title, gear, first, second, passive, attack, support, trait;
    final ClassDef definition;
    Hero(String path, String title, String gear, String first, String second, String passive,
         String attack, String support, String trait, String... starter) {
        this.key = id(path);
        this.title = title;
        this.gear = gear;
        this.first = first;
        this.second = second;
        this.passive = passive;
        this.attack = attack;
        this.support = support;
        this.trait = trait;
        definition = new ClassDef(new Display(key, title, gear + ". " + first + " · " + second + " · " + passive,
                id("textures/gui/" + path + ".png")), Arrays.stream(starter).map(dev.lastcitadel.api.Contract::id).toList());
    }

    public static Hero find(ResourceLocation key) {
        for (Hero h : values()) if (h.key.equals(key)) return h;
        return null;
    }
    static final List<ClassDef> CATALOG = Arrays.stream(values()).map(h -> h.definition).toList();

    private record Settings(Map<String,Double> warrior, Map<String,Double> ranger,
                            Map<String,Double> mage, Map<String,Double> priest) {}
    private static final Settings DATA = Balance.load("classes", Settings.class);

    static {
        for (var hero : values()) {
            hero.ticks("first");
            hero.ticks("second");
            hero.ticks("duration");
            hero.value("power");
        }
        Balance.range("defence", WARRIOR.value("defence"), .05, 1);
        WARRIOR.ticks("stun");
        Balance.range("ramTicks", WARRIOR.ticks("ramTicks"), 1, 12);
        Balance.range("travel", WARRIOR.value("travel"), 1, 8);
        Balance.range("reach", WARRIOR.value("reach"), 1, 4);
        Balance.range("width", WARRIOR.value("width"), .5, 2);
        for (var hero : List.of(WARRIOR, RANGER)) Balance.range("impulse", hero.value("impulse"), .3, 2);
        Balance.range("bonus", RANGER.value("bonus"), .01, .5);
        Balance.range("cap", RANGER.ticks("cap"), 1, 10);
        RANGER.ticks("combo");
        MAGE.ticks("delay");
        Balance.range("impactRadius", MAGE.value("impactRadius"), 1, 16);
        MAGE.ticks("fireTicks");
        MAGE.value("blast");
        PRIEST.value("grace");
        PRIEST.value("pulse");
        for (var hero : List.of(WARRIOR, MAGE, PRIEST)) Balance.range("radius", hero.value("radius"), 1, 16);
    }

    /** Baseline for the class preview and shading. Remaining time always comes from the server. */
    public int baseCooldown(int slot) { return ticks(slot == 0 ? "first" : "second"); }

    float value(String name) {
        var config = switch (this) {
            case WARRIOR -> DATA.warrior;
            case RANGER -> DATA.ranger;
            case MAGE -> DATA.mage;
            case PRIEST -> DATA.priest;
        };
        double number = config.getOrDefault(name, 0d);
        Balance.range(key + "." + name, number, .01, 72000);
        return (float) number;
    }
    int ticks(String name) {
        float v = value(name);
        if (v != (int)v) throw new IllegalArgumentException(key + "." + name);
        return (int)v;
    }
}
