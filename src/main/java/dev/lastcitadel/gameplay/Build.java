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

    // Event effects last exactly one run. Each drawback and benefit has an explicit non-stacking cap.
    boolean sacrificed, cursed, weakened;
    final EnumSet<Gear> tempered = EnumSet.noneOf(Gear.class);
    final BitSet reflected = new BitSet(2);

    Build copy() {
        var copy = new Build();
        copy.ranks.putAll(ranks);
        copy.sacrificed = sacrificed;
        copy.cursed = cursed;
        copy.weakened = weakened;
        copy.tempered.addAll(tempered);
        copy.reflected.or(reflected);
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
    double cooldown(int slot) {
        return slot >= 0 && slot < 2 && reflected.get(slot)
                ? Math.max(.5,cooldown() * (1-Omens.RULES.reflection())) : cooldown();
    }

    float weapon(Gear gear, float base) {
        return tempered.contains(gear) ? base * (1 + Omens.RULES.forgeDamage()) : base;
    }

    float outgoing(float value, boolean wounded) {
        float power = 1 + amount(MIGHT) + (wounded ? amount(EXECUTION) : 0);
        if (sacrificed) power += Omens.RULES.altarPower();
        if (weakened) power *= 1 - Omens.RULES.weakness();
        return value * power;
    }
    float incoming(float value) { return value * (1 - amount(WARD)) * (cursed ? 1 + Omens.RULES.curse() : 1); }

    void effects(List<ResourceLocation> into) {
        if (sacrificed) into.add(id("sacrifice"));
        if (cursed) into.add(id("curse"));
        if (weakened) into.add(id("weakness"));
        if (reflected.get(0)) into.add(id("mirror_first"));
        if (reflected.get(1)) into.add(id("mirror_second"));
        if (!tempered.isEmpty()) into.add(id("tempered"));
        ranks.forEach((talent, rank) -> into.add(talent.key));
    }

    private static final ResourceLocation HEALTH = id("build_health"), SPEED = id("build_speed");
    void apply(ServerPlayer p) {
        update(p.getAttribute(Attributes.MAX_HEALTH), HEALTH, amount(VITALITY) - (sacrificed ? Omens.RULES.sacrifice() : 0), AttributeModifier.Operation.ADD_VALUE);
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
