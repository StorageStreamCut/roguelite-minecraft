package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay.*;
import java.util.*;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.id;
import static dev.lastcitadel.gameplay.Balance.range;

/** EVENT-only catalogue. The wire exposes only the current scene and its server-selected options. */
enum Omens {
    ALTAR("evt_01","Алтарь жертвы",false,"might"),
    CONTRACT("evt_02","Проклятый контракт",false,"bleed"),
    FORGE("evt_03","Загадочный кузнец",false,"execution"),
    MIRROR("evt_04","Зеркало души",false,"focus"),
    TRIAL("evt_05","Испытание богов",true,"royal_guard"),
    FEAST("evt_08","Подозрительная трапеза",false,"vitality"),
    EXCHANGE("evt_10","Обмен душами",false,"momentum"),
    TEMPLE("evt_11","Храм благословений",false,"consecration"),
    MIMIC("evt_12","Алчный мимик",true,"ricochet");

    final EventDef definition;
    final ResourceLocation accept, decline;

    Omens(String key,String title,boolean group,String icon) {
        definition = new EventDef(new Display(id(key),title,
                group ? "Решает лидер группы" : "Личный выбор",id("textures/gui/"+icon+".png")),group);
        accept = id(key+"_accept");
        decline = id(key+"_decline");
    }

    record Rules(Map<String,Integer> weights, int decisionTicks, int forgePrice, float forgeDamage,
                 int sacrifice, float altarPower, float curse, float reflection,
                 float heal, double poisonChance, float weakness, int trialSize,
                 int trialCoins, int mimicCoins, int fightTicks) {
        Rules {
            weights = Map.copyOf(weights);
            if (weights.size()!=values().length) throw new IllegalArgumentException("Expected nine event weights");
            for (var event : values()) range(event.key().toString(),weights.getOrDefault(event.key().getPath(),0),1,1000);
            range("decisionTicks",decisionTicks,100,6000);
            range("forgePrice",forgePrice,1,10000);
            range("forgeDamage",forgeDamage,.01,.5);
            range("sacrifice",sacrifice,1,12);
            range("altarPower",altarPower,.01,.5);
            range("curse",curse,.01,.5);
            range("reflection",reflection,.05,.4);
            range("heal",heal,.1,1);
            range("poisonChance",poisonChance,.01,.95);
            range("weakness",weakness,.01,.5);
            range("trialSize",trialSize,1,4);
            range("trialCoins",trialCoins,1,10000);
            range("mimicCoins",mimicCoins,trialCoins+1,20000);
            range("fightTicks",fightTicks,600,12000);
        }
    }

    static final Rules RULES = Balance.load("events",Rules.class);
    ResourceLocation key() { return definition.display().id(); }
    String title() { return definition.display().name(); }
    boolean group() { return definition.groupChoice(); }

    static Omens select(long seed) {
        var weights = RULES.weights;
        int roll = new SplittableRandom(seed).nextInt(weights.values().stream().mapToInt(Integer::intValue).sum());
        for (var event : values())
            if ((roll -= weights.get(event.key().getPath())) < 0) return event;
        throw new IllegalStateException("Invalid event table");
    }

    SplittableRandom draw(long seed,UUID player) {
        return new SplittableRandom(seed ^ player.getMostSignificantBits() ^
                Long.rotateLeft(player.getLeastSignificantBits(),23) ^ key().getPath().hashCode());
    }

    Choice option(ResourceLocation key,String name,String text,int cost) {
        return new Choice(new Display(key,name,text,definition.display().icon()),cost,group());
    }

    Choice skip() {
        return option(decline,"Отказаться",group() ? "Группа уйдёт без боя и награды." :
                "Сохранить снаряжение и ресурсы. Остальные решают за себя.",0);
    }
}
