package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Contract.Difficulty;
import java.util.*;
import static dev.lastcitadel.gameplay.Balance.range;

/** All rolls use the node seed and spawn order. No UUID or world random influences the roster. */
public final class Bestiary {
    private Bestiary() {}

    public enum Kind {
        SOLDIER("Проклятый солдат"), ARCHER("Павший лучник"), SHIELD("Щитоносец"),
        MAGUS("Осквернённый маг"), EXECUTOR("Палач"), PLAGUE("Чумной жрец"),
        SOUL("Носитель души"), KNIGHT("Рыцарь Чёрной Стражи"), KING("Проклятый король"),
        MIMIC("Алчный мимик");

        final String title;
        Kind(String title) { this.title = title; }
        Stats stats() { return DATA.units.get(this); }
    }

    public enum Affix {
        NONE(""), HASTE("Стремительный"), SIPHON("Вампир"), REPULSE("Громовержец");
        final String title;
        Affix(String title) { this.title = title; }
    }

    record Stats(float health, float damage, double speed, double range, double radius, int windup, int recovery) {
        Stats {
            Balance.range("health",health,1,400);
            Balance.range("damage",damage,.5,30);
            Balance.range("speed",speed,.1,.4);
            Balance.range("range",range,1,32);
            Balance.range("radius",radius,.25,8);
            Balance.range("windup",windup,8,100);
            Balance.range("recovery",recovery,10,200);
        }
    }

    record Rules(Map<Kind,Stats> units, List<Affix> elitePool, double eliteChance, double eliteHealth,
                 double haste, float siphon, double repulse, double stageHealth, double allyHealth,
                 double difficultyHealth, double difficultyDamage, float heal, int healRange, int healInterval,
                 int retreat, int aggro, float blockFraction, double chargeSpeed, double chargeRadius, float vulnerability) {
        Rules {
            units = Map.copyOf(units);
            elitePool = List.copyOf(elitePool);
            if (!units.keySet().equals(EnumSet.allOf(Kind.class)) || elitePool.isEmpty()
                    || elitePool.contains(Affix.NONE) || new HashSet<>(elitePool).size() != elitePool.size())
                throw new IllegalArgumentException("Invalid unit or elite pool");
            range("eliteChance",eliteChance,0,.6);
            range("eliteHealth",eliteHealth,1,2);
            range("haste",haste,.5,1);
            range("siphon",siphon,.5,5);
            range("repulse",repulse,.1,1.4);
            range("stageHealth",stageHealth,0,.1);
            range("allyHealth",allyHealth,0,.75);
            range("difficultyHealth",difficultyHealth,0,.5);
            range("difficultyDamage",difficultyDamage,0,.5);
            range("heal",heal,1,10);
            range("healRange",healRange,2,16);
            range("healInterval",healInterval,40,400);
            range("retreat",retreat,2,units.get(Kind.ARCHER).range - 1);
            range("aggro",aggro,units.get(Kind.ARCHER).range,40);
            range("blockFraction",blockFraction,.1,1);
            range("chargeSpeed",chargeSpeed,.3,.85);
            range("chargeRadius",chargeRadius,.5,2.5);
            range("vulnerability",vulnerability,1,1.6);
        }
    }

    static final Rules DATA = Balance.load("enemies",Rules.class);
    private static final List<Kind> COMMON = List.of(Kind.SOLDIER, Kind.ARCHER, Kind.SHIELD,
            Kind.MAGUS, Kind.EXECUTOR, Kind.PLAGUE);

    record Spawn(Kind kind, Affix affix) {}

    static int threat(int stage, Difficulty difficulty, int size) {
        return Math.clamp(stage - 1,0,8) + 2 * difficulty.ordinal() + size - 1;
    }

    static Spawn roll(long seed, int index, int threat) {
        var random = new SplittableRandom(seed + 0x9E3779B97F4A7C15L * index);
        var kind = COMMON.get(random.nextInt(Math.min(COMMON.size(), 3 + threat)));
        var affix = random.nextDouble() < Math.min(.60, DATA.eliteChance * (1 + threat / 5.0))
                ? DATA.elitePool.get(random.nextInt(DATA.elitePool.size())) : Affix.NONE;
        return new Spawn(kind,affix);
    }

    static float health(Kind kind, Affix affix, int stage, Difficulty difficulty, int size) {
        var scale = 1 + Math.clamp(stage - 1,0,8) * DATA.stageHealth + difficulty.ordinal() * DATA.difficultyHealth
                + (size - 1) * DATA.allyHealth;
        return (float)Math.min(1000, kind.stats().health * scale * (affix == Affix.NONE ? 1 : DATA.eliteHealth));
    }
}
