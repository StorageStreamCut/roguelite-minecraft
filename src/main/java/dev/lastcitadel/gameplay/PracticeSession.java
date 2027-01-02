package dev.lastcitadel.gameplay;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.function.BooleanSupplier;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.gameplay.Hero.*;
import static dev.lastcitadel.gameplay.PracticeMeter.Source.*;
import static dev.lastcitadel.gameplay.Targeting.Hit;

/** One authenticated participant. No RunContext, wallet, inventory writer or persistent data. */
final class PracticeSession implements ClassMoves.Scene {
    private static final float DRILL_HP = 20;
    private static final float GUARD_TEST = 4;
    final ServerPlayer actor;
    private final Hero hero;
    private final PracticeYard yard;
    private final BooleanSupplier lease;
    private final List<PracticeTarget> targets = new ArrayList<>(3);
    private final java.util.Map<PracticeTarget, Float> vitality = new java.util.IdentityHashMap<>();
    private PracticeMeter meter = new PracticeMeter();
    private Fighter fighter;
    private PracticeTarget focus;
    private Swing swing;
    private Strike scripted;
    private Ram charge;
    private Zone field;
    private long nextReset, nextBoard, lastTick = -1, testAt = -1, lastEffect, boardUntil;
    private float sampleHealth = 10;
    private boolean closed;

    private record Swing(PracticeTarget target, long tick, boolean critical) {}
    record Strike(PracticeTarget target, DamageSource source, PracticeMeter.Source kind,
                  float multiplier, boolean critical, boolean scripted) {}
    private record Zone(SpellMark.Kind kind, Vec3 point, long start) {}

    PracticeSession(ServerPlayer player, Hero hero, PracticeYard yard, BooleanSupplier lease) {
        this.actor = player;
        this.hero = hero;
        this.yard = yard;
        this.lease = lease;
        fighter = new Fighter(hero, Armory.starter(hero));
    }

    private long now() { return actor.level().getGameTime(); }
    private boolean equipped() {
        int selected = actor.getInventory().selected;
        return fighter.kit.intact(actor)
                && actor.getInventory().getItem(0).getComponentsPatch().isEmpty()
                && actor.getInventory().getItem(1).getComponentsPatch().isEmpty()
                && actor.getOffhandItem().getComponentsPatch().isEmpty()
                && (selected == 0 || selected == 1 && hero == RANGER)
                && actor.getMainHandItem().is(fighter.kit.select(selected).weapon());
    }

    private boolean allowed() {
        return !closed && yard.inside(actor.position()) && lease.getAsBoolean() && equipped();
    }

    boolean open() {
        if (!allowed()) return false;
        var level = actor.serverLevel();
        var stands = yard.stands();
        if (!stands.stream().allMatch(s -> s.present(level))) return false;
        boolean opened = false;
        try {
            for (var stand : stands) {
                var target = new PracticeTarget(this, stand);
                targets.add(target);
                if (!level.addFreshEntity(target)) return false;
            }
            focus = targets.getFirst();
            // Entering the yard must leave the stands free of text until the first action.
            opened = true;
            return true;
        } finally {
            if (!opened) close(false);
        }
    }

    boolean valid() {
        return allowed() && targets.size() == 3 && targets.stream().allMatch(t -> t.attached(this));
    }

    boolean owns(PracticeTarget target) { return targets.contains(target) && target.attached(this); }
    PracticeReport report() { return meter.report(now(), fighter.skills); }

    void close(boolean stopItem) {
        if (closed) return;
        closed = true;
        endActions(stopItem);
        targets.forEach(Entity::discard);
        targets.clear();
    }

    private void endActions(boolean stopItem) {
        // A transition can already have started after the lobby lease was revoked.
        if (stopItem && actor.isUsingItem() && Armory.owned(actor.getUseItem())) actor.stopUsingItem();
        charge = null;
        field = null;
        swing = null;
        scripted = null;
        testAt = -1;
        sampleHealth = 10;
        vitality.clear();
    }

    boolean reset() {
        if (now() < nextReset) return false;
        nextReset = now() + 10;
        endActions(true);
        fighter = new Fighter(hero, Armory.starter(hero));
        meter = new PracticeMeter();
        for (var target : targets) target.invulnerableTime = 0;
        describe("Новая серия");
        boardUntil = now() + 55;
        updateBoard();
        return true;
    }

    private void selectHand() {
        int hand = actor.getInventory().selected;
        if (hand != fighter.kit.selected()) fighter.kit = fighter.kit.select(hand);
    }

    private void describe(String feedback) {
        meter.effect(feedback);
        lastEffect = now();
        refresh();
    }

    private void refresh() {
        boardUntil = now() + 160;
        nextBoard = 0;
    }

    private boolean clear(PracticeTarget target, Vec3 to) {
        Vec3 eye = actor.getEyePosition();
        var hit = actor.level().clip(new ClipContext(eye, to, ClipContext.Block.COLLIDER,
                ClipContext.Fluid.NONE, actor));
        return hit.getType() == HitResult.Type.MISS || target.stand().contains(hit.getBlockPos());
    }

    @Override public boolean visible(Mob mob) {
        return mob instanceof PracticeTarget target && owns(target)
                && clear(target, target.position().add(0, 1.15, 0));
    }

    @Override public List<Mob> around(Vec3 position, double radius) {
        return targets.stream().filter(t -> t.distanceToSqr(position) <= radius * radius && visible(t))
                .map(Mob.class::cast).toList();
    }

    @Override public List<Hit> line(Vec3 end) {
        var eye = actor.getEyePosition();
        List<Hit> hits = new ArrayList<>(3);
        for (var target : targets) {
            if (!owns(target)) continue;
            var box = target.getBoundingBox();
            if (box.contains(eye)) continue;
            box.clip(eye, end).filter(at -> clear(target, at)).ifPresent(at -> hits.add(new Hit(target, at)));
        }
        hits.sort(Comparator.comparingDouble(h -> h.point().distanceToSqr(eye)));
        return hits;
    }

    private boolean aimed(PracticeTarget target, double reach) {
        var hits = line(actor.getEyePosition().add(actor.getLookAngle().scale(reach)));
        return !hits.isEmpty() && hits.getFirst().mob() == target;
    }

    boolean pointingAt(PracticeTarget target) {
        return aimed(target, Math.min(4.5, actor.entityInteractionRange()));
    }

    boolean melee(Entity entity) {
        return entity instanceof PracticeTarget target && pointingAt(target)
                && (hero == WARRIOR || hero == RANGER && actor.getInventory().selected == 1);
    }

    void swing(PracticeTarget target, boolean critical) {
        swing = new Swing(target, now(), critical);
    }

    Strike take(PracticeTarget target, DamageSource source) {
        if (source == null || source.getDirectEntity() != actor || !source.is(DamageTypes.PLAYER_ATTACK)
                || !valid() || !owns(target)) return null;
        if (scripted != null) {
            if (scripted.target != target || scripted.source != source) return null;
            var accepted = scripted;
            scripted = null;
            return accepted;
        }
        if (swing == null || swing.target != target || swing.tick != now() || !melee(target)) return null;
        boolean critical = swing.critical;
        swing = null;
        float multiplier = hero == WARRIOR ? fighter.skills.outgoing(1) : fighter.hunt(target.getUUID(), now());
        return new Strike(target, source, WEAPON, multiplier, critical, false);
    }

    private void deliver(Mob mob, float damage, PracticeMeter.Source kind) {
        if (!(mob instanceof PracticeTarget target) || !visible(target) || scripted != null) return;
        var source = actor.damageSources().playerAttack(actor);
        float multiplier = kind == PASSIVE ? 1 : fighter.hunt(target.getUUID(), now());
        scripted = new Strike(target, source, kind, multiplier, false, true);
        try {
            target.hurt(source, damage);
        } finally {
            scripted = null;
        }
    }

    @Override public void strike(Mob target, float damage, boolean primary) {
        deliver(target, damage, FIRST);
    }

    @Override public void shot(Mob target, float damage) {
        deliver(target, damage, WEAPON);
    }

    boolean shoot(VolleyItem weapon) {
        selectHand();
        return ClassMoves.shoot(this, actor, fighter, weapon);
    }

    void confirm(PracticeTarget target, Strike hit, float actual) {
        long tick = now();
        focus = target;
        meter.hit(tick, hit.kind, actual, hit.multiplier, hit.critical);
        CombatCues.impact(actor, target, hero, hit.critical);
        if (tick >= fighter.nextFeedback) {
            CombatCues.confirmed(actor, hero, hit.critical);
            fighter.nextFeedback = tick + 3;
        }
        refresh();
        if (hit.kind == PASSIVE) return;
        if (!hit.scripted) fighter.skills = fighter.skills.hit();
        if (hit.critical) describe("Критический удар");
        if (hero == WARRIOR && hit.multiplier > 1) describe("Закалённый · усиленный удар");
        boolean overload = fighter.hit(target.getUUID(), tick);
        if (hero == RANGER) describe("Охотник · серия " + fighter.hunter(tick));
        if (overload) {
            meter.proc();
            describe("Перегрузка · взрыв");
            Targeting.circle(actor.serverLevel(), target.position(), 2.5, ParticleTypes.ELECTRIC_SPARK);
            for (var other : around(target.position(), 2.5)) deliver(other, MAGE.value("blast"), PASSIVE);
        }
        if (hero == PRIEST) {
            // A completed practice health bar exercises Grace without a death, real heal or kill credit.
            float left = vitality.getOrDefault(target, DRILL_HP) - actual;
            if (left <= 0) {
                vitality.remove(target);
                meter.proc();
                healSample(PRIEST.value("grace"), true);
                describe("Благодать · учебное лечение");
            } else vitality.put(target, left);
        }
    }

    boolean cast(int slot) {
        selectHand();
        if (!ClassMoves.cast(this, actor, fighter, slot)) return false;
        meter.cast(slot);
        if (slot == 0) {
            describe(hero == MAGE ? "Метеор · до удара " + PracticeBoard.number(MAGE.ticks("delay") / 20d) + " с" : hero.first);
        } else {
            if (hero == WARRIOR || hero == RANGER) {
                testAt = now() + (hero == WARRIOR ? 24 : 6);
                describe(hero == WARRIOR ? "Бастион · поднимите щит" : "Ускользание · перекат");
            } else {
                describe(hero == MAGE ? "Ледяное кольцо · контроль" : "Освящение · учебный круг");
            }
        }
        updateBoard();
        return true;
    }

    @Override public void ram(Ram ram) { charge = ram; }
    @Override public void taunt(Mob mob, long until) { meter.control(); }

    @Override public void freeze(Mob mob, Hero source) {
        meter.control();
        describe(source == MAGE ? "Ледяное кольцо · заморозка" : "Таран · оглушение");
        Targeting.circle(actor.serverLevel(), mob.position(), .55,
                source == MAGE ? ParticleTypes.SNOWFLAKE : ParticleTypes.CRIT);
    }

    @Override public void zone(SpellMark.Kind kind, Vec3 point) {
        field = new Zone(kind, point, now());
    }

    private void healSample(float amount, boolean grace) {
        float gain = Math.min(amount, DRILL_HP - sampleHealth);
        sampleHealth += gain;
        meter.heal(gain, grace);
        if (gain > 0) refresh();
    }

    private void pulses(long tick) {
        if (field == null) return;
        var center = field.point;
        long age = tick - field.start;
        if (field.kind == SpellMark.Kind.METEOR) {
            int delay = MAGE.ticks("delay");
            if (age >= delay) {
                field = null;
                actor.serverLevel().sendParticles(ParticleTypes.EXPLOSION, center.x, center.y, center.z,
                        2, .3, .3, .3, 0);
                var victims = around(center, MAGE.value("impactRadius"));
                describe(victims.isEmpty() ? "Метеор · мимо" : "Метеор · удар");
                for (var t : victims) deliver(t, MAGE.value("power"), FIRST);
            } else if (age % 3 == 0) {
                Targeting.trail(actor.serverLevel(), center.add(0, 5 * (1 - (double)age / delay), 0),
                        center, ParticleTypes.LAVA);
            }
        } else if (age >= PRIEST.ticks("duration")) {
            field = null;
        } else if (age % SpellMark.Kind.SANCTUARY.period() == 0) {
            double r = PRIEST.value("radius");
            Targeting.circle(actor.serverLevel(), center, r, ParticleTypes.HAPPY_VILLAGER);
            if (actor.distanceToSqr(center) <= r * r) healSample(PRIEST.value("pulse"), false);
        }
    }

    /** Test the real shield facing and guard window, without hurting a lobby player. */
    private void guard(long tick) {
        if (testAt < 0 || tick < testAt) return;
        testAt = -1;
        if (!visible(focus) || actor.distanceToSqr(focus) > 64) {
            describe("Проверка защиты · вне досягаемости");
            return;
        }
        if (hero == WARRIOR && actor.isDamageSourceBlocked(actor.damageSources().mobAttack(focus))) {
            meter.block(GUARD_TEST);
            fighter.skills = fighter.skills.block();
            describe("Блок · следующий удар усилен");
        } else if (hero == RANGER && fighter.skills.guarding(tick)) {
            meter.dodge();
            describe("Ускользание · удар обходится стороной");
        } else {
            float remaining = fighter.skills.incoming(GUARD_TEST, tick);
            describe("Учебный удар · " + PracticeBoard.number(remaining) + " из 4");
        }
    }

    void tick() {
        long tick = now();
        if (tick == lastTick) return;
        lastTick = tick;
        if (swing != null && swing.tick != tick) swing = null;
        if (charge != null) {
            if (charge.advance(actor.position(), tick)) ClassMoves.ramContact(this, actor, charge);
            else charge = null;
        }
        guard(tick);
        pulses(tick);
        if (tick >= nextBoard) updateBoard();
    }

    private void updateBoard() {
        long tick = now();
        nextBoard = tick + 4;
        String board = "";
        if (boardUntil > 0 && (tick < boardUntil || actor.isShiftKeyDown())) {
            // Area spells can hit several stands. Prefer the one the participant is looking at.
            var aim = line(actor.getEyePosition().add(actor.getLookAngle().scale(16)));
            if (!aim.isEmpty()) focus = (PracticeTarget) aim.getFirst().mob();
            if (tick < boardUntil || !aim.isEmpty())
                board = PracticeBoard.text(hero, report(), tick - lastEffect < 55);
        }
        for (var target : targets) target.board(target == focus ? board : "");
    }
}
