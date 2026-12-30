package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay.*;
import dev.lastcitadel.api.RunContext;
import java.util.*;
import java.util.function.Function;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import net.neoforged.neoforge.event.entity.player.CriticalHitEvent;
import net.neoforged.neoforge.event.entity.living.*;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.gameplay.Hero.*;
import static dev.lastcitadel.gameplay.Targeting.*;

public final class Heroes implements ClassService, CombatService {
    private record Key(UUID run, UUID player) {}
    private record Copy(Key owner, Fighter fighter) implements Memento {}
    private record Arena(UUID run, int node) {
        Arena(RunContext node) { this(node.runId(), node.nodeId()); }
    }
    private static final class Combat {
        boolean eventBattle;
        final Fields fields = new Fields();
        final Map<UUID,Ram> rams = new HashMap<>();
        final Map<UUID,Swing> swings = new HashMap<>();
        final Set<UUID> kills = new HashSet<>();
    }

    // Programmatic hits use playerAttack for attribution too. They must never claim a pending
    // vanilla swing, consume Hardened or apply a weapon's direct-hit multiplier twice.
    private final Set<net.minecraft.world.damagesource.DamageSource> scriptedHits =
            Collections.newSetFromMap(new IdentityHashMap<>());
    private final Map<Key,ServerPlayer> actors = new HashMap<>();
    private final Map<Key,Fighter> states = new HashMap<>();
    private final Map<Key,Copy> pending = new HashMap<>();
    private final Map<Arena,Combat> encounters = new HashMap<>();
    private final SoulGuards souls = new SoulGuards();
    private final Function<ServerPlayer, Optional<RunContext>> current;

    Heroes(Function<ServerPlayer, Optional<RunContext>> current) {
        this.current = current;
        NeoForge.EVENT_BUS.register(this);
    }

    public List<ClassDef> catalog() { return CATALOG; }
    public boolean canSelect(UUID player, ResourceLocation type) {
        return player != null && !NONE.equals(player) && Hero.find(type) != null;
    }

    private Fighter live(RunContext node, UUID player) {
        var key = new Key(node.runId(), player);
        var f = states.get(key);
        return f != null && f.hero.key.equals(node.classId(player)) && !pending.containsKey(key)
                && node.members().contains(player) && node.alive(player) ? f : null;
    }

    Fighter participant(RunContext node, UUID player) {
        if (!node.active() || node.type() != NodeType.EVENT) return null;
        var f = live(node,player);
        var p = node.player(player).orElse(null);
        return f != null && p != null && p.isAlive() && p.level()==node.level().orElse(null)
                && f.kit.intact(p) ? f : null;
    }

    void beginEventBattle(RunContext node) {
        if (node.type()==NodeType.EVENT && node.active()) combat(node).eventBattle = true;
    }

    private boolean fighting(RunContext node) {
        if (node.type().combat()) return true;
        var arena = encounters.get(new Arena(node));
        return node.type()==NodeType.EVENT && arena!=null && arena.eventBattle;
    }

    private Fighter ready(RunContext node, ServerPlayer p) {
        if (!node.active() || !fighting(node) || !p.isAlive() || p.level() != node.level().orElse(null)
                || node.player(p.getUUID()).orElse(null) != p) return null;
        var f = live(node, p.getUUID());
        return f != null && f.kit.intact(p) && p.getMainHandItem().is(f.kit.weapon()) ? f : null;
    }

    public boolean start(RunContext node, UUID player) {
        if (!node.active() || !node.members().contains(player) || !node.alive(player)
                || !canSelect(player, node.classId(player))) return false;
        var actor = node.player(player).orElse(null);
        var key = new Key(node.runId(), player);
        if (actor == null || actor.level() != node.level().orElse(null) || states.containsKey(key)
                || !actor.getInventory().getItem(0).isEmpty() || !actor.getInventory().getItem(1).isEmpty()
                || !actor.getOffhandItem().isEmpty()) return false;
        var hero = Hero.find(node.classId(player));
        var kit = Armory.starter(hero);
        if (!kit.restore(actor)) return false;
        actors.put(key, actor);
        states.put(key, new Fighter(hero, kit));
        return true;
    }

    public CombatSnapshot snapshot(RunContext node, UUID player) {
        var actor = node.player(player).orElse(null);
        var f = states.get(new Key(node.runId(), player));
        if (f == null || actor == null) return CombatSnapshot.EMPTY_COMBAT;
        long tick = actor.level().getGameTime();
        List<ResourceLocation> effects = new ArrayList<>();
        f.build.effects(effects);
        if (f.skills.guarding(tick)) effects.add(id(f.hero == WARRIOR ? "bastion" : "dodge"));
        if (f.skills.hardened()) effects.add(id("hardened"));
        if (f.mark != null && f.markUntil > tick) effects.add(id("marked"));
        if (f.hunter(tick) > 0) effects.add(id("hunter_" + f.hunter(tick)));
        if (f.magicHits > 0) effects.add(id("overload_" + f.magicHits));
        return new CombatSnapshot(Math.min(actor.getHealth(), actor.getMaxHealth()), actor.getMaxHealth(),
                BuiltInRegistries.ITEM.getKey(f.kit.weapon()), f.skills.firstLeft(tick), f.skills.secondLeft(tick), effects);
    }

    public Memento capture(RunContext node, UUID player) {
        var key = new Key(node.runId(), player);
        if (!states.containsKey(key)) throw new IllegalStateException("No active combat state");
        disconnected(node, player);
        return pending.computeIfAbsent(key, k -> new Copy(k, states.get(k).copy()));
    }

    public boolean restore(RunContext node, UUID player, Memento saved, double hp) {
        var key = new Key(node.runId(), player);
        if (!(saved instanceof Copy copy) || pending.get(key) != copy || !node.active()
                || !(hp > 0 && hp <= 1) || !node.members().contains(player)) return false;
        var actor = node.player(player).orElse(null);
        if (actor == null || actor.level() != node.level().orElse(null) || !copy.fighter.hero.key.equals(node.classId(player))
                || !copy.fighter.kit.restore(actor)) return false;
        pending.remove(key);
        actors.put(key, actor);
        states.put(key, copy.fighter.copy());
        copy.fighter.build.apply(actor);
        actor.setHealth((float)(hp * actor.getMaxHealth()));
        CombatCues.revived(actor);
        return true;
    }

    public boolean switchWeapon(RunContext node, UUID player, int slot) {
        if (slot != 0 && slot != 1 || !node.active()) return false;
        var actor = node.player(player).orElse(null);
        var f = live(node,player);
        if (actor == null || actor.level() != node.level().orElse(null) || f == null
                || slot == 1 && f.kit.secondary() == null || !f.kit.intact(actor)) return false;
        f.kit = f.kit.select(slot);
        f.kit.sync(actor);
        return true;
    }

    boolean has(RunContext node, UUID player, Gear gear) {
        var f = states.get(new Key(node.runId(), player));
        return f != null && (gear.item() == f.kit.primary() || gear.item() == f.kit.secondary());
    }

    public boolean equip(RunContext node, UUID player, ResourceLocation weapon) {
        var f = live(node, player);
        var g = Gear.find(weapon);
        if (f == null || g == null || g.hero != f.hero || g.tier == Tier.COMMON || has(node, player, g)
                || g.tier == Tier.UNIQUE && node.type() != NodeType.CHEST_GOLD
                || !node.active() && !node.type().chest() && node.type() != NodeType.MINIBOSS
                && node.type() != NodeType.EVENT) return false;
        var actor = node.player(player).orElse(null);
        if (actor == null || actor.level() != node.level().orElse(null) || !f.kit.intact(actor)) return false;
        // A ranger always retains the dagger. Everyone else keeps their starter in slot I.
        var next = f.hero == RANGER ? new Loadout(g.item(), f.kit.secondary(), null, 0)
                : new Loadout(f.kit.primary(), g.item(), f.kit.shield(), 1);
        replace(actor,f,next);
        return true;
    }

    static void replace(ServerPlayer actor, Fighter f, Loadout next) {
        actor.stopUsingItem();
        var previous = next.selected() == 0 ? f.kit.primary() : f.kit.secondary();
        if (previous != null) f.build.tempered.remove(Gear.of(previous));
        actor.getInventory().setItem(next.selected(), new ItemStack(next.weapon()));
        f.kit = next;
        f.clearMark(actor.serverLevel(),actor.getUUID());
        next.sync(actor);
    }

    boolean canLearn(RunContext node, UUID player, Talent talent) {
        var f = live(node, player);
        return f != null && f.build.canLearn(f.hero, talent);
    }

    float amount(RunContext node, UUID player, Talent talent) {
        var f = live(node, player);
        return f == null ? 0 : f.build.amount(talent);
    }

    public boolean upgrade(RunContext node, UUID player, ResourceLocation upgrade) {
        var f = live(node, player);
        if (f == null || !node.active() && !node.type().chest() && node.type() != NodeType.MINIBOSS
                && node.type() != NodeType.EVENT) return false;
        var actor = node.player(player).orElse(null);
        if (actor == null || actor.level() != node.level().orElse(null)
                || !f.build.learn(f.hero, Talent.find(upgrade))) return false;
        f.build.apply(actor);
        return true;
    }
    public Optional<UUID> spawnCarrier(RunContext node, UUID soul) {
        if (!pending.containsKey(new Key(node.runId(), soul))) return Optional.empty();
        return souls.spawn(node, soul);
    }

    EncounterHandler track(RunContext node, EncounterHandler task) {
        return souls.track(node, task, this);
    }

    private Combat combat(RunContext node) { return encounters.computeIfAbsent(new Arena(node), a -> new Combat()); }

    void kill(RunContext node, UUID entity, UUID killer) {
        if (!node.active() || !node.owns(entity) || !combat(node).kills.add(entity)) return;
        for (var member : node.members()) {
            var fighter = states.get(new Key(node.runId(), member));
            if (fighter != null) fighter.lost(entity);
        }
        var f = live(node, killer);
        if (f != null) f.skills = f.skills.accelerate((int)f.build.amount(Talent.MOMENTUM));
        if (f != null && f.hero == PRIEST)
            node.player(killer).filter(p -> p.isAlive() && p.level() == node.level().orElse(null))
                    .ifPresent(p -> Targeting.restoreHealth(p, PRIEST.value("grace")));
    }

    void tick(RunContext node) {
        var arena = encounters.get(new Arena(node));
        if (arena == null) return;
        for (var id : List.copyOf(arena.rams.keySet())) {
            var p = node.player(id).orElse(null);
            var ram = arena.rams.get(id);
            if (ram == null || p == null || ready(node, p) == null
                    || !ram.advance(p.position(), p.level().getGameTime())) arena.rams.remove(id);
            else ramContact(node, p, ram);
        }
        if (node.active()) arena.fields.tick(node, this);
    }

    void leave(RunContext node) {
        var arena = encounters.remove(new Arena(node));
        if (arena != null) arena.fields.clear();
        for (var member : node.members()) {
            node.player(member).ifPresent(ServerPlayer::stopUsingItem);
            resetTargets(node,member);
        }
        taunts.keySet().removeIf(m -> node.owns(m.getUUID()));
        stunned.keySet().removeIf(m -> node.owns(m.getUUID()));
    }

    @SubscribeEvent public void beforeTick(PlayerTickEvent.Pre event) {
        if (!(event.getEntity() instanceof ServerPlayer p)) return;
        current.apply(p).ifPresent(node -> {
            var f = live(node, p.getUUID());
            if (f == null) return;
            // Keep sprint available, below vanilla natural regeneration. A restores outside inventory and food.
            p.getFoodData().setFoodLevel(17);
            p.getFoodData().setExhaustion(0);
            if (f.kit.intact(p) && p.getInventory().selected != f.kit.selected()) f.kit.sync(p);
            if (!node.active() && p.isUsingItem() && Armory.owned(p.getUseItem())) p.stopUsingItem();
        });
    }

    private void resetTargets(RunContext node, UUID player) {
        var f = states.get(new Key(node.runId(),player));
        if (f != null && f.hero == RANGER) node.level().ifPresent(level -> f.resetTargets(level, player));
    }

    public void disconnected(RunContext node, UUID player) {
        resetTargets(node,player);
        node.player(player).ifPresent(ServerPlayer::stopUsingItem);
        var arena = encounters.get(new Arena(node));
        if (arena != null) {
            arena.fields.cancel(player);
            arena.rams.remove(player);
            arena.swings.remove(player);
        }
        taunts.values().removeIf(t -> t.actor.getUUID().equals(player));
    }

    public void reconnected(RunContext node, UUID player) {
        var f = live(node, player);
        if (f != null) node.player(player).ifPresent(p -> {
            actors.put(new Key(node.runId(), player), p);
            f.build.apply(p);
            if (f.kit.intact(p)) f.kit.sync(p);
        });
    }

    public void cleanup(UUID run, UUID player) {
        var key = new Key(run, player);
        var p = actors.remove(key);
        if (p != null) Build.clear(p);
        if (p != null && Armory.owned(p.getUseItem())) p.stopUsingItem();
        states.remove(key);
        pending.remove(key);
        taunts.values().removeIf(t -> t.actor.getUUID().equals(player));
        boolean last = states.keySet().stream().noneMatch(k -> k.run.equals(run));
        encounters.entrySet().removeIf(entry -> {
            if (!entry.getKey().run.equals(run)) return false;
            if (last) entry.getValue().fields.clear();
            else entry.getValue().fields.cancel(player);
            return last;
        });
    }

    void stop() {
        souls.stop();
        actors.values().forEach(Build::clear);
        actors.clear();
        states.clear();
        pending.clear();
        encounters.values().forEach(arena -> arena.fields.clear());
        encounters.clear();
        stunned.clear();
        taunts.clear();
        NeoForge.EVENT_BUS.unregister(this);
    }

    private record Taunt(ServerPlayer actor, long until) {}
    private final Map<Mob,Taunt> taunts = new WeakHashMap<>();
    private final Map<Mob,Long> stunned = new WeakHashMap<>();

    @SubscribeEvent public void focus(LivingChangeTargetEvent event) {
        if (!(event.getEntity() instanceof Mob enemy) || enemy.level().isClientSide()) return;
        long tick = enemy.level().getGameTime();
        if (stunned.getOrDefault(enemy,0L) > tick) {
            event.setNewAboutToBeSetTarget(null);
            return;
        }
        var actor = tauntTarget(enemy);
        if (actor != null) event.setNewAboutToBeSetTarget(actor);
    }

    // Altar attackers and ordinary target selection must agree on exactly when Bastion ends.
    ServerPlayer tauntTarget(Mob enemy) {
        var taunt = taunts.get(enemy);
        if (taunt == null) return null;
        var actor = taunt.actor;
        if (enemy.level().getGameTime() >= taunt.until || !actor.isAlive() || actor.isSpectator()
                || actor.level() != enemy.level() || current.apply(actor).filter(node -> node.active()
                && node.owns(enemy.getUUID()) && node.alive(actor.getUUID())
                && node.player(actor.getUUID()).orElse(null) == actor).isEmpty()) {
            taunts.remove(enemy);
            return null;
        }
        return actor;
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public void lethal(LivingDeathEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer actor)) return;
        current.apply(actor).ifPresent(run -> {
            var id = actor.getUUID();
            if (states.containsKey(new Key(run.runId(), id)) && run.alive(id) && run.revivals().lethal(id)) {
                event.setCanceled(true);
                // A may already have returned the player to the lobby on a wipe.
                if (actor.getHealth() <= 0) actor.setHealth(1);
            }
        });
    }

    public boolean ability(RunContext node, UUID player, int slot) {
        var p = node.player(player).orElse(null);
        var f = p == null ? null : ready(node, p);
        if (f == null) return false;
        long tick = p.level().getGameTime();
        Skills next = f.skills.cast(slot, tick, f.build.cooldown(slot));
        if (next == f.skills) return false;
        Vec3 forward = p.getLookAngle().multiply(1, 0, 1).normalize();
        if ((f.hero == WARRIOR && slot == 0 || f.hero == RANGER && slot == 1
                || f.hero == PRIEST && slot == 0) && forward.lengthSqr() < .9) return false;
        f.skills = next;
        var level = node.level().orElseThrow();
        var fields = combat(node).fields;
        switch (f.hero) {
            case WARRIOR -> {
                if (slot == 0) {
                    dash(p, forward, WARRIOR);
                    var ram = new Ram(p.position(), forward, tick);
                    combat(node).rams.put(player, ram);
                    ramContact(node, p, ram);
                    float wave = f.build.amount(Talent.WAVE);
                    if (wave > 0) {
                        circle(level,p.position(),5,ParticleTypes.SWEEP_ATTACK);
                        for (var target : around(node, p.position(),5))
                            if (p.hasLineOfSight(target)) strike(node,p,target,wave,false);
                    }
                } else {
                    for (Mob mob : around(node, p.position(), WARRIOR.value("radius"))) {
                        if (!p.hasLineOfSight(mob)) continue;
                        taunts.put(mob, new Taunt(p, tick + WARRIOR.ticks("duration")));
                        mob.setTarget(p);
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
                        for (var hit : line(node, p, end)) if (pierced.add(hit.mob().getUUID()))
                            strike(node, p, hit.mob(), RANGER.value("power"), true);
                    }
                }
            }
            case MAGE -> {
                if (slot == 0) {
                    var aim = end(p, p.getLookAngle(), 20);
                    var hits = line(node, p, aim);
                    var point = hits.isEmpty() ? aim : hits.getFirst().mob().position();
                    fields.add(node, p, SpellMark.Kind.METEOR, point);
                } else {
                    circle(level, p.position(), MAGE.value("radius"), ParticleTypes.SNOWFLAKE);
                    for (Mob mob : around(node, p.position(), MAGE.value("radius")))
                        if (p.hasLineOfSight(mob)) freeze(mob, MAGE);
                }
            }
            case PRIEST -> {
                if (slot == 1) {
                    fields.add(node, p, SpellMark.Kind.SANCTUARY, p.position());
                } else {
                    for (int i = -3; i <= 3; i++)
                        trail(level, p.getEyePosition(), end(p, forward.yRot(.2f * i), 8), ParticleTypes.END_ROD);
                    for (Mob mob : around(node, p.position(), 8)) {
                        if (p.hasLineOfSight(mob) && mob.position().subtract(p.position()).normalize().dot(forward) > .7)
                            strike(node, p, mob, PRIEST.value("power"), true);
                    }
                }
            }
        }
        CombatCues.cast(p, f.hero, slot);
        return true;
    }

    private void ramContact(RunContext node, ServerPlayer p, Ram ram) {
        var dir = ram.direction();
        var side = new Vec3(dir.z, 0, -dir.x).scale(WARRIOR.value("width"));
        var front = p.position().add(0, .7, 0).add(dir.scale(.55));
        trail(p.serverLevel(), front.subtract(side), front.add(side), ParticleTypes.CRIT);
        for (var mob : around(node, p.position(), WARRIOR.value("travel") + WARRIOR.value("reach"))) {
            if (!p.hasLineOfSight(mob) || !ram.contact(mob.getUUID(), mob.position())) continue;
            mob.knockback(1, -dir.x, -dir.z);
            freeze(mob, WARRIOR);
            CombatCues.impact(p, mob, WARRIOR, true);
        }
    }

    private void dash(ServerPlayer p, Vec3 direction, Hero hero) {
        p.setDeltaMovement(direction.scale(hero.value("impulse")));
        p.hurtMarked = true;
    }

    private void freeze(Mob mob, Hero source) {
        int duration = source == MAGE ? MAGE.ticks("duration") : WARRIOR.ticks("stun");
        long until = mob.level().getGameTime() + duration;
        if (stunned.getOrDefault(mob,0L) >= until) return;
        stunned.put(mob, until);
        if (mob instanceof Revenant enemy) enemy.control(until, source == MAGE);
        mob.getNavigation().stop();
        mob.setTarget(null);
        mob.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, duration, 9));
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public void startUse(LivingEntityUseItemEvent.Start event) {
        if (event.getEntity() instanceof ServerPlayer p && event.getItem().getItem() instanceof VolleyItem weapon)
            current.apply(p).ifPresent(node -> {
                if (!shoot(node, p, weapon)) event.setCanceled(true);
            });
    }

    @SubscribeEvent public void holding(LivingEntityUseItemEvent.Tick event) {
        if (event.getEntity() instanceof ServerPlayer p && event.getItem().getItem() instanceof VolleyItem weapon)
            current.apply(p).ifPresent(node -> {
                if (weapon.key.equals("arbalest")) {
                    if (ready(node, p) == null) event.setCanceled(true);
                } else if (!shoot(node, p, weapon)) event.setCanceled(true);
            });
    }

    private boolean shoot(RunContext node, ServerPlayer p, VolleyItem weapon) {
        Fighter f = ready(node, p);
        if (f == null || weapon != f.kit.weapon()) return false;
        long tick = p.level().getGameTime();
        if (tick < f.nextShot) return true;
        var spec = Balance.SHOTS.get(weapon.key);
        f.nextShot = tick + spec.interval();
        var eye = p.getEyePosition();
        var point = end(p, p.getLookAngle(), spec.range());
        var hits = line(node, p, point);
        if (!hits.isEmpty()) {
            var hit = hits.getFirst();
            point = hit.point();
            if (strike(node, p, hit.mob(), f.build.weapon(Gear.of(weapon),spec.damage()), true) && node.active()) {
                WeaponEffects.ranged(this, node, p, f, hit.mob(), combat(node).fields);
                float bounce = f.build.amount(Talent.RICOCHET);
                if (bounce > 0) WeaponEffects.chain(this, node, p, hit.mob(), 2, bounce);
            }
        }
        var level = p.serverLevel();
        trail(level, eye, point, f.hero == RANGER ? ParticleTypes.CRIT :
                f.hero == MAGE ? ParticleTypes.WITCH : ParticleTypes.END_ROD);
        level.playSound(null, p.blockPosition(), f.hero == RANGER ? SoundEvents.ARROW_SHOOT : SoundEvents.AMETHYST_BLOCK_HIT,
                SoundSource.PLAYERS, .65f, 1.25f);
        return true;
    }

    // Only the primary hit can advance a combo. Secondary explosions cannot trigger themselves.
    boolean strike(RunContext node, ServerPlayer p, Mob mob, float damage, boolean primary) {
        Fighter f = ready(node, p);
        if (f == null || !node.owns(mob.getUUID()) || !mob.isAlive()) return false;
        long tick = p.level().getGameTime();
        float hp = mob.getHealth();
        int previous = mob.invulnerableTime;
        // A server-rate-limited shot must not be swallowed by a previous shot's vanilla hurt window.
        mob.invulnerableTime = 0;
        var source = p.damageSources().playerAttack(p);
        scriptedHits.add(source);
        try {
            mob.hurt(source, damage * (primary ? f.hunt(mob.getUUID(), tick) : 1));
        } finally {
            scriptedHits.remove(source);
            mob.invulnerableTime = Math.max(previous, mob.invulnerableTime);
        }
        if (!primary || mob.getHealth() >= hp || !node.active()) return false;
        onHit(node, p, f, mob, false);
        boolean overload = f.hit(mob.getUUID(), tick);
        // Death can run inside hurt(), before hit() advances the series.
        if (!mob.isAlive()) f.lost(mob.getUUID());
        if (overload) {
            circle(p.serverLevel(), mob.position(), 2.5, ParticleTypes.ELECTRIC_SPARK);
            for (var other : around(node, mob.position(), 2.5))
                strike(node, p, other, MAGE.value("blast"), false);
        }
        return true;
    }

    // NeoForge emits this before Player.attack resets the attack strength timer.
    private record Swing(UUID target, long tick, boolean full, boolean critical) {}
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public void windup(CriticalHitEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer p)) return;
        current.apply(p).ifPresent(node -> {
            if (ready(node, p) == null || !node.owns(event.getTarget().getUUID())) return;
            combat(node).swings.put(p.getUUID(), new Swing(event.getTarget().getUUID(), p.level().getGameTime(),
                    p.getAttackStrengthScale(.5f) >= .9f, event.isCriticalHit()));
        });
    }

    @SubscribeEvent public void confirmed(LivingDamageEvent.Post event) {
        if (scriptedHits.contains(event.getSource())) return;
        if (!(event.getSource().getDirectEntity() instanceof ServerPlayer p)
                || !(event.getEntity() instanceof Mob mob) || event.getNewDamage() <= 0) return;
        current.apply(p).ifPresent(node -> {
            var f = ready(node, p);
            if (f == null || !node.owns(mob.getUUID())) return;
            var swing = combat(node).swings.remove(p.getUUID());
            if (swing == null || !swing.target.equals(mob.getUUID()) || swing.tick != p.level().getGameTime()) return;
            if (f.hero == RANGER && f.kit.weapon() == Armory.DAGGER.get()) {
                f.hit(mob.getUUID(), swing.tick);
                if (!mob.isAlive()) f.lost(mob.getUUID());
            }
            onHit(node, p, f, mob, swing.critical);
            if (swing.full) WeaponEffects.melee(this, node, p, f, mob);
        });
    }

    private void onHit(RunContext node, ServerPlayer p, Fighter f, Mob mob, boolean critical) {
        CombatCues.impact(p, mob, f.hero, critical);
        long now = p.level().getGameTime();
        if (now >= f.nextFeedback) {
            f.nextFeedback = now + 3;
            CombatCues.confirmed(p, f.hero, critical);
        }
        if (!mob.isAlive()) return;
        int slow = (int)f.build.amount(Talent.CHILL);
        if (slow > 0) mob.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, slow, 1));
        float bleed = f.build.amount(Talent.BLEED);
        if (critical && bleed > 0) combat(node).fields.bleed(p, mob, bleed);
    }

    @SubscribeEvent public void protect(LivingIncomingDamageEvent event) {
        if (event.getEntity() instanceof ServerPlayer victim) {
            current.apply(victim).ifPresent(run -> {
                Fighter f = states.get(new Key(run.runId(), victim.getUUID()));
                if (f == null) return;
                var source = event.getSource().getEntity();
                if (!run.alive(victim.getUUID()) || source instanceof ServerPlayer
                        || source instanceof Mob mob && (!run.owns(mob.getUUID()) || !run.active()
                        || stunned.getOrDefault(mob, 0L) > victim.level().getGameTime())
                        || f.hero == RANGER && f.skills.guarding(victim.level().getGameTime()))
                    event.setCanceled(true);
            });
        } else if (event.getSource().getEntity() instanceof ServerPlayer actor) {
            current.apply(actor).ifPresent(run -> {
                if (states.containsKey(new Key(run.runId(), actor.getUUID()))
                        && (ready(run, actor) == null || !run.owns(event.getEntity().getUUID()))) event.setCanceled(true);
            });
        }
    }

    @SubscribeEvent public void blocked(LivingShieldBlockEvent event) {
        if (!event.getBlocked() || event.getBlockedDamage() <= 0
                || !(event.getEntity() instanceof ServerPlayer actor)) return;
        var source = event.getDamageSource().getEntity();
        current.apply(actor).ifPresent(run -> {
            var f = ready(run, actor);
            if (f != null && source != null && run.owns(source.getUUID())) f.skills = f.skills.block();
        });
    }

    @SubscribeEvent public void damage(LivingDamageEvent.Pre event) {
        if (event.getEntity() instanceof ServerPlayer actor) {
            current.apply(actor).ifPresent(run -> {
                var f = live(run, actor.getUUID());
                if (f != null) event.setNewDamage(f.build.incoming(f.skills.incoming(event.getNewDamage(), actor.level().getGameTime())));
            });
        } else if (event.getSource().getDirectEntity() instanceof ServerPlayer actor && event.getNewDamage() > 0) {
            current.apply(actor).ifPresent(run -> {
                var f = ready(run, actor);
                if (f != null && run.owns(event.getEntity().getUUID())) {
                    var target = event.getEntity();
                    var arena = encounters.get(new Arena(run));
                    boolean direct = !scriptedHits.contains(event.getSource());
                    var swing = !direct || arena == null ? null : arena.swings.get(actor.getUUID());
                    float base = event.getNewDamage();
                    if (swing != null && swing.tick==actor.level().getGameTime() && swing.target.equals(target.getUUID())) {
                        base = f.build.weapon(Gear.of(f.kit.weapon()),base);
                        if (f.hero == RANGER && f.kit.weapon() == Armory.DAGGER.get())
                            base *= f.hunt(target.getUUID(), swing.tick);
                    }
                    event.setNewDamage(f.build.outgoing(direct ? f.skills.outgoing(base) : base,
                            target.getHealth() < target.getMaxHealth() / 2));
                    if (direct) f.skills = f.skills.hit();
                }
            });
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public void phaseBoundary(LivingDamageEvent.Pre event) {
        if (event.getEntity() instanceof Revenant mob && mob.healthFloor > 0)
            event.setNewDamage(Math.min(event.getNewDamage(), Math.max(0, mob.getHealth()-mob.healthFloor)));
    }
}
