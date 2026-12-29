package dev.lastcitadel.gameplay;

import com.google.gson.reflect.TypeToken;
import dev.lastcitadel.api.Gameplay.*;
import java.util.*;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.Gameplay.Tier.*;
import static dev.lastcitadel.gameplay.Hero.*;

enum Talent {
    VITALITY("vitality", "Стойкость", "Увеличивает максимум здоровья", COMMON),
    STRIDE("stride", "Лёгкий шаг", "Повышает скорость движения", COMMON),
    MIGHT("might", "Сила", "Усиливает все атаки", COMMON),
    FOCUS("focus", "Сосредоточение", "Сокращает восстановление способностей", COMMON),
    BLEED("bleed", "Рваная рана", "Критический удар вызывает кровотечение", RARE),
    MOMENTUM("momentum", "Второе дыхание", "Убийство ускоряет обе способности", RARE),
    CHILL("chill", "Холодная хватка", "Попадания замедляют цель", RARE),
    WAVE("ram_wave", "Вал", "Таран выпускает ударную волну", WARRIOR),
    RICOCHET("ricochet", "Рикошет", "Стрела отскакивает к другой цели", RANGER),
    WILDFIRE("wildfire", "Пожарище", "Метеор оставляет огненную зону", MAGE),
    CONSECRATION("consecration", "Изгнание", "Освящение поражает нежить", PRIEST),
    WARD("royal_guard", "Королевская защита", "Снижает входящий урон", GOLD),
    EXECUTION("execution", "Приговор", "Усиливает атаки по целям ниже половины здоровья", GOLD);

    final ResourceLocation key;
    final Hero hero;
    final Tier tier;
    final String name, hint;
    Talent(String key, String name, String hint, Tier tier) { this(key, name, hint, tier, null); }
    Talent(String key, String name, String hint, Hero hero) { this(key, name, hint, GOLD, hero); }
    Talent(String key, String name, String hint, Tier tier, Hero hero) {
        this.key = id(key);
        this.name = name;
        this.hint = hint;
        this.hero = hero;
        this.tier = tier;
    }

    record Rule(double amount, int limit, int weight) {
        Rule {
            Balance.range("amount", amount, .001, 100);
            Balance.range("limit", limit, 1, 5);
            Balance.range("weight", weight, 1, 1000);
        }
    }

    private static final Map<String,Rule> RULES = Map.copyOf(
            Balance.load("upgrades", new TypeToken<Map<String,Rule>>() {}));

    static {
        for (var t : values()) {
            var rule = Objects.requireNonNull(t.rule(), t.key.toString());
            if (t.hero != null && rule.limit != 1) throw new IllegalArgumentException("Only one " + t.key);
            if (t == WARD || t == FOCUS || t == STRIDE || t == MIGHT || t == EXECUTION)
                Balance.range(t.key.toString(), rule.amount * rule.limit, .001, t == WARD ? .6 : 1);
            if (t == CHILL || t == MOMENTUM) Balance.range("ticks", rule.amount, 1, 100);
        }
    }

    Rule rule() { return RULES.get(key.getPath()); }
    boolean matches(Hero role) { return role != null && (hero == null || hero == role); }
    static Talent find(ResourceLocation key) {
        for (var t : values()) if (t.key.equals(key)) return t;
        return null;
    }

    UpgradeDef definition() {
        var description = hint + ". Предел уровней — " + rule().limit;
        var display = new Display(key, name, description, id("textures/gui/" + key.getPath() + ".png"));
        return new UpgradeDef(display, hero == null ? EMPTY : hero.key, rule().limit);
    }

    RewardDef reward() {
        var def = definition();
        return new RewardDef(def.display(), def.classId(), Kind.UPGRADE, tier, rule().weight);
    }
}
