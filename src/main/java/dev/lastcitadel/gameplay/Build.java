package dev.lastcitadel.gameplay;

import java.util.*;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.ai.attributes.*;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.id;
import static dev.lastcitadel.gameplay.Talent.*;

/** No persistent attribute writes. One modifier ID per affected attribute regardless of rank. */
final class Build {
    private final EnumMap<Talent,Integer> ranks = new EnumMap<>(Talent.class);

    Build copy() {
        var copy = new Build();
        copy.ranks.putAll(ranks);
        return copy;
    }

    boolean canLearn(Hero hero, Talent talent) {
        return talent != null && talent.matches(hero) && ranks.getOrDefault(talent, 0) < talent.rule().limit();
    }

    boolean learn(Hero hero, Talent talent) {
        if (!canLearn(hero, talent)) return false;
        ranks.merge(talent, 1, Integer::sum);
        return true;
    }

    float amount(Talent t) { return (float)(t.rule().amount() * ranks.getOrDefault(t, 0)); }
    double cooldown() { return Math.max(.5, 1 - amount(FOCUS)); }
    float outgoing(float value, boolean wounded) {
        return value * (1 + amount(MIGHT) + (wounded ? amount(EXECUTION) : 0));
    }
    float incoming(float value) { return value * (1 - amount(WARD)); }

    void effects(List<ResourceLocation> into) {
        ranks.forEach((talent, rank) -> into.add(talent.key));
    }

    private static final ResourceLocation HEALTH = id("build_health"), SPEED = id("build_speed");
    void apply(ServerPlayer p) {
        update(p.getAttribute(Attributes.MAX_HEALTH), HEALTH, amount(VITALITY), AttributeModifier.Operation.ADD_VALUE);
        update(p.getAttribute(Attributes.MOVEMENT_SPEED), SPEED, amount(STRIDE), AttributeModifier.Operation.ADD_MULTIPLIED_BASE);
        if (p.getHealth() > p.getMaxHealth()) p.setHealth(p.getMaxHealth());
    }
    static void clear(ServerPlayer p) {
        p.getAttribute(Attributes.MAX_HEALTH).removeModifier(HEALTH);
        p.getAttribute(Attributes.MOVEMENT_SPEED).removeModifier(SPEED);
        if (p.getHealth() > p.getMaxHealth()) p.setHealth(p.getMaxHealth());
    }
    private static void update(AttributeInstance attr, ResourceLocation key, double value, AttributeModifier.Operation op) {
        if (value == 0) attr.removeModifier(key);
        else attr.addOrUpdateTransientModifier(new AttributeModifier(key, value, op));
    }
}
