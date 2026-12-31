package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay.*;
import java.util.*;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.Item;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.gameplay.Hero.*;
import static dev.lastcitadel.gameplay.Balance.number;
import static dev.lastcitadel.gameplay.Balance.seconds;

/** One table drives shop, class constraints, reward previews and server equip. */
enum Gear {
    SWORD(WARRIOR, "sword_shield", "Меч и щит", "Блок усиливает следующий удар"),
    BOW(RANGER, "short_bow", "Короткий лук", "Удерживайте ПКМ для стрельбы"),
    DAGGER(RANGER, "dagger", "Кинжал дозора", "Быстрые удары вблизи"),
    STAFF(MAGE, "staff", "Посох мага", "Магические снаряды"),
    WAND(PRIEST, "wand", "Боевой жезл", "Световой луч"),
    AXE(WARRIOR, "battle_axe", "Боевой топор", "Тяжёлый удар отбрасывает врага", Tier.RARE),
    GREATSWORD(WARRIOR, "greatsword", "Тяжёлый меч", "Полный замах задевает врагов перед вами", Tier.RARE),
    ARBALEST(RANGER, "arbalest", "Арбалет", "Один мощный дальний выстрел за нажатие", Tier.RARE),
    SWIFT(RANGER, "swift_bow", "Скорострельный лук", "Короткая дистанция и быстрые серии", Tier.RARE),
    FIRE(MAGE, "flame_staff", "Огненный посох", "Вспышка задевает соседей цели", Tier.RARE),
    FROST(MAGE, "frost_staff", "Ледяной посох", "Морозит и замедляет цель", Tier.RARE),
    HOLY(PRIEST, "holy_sceptre", "Священный скипетр", "Лечит самого раненого рядом с жрецом", Tier.RARE),
    CHAIN(PRIEST, "light_chain", "Цеп света", "Луч перескакивает между врагами", Tier.RARE),
    CROWN(WARRIOR, "fallen_crown", "Клинок павшей короны", "Полный замах выпускает проклятую волну", Tier.UNIQUE),
    ORDER(RANGER, "last_order", "Стрела последнего приказа", "Второе попадание по метке вызывает призрачный выстрел", Tier.UNIQUE),
    RIFT(MAGE, "rift", "Скипетр раскола", "Открывает пульсирующий разлом", Tier.UNIQUE),
    SEAL(PRIEST, "redemption", "Печать искупления", "Святой удар исцеляет ближайших союзников", Tier.UNIQUE);

    final Hero hero;
    final Display display;
    final Tier tier;

    Gear(Hero hero, String key, String title, String info) { this(hero, key, title, info, Tier.COMMON); }
    Gear(Hero hero, String key, String title, String info, Tier tier) {
        this.hero = hero;
        this.display = new Display(id(key), title, info, id("textures/item/" + key + ".png"));
        this.tier = tier;
    }

    Item item() { return BuiltInRegistries.ITEM.get(display.id()); }
    static Gear find(ResourceLocation key) {
        for (var gear : values()) if (gear.display.id().equals(key)) return gear;
        return null;
    }
    static Gear of(Item item) { return find(BuiltInRegistries.ITEM.getKey(item)); }
    static List<Gear> shop(ResourceLocation hero) {
        return Arrays.stream(values()).filter(g -> g.tier == Tier.RARE && g.hero.key.equals(hero)).toList();
    }

    // Build these after enum initialization, when both balance tables are available.
    Display card() {
        var shot = Balance.SHOTS.get(display.id().getPath());
        String stats = shot == null ? "" : "Урон " + number(shot.damage()) + ", дальность " + shot.range()
                + " бл., интервал " + seconds(shot.interval()) + ". ";
        String effect = switch (this) {
            case GREATSWORD -> "При полном замахе до " + SETTINGS.cleave.targets + " дополнительных целей перед вами получают по "
                    + number(SETTINGS.cleave.power) + " урона";
            case CROWN -> "Полный замах выпускает волну на " + number(SETTINGS.crown.power)
                    + " урона по другим врагам. КД " + seconds(SETTINGS.crown.interval);
            case ORDER -> "Повторное попадание за " + seconds(SETTINGS.markTicks) + " вызывает призрачный выстрел на "
                    + number(SETTINGS.order.power) + " урона. КД " + seconds(SETTINGS.order.interval);
            case RIFT -> "Разлом действует " + seconds(SETTINGS.riftTicks) + ", наносит по " + number(SETTINGS.rift.power)
                    + " урона каждые " + seconds(SETTINGS.riftPeriod) + ". КД " + seconds(SETTINGS.rift.interval);
            case SEAL -> "Исцеляет на " + number(SETTINGS.redemption.power) + " HP в радиусе " + SETTINGS.redemption.radius
                    + " бл. КД " + seconds(SETTINGS.redemption.interval);
            case FIRE -> "Вспышка наносит соседним врагам " + number(SETTINGS.fireSplash) + " урона";
            case FROST -> "Замедляет цель на " + seconds(SETTINGS.chillTicks);
            case HOLY -> "Возвращает " + number(SETTINGS.sceptreHeal) + " HP самому раненому рядом. КД "
                    + seconds(SETTINGS.sceptreTicks);
            case CHAIN -> "Луч поражает до " + SETTINGS.chainHits + " целей. Дальность скачка " + SETTINGS.chainRange + " бл";
            case BOW -> "Удерживайте клавишу использования для стрельбы";
            default -> display.description();
        };
        return new Display(display.id(),display.name(),stats+effect+".",display.icon());
    }

    OfferDef offer() {
        int cost = this == AXE ? Balance.ECONOMY.axeCost() : SETTINGS.prices.get(display.id().getPath());
        return new OfferDef(card(), hero.key, cost, display.id(), Balance.ECONOMY.offerTicks());
    }

    RewardDef reward() {
        return new RewardDef(card(), hero.key, Kind.WEAPON, tier,
                tier == Tier.UNIQUE ? SETTINGS.uniqueWeight : SETTINGS.weaponWeight);
    }

    static Map<ResourceLocation,RewardDef> relics() {
        var table = new LinkedHashMap<ResourceLocation,RewardDef>();
        for (var g : values()) if (g.tier == Tier.UNIQUE) table.put(g.hero.key,g.reward());
        return Collections.unmodifiableMap(table);
    }

    record Melee(int attack, float speed) {
        Melee {
            Balance.range("attack", attack, 1, 40);
            Balance.range("speed", speed, -3.8, 0);
        }
    }

    record Pulse(int interval, float power, int radius) {
        Pulse {
            Balance.range("interval", interval, 1, 2400);
            Balance.range("power", power, .1, 100);
            Balance.range("radius", radius, 1, 16);
        }
    }

    record Cleave(float radius, float cosine, float power, int targets) {
        Cleave {
            Balance.range("cleave radius", radius, 1, 6);
            Balance.range("cleave cosine", cosine, 0, .95);
            Balance.range("cleave power", power, .1, 40);
            Balance.range("cleave targets", targets, 1, 8);
        }
    }

    record Settings(Map<String,Integer> prices, Map<String,Melee> melee, Cleave cleave, Pulse crown, Pulse order, Pulse rift,
                    Pulse redemption, int markTicks, int riftTicks, int riftPeriod, int chainHits, int chainRange,
                    float fireSplash, int chillTicks, float sceptreHeal, int sceptreTicks, int weaponWeight, int uniqueWeight) {
        Settings {
            prices = Map.copyOf(prices);
            melee = Map.copyOf(melee);
            Objects.requireNonNull(cleave, "cleave");
            List.of(crown, order, rift, redemption);
            Balance.range("markTicks", markTicks, 1, 1200);
            Balance.range("riftTicks", riftTicks, 1, 1200);
            Balance.range("riftPeriod", riftPeriod, 1, riftTicks);
            Balance.range("chainHits", chainHits, 2, 8);
            Balance.range("chainRange", chainRange, 1, 10);
            Balance.range("fireSplash", fireSplash, 1, 50);
            Balance.range("chillTicks", chillTicks, 1, 200);
            Balance.range("sceptreHeal", sceptreHeal, 1, 20);
            Balance.range("sceptreTicks", sceptreTicks, 1, 1200);
            Balance.range("weaponWeight", weaponWeight, 1, 1000);
            Balance.range("uniqueWeight", uniqueWeight, 1, 1000);
            for (Gear g : values()) {
                var key = g.display.id().getPath();
                if (g.tier == Tier.RARE && g != AXE) Balance.range(key, prices.getOrDefault(key,0), 1, 10000);
                if (melee.containsKey(key) == Balance.SHOTS.containsKey(key))
                    throw new IllegalArgumentException("Expected one attack type for " + key);
            }
        }
    }
    static final Settings SETTINGS = Balance.load("armory", Settings.class);
}
