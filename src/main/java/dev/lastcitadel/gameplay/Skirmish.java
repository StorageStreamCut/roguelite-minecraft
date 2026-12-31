package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.RunContext;
import java.util.*;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.*;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.gameplay.Bestiary.*;
import static dev.lastcitadel.gameplay.Bestiary.Kind.*;
import static dev.lastcitadel.gameplay.Targeting.*;

/** One tick per active encounter tick. Aim locks before the tell, never on impact. */
final class Skirmish {
    private final Revenant mob;
    private final RunContext node;
    private final ServerLevel level;
    private final Stats stats;
    private int clock, healAt, recovery, remaining, charge;
    private boolean slam;
    private Vec3 origin, aim;
    private Threat lane;
    private final Set<UUID> clipped = new HashSet<>();

    Skirmish(Revenant mob, RunContext node) {
        this.mob = mob;
        this.node = node;
        level = node.level().orElseThrow();
        stats = mob.kind().stats();
    }

    private boolean stunned() {
        var slow = mob.getEffect(MobEffects.MOVEMENT_SLOWDOWN);
        return slow != null && slow.getAmplifier() >= 9;
    }

    void returnToAltar() {
        // Never reuse a player attack footprint or its wind-up for the altar strike.
        if (mob.windingUp()) mob.warn(null);
        remaining = charge = recovery = 0;
        lane = null;
        mob.getNavigation().stop();
        mob.setTarget(null);
    }

    boolean recovering() { return recovery > 0; }

    Revenant.Guard guard() {
        if (mob.kind() != SHIELD && mob.kind() != KNIGHT) return Revenant.Guard.DOWN;
        if (mob.kind() == KNIGHT && recovering()) return Revenant.Guard.EXPOSED;
        if (recovering() || stunned() || remaining > 0 || charge > 0) return Revenant.Guard.DOWN;
        return Revenant.Guard.RAISED;
    }

    boolean blocks(ServerPlayer player) {
        if (guard() != Revenant.Guard.RAISED) return false;
        Vec3 towards = player.position().subtract(mob.position()).multiply(1,0,1).normalize();
        return mob.getLookAngle().dot(towards) > Revenant.GUARD_COSINE;
    }

    private List<ServerPlayer> players() {
        return node.members().stream().filter(node::alive).map(node::player).flatMap(Optional::stream)
                .filter(p -> p.isAlive() && !p.isSpectator() && p.level() == level)
                .sorted(Comparator.comparingDouble((ServerPlayer p) -> mob.distanceToSqr(p))
                        .thenComparing(ServerPlayer::getUUID)).toList();
    }

    void tick() {
        if (!node.active() || !mob.isAlive() || mob.isNoAi()) return;
        clock++;
        if (stunned()) {
            if (remaining > 0 || charge > 0) rest();
            mob.getNavigation().stop();
            return;
        }
        if (charge > 0) { charge(); return; }
        if (remaining > 0) {
            if (--remaining == 0) release();
            return;
        }
        if (mob.kind() == PLAGUE && clock >= healAt) mend();
        if (recovery > 0) {
            recovery--;
            if (mob.kind() == ARCHER) retreat();
            return;
        }
        var players = players();
        if (players.isEmpty()) { mob.getNavigation().stop(); return; }
        var nearest = players.getFirst();
        if (mob.distanceToSqr(nearest) > DATA.aggro() * DATA.aggro()) {
            mob.getNavigation().stop();
            return;
        }
        // The target-change event lets Bastion redirect this decision.
        mob.setTarget(nearest);
        if (!(mob.getTarget() instanceof ServerPlayer target) || !players.contains(target)) return;
        face(target.position());
        double reach = mob.kind() == KNIGHT && slam ? stats.radius() : stats.range();
        if (!mob.hasLineOfSight(target) || mob.distanceToSqr(target) > reach * reach) {
            if (clock % 8 == 1 || mob.getNavigation().isDone())
                mob.getNavigation().moveTo(target,1);
            return;
        }
        mob.getNavigation().stop();
        origin = mob.position();
        aim = target.position();
        remaining = stats.windup();
        long now = level.getGameTime();
        if (mob.kind() == KNIGHT && !slam) {
            lane = Threat.charge(origin, aim, DATA.chargeRadius(), now, remaining);
            mob.warn(lane);
        } else {
            mob.warn(Threat.circles(List.of(center()), stats.radius(), now, remaining));
        }
        var sound = switch (mob.kind()) {
            case ARCHER -> SoundEvents.CROSSBOW_LOADING_START.value();
            case MAGUS -> SoundEvents.EVOKER_PREPARE_ATTACK;
            case KNIGHT -> slam ? SoundEvents.ANVIL_LAND : SoundEvents.RAVAGER_ROAR;
            case EXECUTOR -> SoundEvents.AXE_SCRAPE;
            default -> SoundEvents.IRON_GOLEM_ATTACK;
        };
        level.playSound(null,mob.blockPosition(),sound,SoundSource.HOSTILE,.65f,.7f);
        if (mob.kind() == ARCHER) trail(level, mob.getEyePosition(), aim.add(0,1,0), ParticleTypes.CRIT);
    }

    void face(Vec3 position) {
        Vec3 d = position.subtract(mob.position());
        float angle = (float)Math.toDegrees(Math.atan2(-d.x,d.z));
        mob.setYRot(angle);
        mob.setYBodyRot(angle);
        mob.setYHeadRot(angle);
    }

    private void mend() {
        var ally = around(node,mob.position(),DATA.healRange()).stream()
                .filter(other -> other != mob && other.getHealth() < other.getMaxHealth() && mob.hasLineOfSight(other))
                .min(Comparator.comparingDouble((Mob m) -> m.getHealth() / m.getMaxHealth())
                        .thenComparing(Mob::getUUID));
        ally.ifPresent(other -> {
            other.heal(DATA.heal());
            trail(level,mob.getEyePosition(),other.getEyePosition(),ParticleTypes.HAPPY_VILLAGER);
            healAt = clock + DATA.healInterval();
        });
        if (ally.isEmpty()) healAt = clock + 10;
    }

    private void retreat() {
        if (clock % 8 != 0 || !(mob.getTarget() instanceof ServerPlayer p)
                || !node.alive(p.getUUID()) || mob.distanceToSqr(p) >= DATA.retreat() * DATA.retreat()) return;
        Vec3 away = mob.position().subtract(p.position()).multiply(1,0,1).normalize();
        Vec3 to = mob.position().add(away.scale(3));
        if (floor(to)) mob.getNavigation().moveTo(to.x,to.y,to.z,1.15);
    }

    private boolean floor(Vec3 at) {
        var pos = net.minecraft.core.BlockPos.containing(at).below();
        return level.hasChunkAt(pos) && level.getBlockState(pos).isSolidRender(level,pos)
                && level.noCollision(mob,mob.getBoundingBox().move(at.subtract(mob.position())));
    }

    private Vec3 center() {
        return switch (mob.kind()) {
            case KNIGHT -> origin;
            case EXECUTOR -> origin.lerp(aim,.5);
            default -> aim;
        };
    }

    private void release() {
        var area = mob.threat();
        mob.warn(null);
        mob.swing(net.minecraft.world.InteractionHand.MAIN_HAND,true);
        if (mob.kind() == KNIGHT && !slam) {
            charge = Math.max(1,(int)Math.ceil(origin.distanceTo(aim) / DATA.chargeSpeed()));
            clipped.clear();
            charge();
            return;
        }
        var center = center();
        if (mob.kind() == MAGUS || mob.kind() == KNIGHT || mob.kind() == EXECUTOR) {
            circle(level, center, stats.radius(), mob.kind() == MAGUS ? ParticleTypes.WITCH : ParticleTypes.CRIT);
            level.playSound(null, mob.blockPosition(), mob.kind() == MAGUS ? SoundEvents.EVOKER_CAST_SPELL
                    : SoundEvents.IRON_GOLEM_ATTACK, SoundSource.HOSTILE, .75f, .8f);
        } else if (mob.kind() != ARCHER)
            level.sendParticles(ParticleTypes.SWEEP_ATTACK,center.x,center.y+1,center.z,2,.4,.2,.4,.01);
        if (mob.kind() == ARCHER) {
            trail(level,mob.getEyePosition(),aim.add(0,1,0),ParticleTypes.ENCHANTED_HIT);
            level.playSound(null,mob.blockPosition(),SoundEvents.ARROW_SHOOT,SoundSource.HOSTILE,.85f,.85f);
        }
        for (var player : players()) {
            if (!node.active()) return;
            if (area.contains(player.position())) hit(player);
        }
        rest();
    }

    private void charge() {
        Vec3 dir = aim.subtract(origin).multiply(1,0,1).normalize();
        Vec3 before = mob.position();
        double left = Math.max(0,aim.subtract(before).dot(dir));
        Vec3 step = dir.scale(Math.min(DATA.chargeSpeed(),left));
        if (!lane.contains(before) || !floor(before.add(step))) { rest(); return; }
        mob.move(MoverType.SELF,step);
        for (var p : players()) {
            if (!node.active()) return;
            if (lane.contains(p.position()) && Threat.touches(before, mob.position(), p.position(), lane.radius())
                    && clipped.add(p.getUUID())) hit(p);
        }
        if (--charge <= 0 || mob.position().distanceToSqr(aim) < .1) rest();
    }

    private void hit(ServerPlayer p) {
        if (!mob.hasLineOfSight(p)) return;
        float damage = (float)(stats.damage() * (1 + DATA.difficultyDamage() * node.difficulty().ordinal()));
        if (!p.hurt(mob.damageSources().mobAttack(mob),damage) || !node.active() || !node.alive(p.getUUID())) return;
        if (mob.affix() == Affix.SIPHON) mob.heal(DATA.siphon());
        if (mob.affix() == Affix.REPULSE) p.knockback(DATA.repulse(),mob.getX()-p.getX(),mob.getZ()-p.getZ());
    }

    private void rest() {
        if (mob.windingUp()) mob.warn(null);
        lane = null;
        remaining = charge = 0;
        recovery = (int)Math.round(stats.recovery() * (mob.affix() == Affix.HASTE ? DATA.haste() : 1));
        if (mob.kind() == KNIGHT) slam = !slam;
    }
}
