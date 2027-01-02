package dev.lastcitadel.gameplay;

import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.gameplay.Hero.*;
import static dev.lastcitadel.gameplay.Targeting.*;

/** Class timing, aim, movement and casts shared by real encounters and the target range.
 * The caller resolves the actor and supplies only the targets and effects of that scene. */
final class ClassMoves {
    private ClassMoves() {}

    interface Scene {
        List<Mob> around(Vec3 position, double radius);
        List<Hit> line(Vec3 end);
        boolean visible(Mob target);
        void ram(Ram charge);
        void taunt(Mob target, long until);
        void freeze(Mob target, Hero source);
        void strike(Mob target, float damage, boolean primary);
        void shot(Mob target, float damage);
        void zone(SpellMark.Kind kind, Vec3 point);
    }

    static boolean cast(Scene scene, ServerPlayer p, Fighter f, int slot) {
        long tick = p.level().getGameTime();
        Skills next = f.skills.cast(slot, tick, f.build.cooldown(slot));
        if (next == f.skills) return false;
        Vec3 forward = p.getLookAngle().multiply(1, 0, 1).normalize();
        if ((f.hero == WARRIOR && slot == 0 || f.hero == RANGER && slot == 1
                || f.hero == PRIEST && slot == 0) && forward.lengthSqr() < .9) return false;
        f.skills = next;
        var level = p.serverLevel();
        switch (f.hero) {
            case WARRIOR -> {
                if (slot == 0) {
                    dash(p, forward, WARRIOR);
                    var ram = new Ram(p.position(), forward, tick);
                    scene.ram(ram);
                    ramContact(scene, p, ram);
                    float wave = f.build.amount(Talent.WAVE);
                    if (wave > 0) {
                        circle(level,p.position(),5,ParticleTypes.SWEEP_ATTACK);
                        for (var target : scene.around(p.position(),5))
                            if (scene.visible(target)) scene.strike(target,wave,false);
                    }
                } else {
                    for (Mob mob : scene.around(p.position(), WARRIOR.value("radius"))) {
                        if (!scene.visible(mob)) continue;
                        scene.taunt(mob, tick + WARRIOR.ticks("duration"));
                    }
                    circle(level, p.position(), WARRIOR.value("radius"), ParticleTypes.WAX_ON);
                }
            }
            case RANGER -> {
                if (slot == 1) {
                    dash(p, forward, RANGER);
                    circle(level, p.position(), 1, ParticleTypes.CLOUD);
                } else {
                    Set<UUID> pierced = new HashSet<>();
                    for (int i = -2; i <= 2; i++) {
                        var end = end(p, p.getLookAngle().yRot(i * .15f), 22);
                        trail(level, p.getEyePosition(), end, ParticleTypes.CRIT);
                        for (var hit : scene.line(end)) if (pierced.add(hit.mob().getUUID()))
                            scene.strike(hit.mob(), RANGER.value("power"), true);
                    }
                }
            }
            case MAGE -> {
                if (slot == 0) {
                    var aim = end(p, p.getLookAngle(), 20);
                    var hits = scene.line(aim);
                    var point = hits.isEmpty() ? aim : hits.getFirst().mob().position();
                    scene.zone(SpellMark.Kind.METEOR, point);
                } else {
                    circle(level, p.position(), MAGE.value("radius"), ParticleTypes.SNOWFLAKE);
                    for (Mob mob : scene.around(p.position(), MAGE.value("radius")))
                        if (scene.visible(mob)) scene.freeze(mob, MAGE);
                }
            }
            case PRIEST -> {
                if (slot == 1) {
                    scene.zone(SpellMark.Kind.SANCTUARY, p.position());
                } else {
                    for (int i = -3; i <= 3; i++)
                        trail(level, p.getEyePosition(), end(p, forward.yRot(.2f * i), 8), ParticleTypes.END_ROD);
                    for (Mob mob : scene.around(p.position(), 8)) {
                        if (scene.visible(mob) && mob.position().subtract(p.position()).normalize().dot(forward) > .7)
                            scene.strike(mob, PRIEST.value("power"), true);
                    }
                }
            }
        }
        CombatCues.cast(p, f.hero, slot);
        return true;
    }

    static void ramContact(Scene scene, ServerPlayer p, Ram ram) {
        var dir = ram.direction();
        var side = new Vec3(dir.z, 0, -dir.x).scale(WARRIOR.value("width"));
        var front = p.position().add(0, .7, 0).add(dir.scale(.55));
        trail(p.serverLevel(), front.subtract(side), front.add(side), ParticleTypes.CRIT);
        for (var mob : scene.around(p.position(), WARRIOR.value("travel") + WARRIOR.value("reach"))) {
            if (!scene.visible(mob) || !ram.contact(mob.getUUID(), mob.position())) continue;
            mob.knockback(1, -dir.x, -dir.z);
            scene.freeze(mob, WARRIOR);
            CombatCues.impact(p, mob, WARRIOR, true);
        }
    }

    private static void dash(ServerPlayer p, Vec3 direction, Hero hero) {
        p.setDeltaMovement(direction.scale(hero.value("impulse")));
        p.hurtMarked = true;
    }

    static boolean shoot(Scene scene, ServerPlayer p, Fighter f, VolleyItem weapon) {
        if (f == null || weapon != f.kit.weapon()) return false;
        long tick = p.level().getGameTime();
        if (tick < f.nextShot) return true;
        var spec = Balance.SHOTS.get(weapon.key);
        f.nextShot = tick + spec.interval();
        var eye = p.getEyePosition();
        var point = end(p, p.getLookAngle(), spec.range());
        var hits = scene.line(point);
        if (!hits.isEmpty()) {
            var hit = hits.getFirst();
            point = hit.point();
            scene.shot(hit.mob(), f.build.weapon(Gear.of(weapon), spec.damage()));
        }
        var level = p.serverLevel();
        trail(level, eye, point, f.hero == RANGER ? ParticleTypes.CRIT :
                f.hero == MAGE ? ParticleTypes.WITCH : ParticleTypes.END_ROD);
        level.playSound(null, p.blockPosition(), f.hero == RANGER ? SoundEvents.ARROW_SHOOT : SoundEvents.AMETHYST_BLOCK_HIT,
                SoundSource.PLAYERS, .65f, 1.25f);
        return true;
    }
}
