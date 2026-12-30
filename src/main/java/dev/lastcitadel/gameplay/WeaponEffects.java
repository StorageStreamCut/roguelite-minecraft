package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.RunContext;
import java.util.*;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Mob;
import static dev.lastcitadel.gameplay.Gear.SETTINGS;
import static dev.lastcitadel.gameplay.Targeting.*;

/** Trigger only on confirmed primary damage. Pass a secondary strike to every proc. */
final class WeaponEffects {
    private WeaponEffects() {}

    static void ranged(Heroes service, RunContext node, ServerPlayer p, Fighter f, Mob mob, Fields fields) {
        long now = p.level().getGameTime();
        switch (Gear.of(f.kit.weapon())) {
            case FIRE -> {
                circle(p.serverLevel(), mob.position(), 2.5, ParticleTypes.FLAME);
                for (Mob other : around(node, mob.position(), 2.5))
                    if (other != mob && mob.hasLineOfSight(other))
                        service.strike(node, p, other, SETTINGS.fireSplash(), false);
            }
            case FROST -> {
                mob.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, SETTINGS.chillTicks(), 2));
                circle(p.serverLevel(), mob.position(), .8, ParticleTypes.SNOWFLAKE);
            }
            case HOLY -> {
                if (now < f.nextHeal) return;
                node.members().stream().filter(node::alive).map(node::player).flatMap(Optional::stream)
                        .filter(a -> a.level() == p.level() && a.isAlive() && !a.isSpectator() && a.distanceToSqr(p) <= 36
                                && a.getHealth() < a.getMaxHealth())
                        .min(Comparator.comparingDouble((ServerPlayer a) -> a.getHealth() / a.getMaxHealth())
                                .thenComparing(ServerPlayer::getUUID))
                        .ifPresent(ally -> {
                            f.nextHeal = now + SETTINGS.sceptreTicks();
                            restoreHealth(ally, SETTINGS.sceptreHeal());
                            trail(p.serverLevel(), mob.getEyePosition(), ally.getEyePosition(), ParticleTypes.HEART);
                        });
            }
            case CHAIN -> chain(service,node,p,mob,SETTINGS.chainHits(), Balance.SHOTS.get("light_chain").damage());
            case ORDER -> {
                if (now < f.nextRelic || !mob.isAlive()) return;
                boolean trigger = mob.getUUID().equals(f.mark) && now < f.markUntil;
                f.clearMark(p.serverLevel(),p.getUUID());
                if (trigger) {
                    var pulse = SETTINGS.order();
                    f.nextRelic = now + pulse.interval();
                    trail(p.serverLevel(), p.getEyePosition().add(0,1,0), mob.getEyePosition(), ParticleTypes.SOUL_FIRE_FLAME);
                    circle(p.serverLevel(), mob.position(), pulse.radius(), ParticleTypes.SOUL);
                    service.strike(node, p, mob, pulse.power(), false);
                } else {
                    f.mark = mob.getUUID();
                    f.markUntil = now + SETTINGS.markTicks();
                    if (mob instanceof Revenant target) target.order(p.getUUID(),f.markUntil);
                    circle(p.serverLevel(), mob.getEyePosition(), .5, ParticleTypes.END_ROD);
                }
            }
            case RIFT -> {
                if (now >= f.nextRelic) {
                    f.nextRelic = now + SETTINGS.rift().interval();
                    fields.add(node, p, SpellMark.Kind.RIFT, mob.position());
                }
            }
            case SEAL -> {
                if (now >= f.nextRelic) {
                    var pulse = SETTINGS.redemption();
                    f.nextRelic = now + pulse.interval();
                    heal(node, p.position(), pulse.radius(), pulse.power());
                    circle(p.serverLevel(), p.position(), pulse.radius(), ParticleTypes.HEART);
                }
            }
            default -> { }
        }
    }

    static void chain(Heroes service, RunContext node, ServerPlayer p, Mob source, int hits, float damage) {
        Set<UUID> seen = new HashSet<>();
        seen.add(source.getUUID());
        while (seen.size() < hits && node.active()) {
            var from = source;
            var next = around(node, from.position(), SETTINGS.chainRange()).stream()
                    .filter(m -> !seen.contains(m.getUUID()) && from.hasLineOfSight(m))
                    .min(Comparator.comparingDouble((Mob m) -> m.distanceToSqr(from)).thenComparing(Mob::getUUID));
            if (next.isEmpty()) return;
            source = next.get();
            seen.add(source.getUUID());
            trail(p.serverLevel(), from.getEyePosition(), source.getEyePosition(), ParticleTypes.END_ROD);
            service.strike(node, p, source, damage, false);
        }
    }

    static void melee(Heroes service, RunContext node, ServerPlayer p, Fighter f, Mob mob) {
        var gear = Gear.of(f.kit.weapon());
        long now = p.level().getGameTime();
        if (gear == Gear.AXE) mob.knockback(1, p.getX() - mob.getX(), p.getZ() - mob.getZ());
        if (gear == Gear.GREATSWORD) {
            var cleave = SETTINGS.cleave();
            var direction = mob.position().subtract(p.position()).multiply(1,0,1).normalize();
            if (direction.lengthSqr() == 0) return;
            var arc = Threat.sweep(p.position(),direction,cleave.radius(),cleave.cosine(),now,1);
            // around() uses a sphere. Include targets up to the arc's 1.5-block height tolerance.
            var victims = around(node,p.position(),Math.hypot(cleave.radius(),1.5)).stream()
                    .filter(other -> other != mob && arc.contains(other.position()) && p.hasLineOfSight(other))
                    .sorted(Comparator.comparingDouble((Mob other) -> other.distanceToSqr(p)).thenComparing(Mob::getUUID))
                    .limit(cleave.targets()).toList();
            var at = p.position().add(direction.scale(1.4)).add(0,1,0);
            p.serverLevel().sendParticles(ParticleTypes.SWEEP_ATTACK, at.x,at.y,at.z, 1,0,0,0,0);
            p.serverLevel().playSound(null,p.blockPosition(),net.minecraft.sounds.SoundEvents.PLAYER_ATTACK_SWEEP,
                    net.minecraft.sounds.SoundSource.PLAYERS,.8f,.7f);
            for (var other : victims) {
                if (!node.active()) break;
                service.strike(node,p,other,f.build.weapon(gear,cleave.power()),false);
            }
        }
        if (gear == Gear.CROWN && now >= f.nextRelic) {
            var wave = SETTINGS.crown();
            f.nextRelic = now + wave.interval();
            var direction = mob.position().subtract(p.position()).normalize();
            for (int i = -3; i <= 3; i++)
                trail(p.serverLevel(), p.position().add(0,.5,0), end(p,direction.yRot(i * .25f),wave.radius()), ParticleTypes.SOUL);
            for (Mob target : around(node, p.position(), wave.radius())) {
                if (target != mob && p.hasLineOfSight(target)
                        && target.position().subtract(p.position()).normalize().dot(direction) >= .65)
                    service.strike(node, p, target, wave.power(), false);
            }
        }
    }
}
