package dev.lastcitadel.gameplay;

import com.google.gson.reflect.TypeToken;
import dev.lastcitadel.api.Gameplay.*;
import java.util.*;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.Gameplay.Tier.*;
import static dev.lastcitadel.gameplay.Hero.*;

enum Talent {
    VITALITY("vitality", "Стойкость", COMMON),
    STRIDE("stride", "Лёгкий шаг", COMMON),
    MIGHT("might", "Сила", COMMON),
    FOCUS("focus", "Сосредоточение", COMMON),
    BLEED("bleed", "Рваная рана", RARE),
    MOMENTUM("momentum", "Второе дыхание", RARE),
    CHILL("chill", "Холодная хватка", RARE),
    WAVE("ram_wave", "Вал", WARRIOR),
    RICOCHET("ricochet", "Рикошет", RANGER),
    WILDFIRE("wildfire", "Пожарище", MAGE),
    CONSECRATION("consecration", "Изгнание", PRIEST),
    WARD("royal_guard", "Королевская защита", GOLD),
    EXECUTION("execution", "Приговор", GOLD);

    final ResourceLocation key;
    final Hero hero;
    final Tier tier;
    final String name;
    Talent(String key, String name, Tier tier) { this(key, name, tier, null); }
    Talent(String key, String name, Hero hero) { this(key, name, GOLD, hero); }
    Talent(String key, String name, Tier tier, Hero hero) {
        this.key = id(key);
        this.name = name;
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
            if (t == CHILL || t == MOMENTUM) {
                Balance.range("ticks", rule.amount, 1, 100);
                if (rule.amount != Math.rint(rule.amount)) throw new IllegalArgumentException("Whole ticks required for " + t.key);
            }
        }
    }

    Rule rule() { return RULES.get(key.getPath()); }
    boolean matches(Hero role) { return role != null && (hero == null || hero == role); }
    static Talent find(ResourceLocation key) {
        for (var t : values()) if (t.key.equals(key)) return t;
        return null;
    }

    private String benefit() {
        double amount = rule().amount;
        String value = Balance.number(amount);
        String percent = Balance.number(100 * amount) + "%";
        return switch (this) {
            case VITALITY -> "+" + value + " к максимуму HP";
            case STRIDE -> "+" + percent + " к скорости движения";
            case MIGHT -> "+" + percent + " к урону атак";
            case FOCUS -> "−" + percent + " ко времени восстановления умений. Предел 50%";
            case BLEED -> "Критический удар наносит ещё " + Fields.BLEED_PULSES + " × " + value
                    + " урона с интервалом " + Balance.seconds(Fields.BLEED_PERIOD);
            case MOMENTUM -> "Убийство сокращает оба текущих КД на " + Balance.seconds((int)amount);
            case CHILL -> "Попадание замедляет врага на " + Balance.seconds((int)amount);
            case WAVE -> "Таран наносит " + value + " урона волной вокруг воина";
            case RICOCHET -> "Стрела отскакивает ещё в одну цель на " + value + " урона";
            case WILDFIRE -> "Метеор оставляет огонь на " + Balance.seconds(MAGE.ticks("fireTicks"))
                    + ". Урон в секунду — " + value;
            case CONSECRATION -> "Освящение наносит нежити " + value + " урона в секунду";
            case WARD -> "−" + percent + " к входящему урону";
            case EXECUTION -> "+" + percent + " к урону по врагам с HP ниже 50%";
        };
    }

    UpgradeDef definition() {
        var description = benefit() + (rule().limit == 1 ? ". Один раз за забег." :
                ". За каждый уровень, максимум " + rule().limit + ".");
        var display = new Display(key, name, description, id("textures/gui/" + key.getPath() + ".png"));
        return new UpgradeDef(display, hero == null ? EMPTY : hero.key, rule().limit);
    }

    RewardDef reward() {
        var def = definition();
        return new RewardDef(def.display(), def.classId(), Kind.UPGRADE, tier, rule().weight);
    }
}
