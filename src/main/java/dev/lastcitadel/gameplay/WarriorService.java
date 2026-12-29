package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.ServerBridge;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.*;
import dev.lastcitadel.api.Gameplay.*;
import dev.lastcitadel.api.RunContext;
import java.util.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.item.ItemStack;
import static dev.lastcitadel.api.Contract.*;

public final class WarriorService implements ClassService, CombatService {
    static final ResourceLocation CLASS = id("warrior"), SWORD = id("sword_shield");
    private record Key(UUID run, UUID player) {}
    private final Map<Key, Warrior> states = new HashMap<>();

    public List<ClassDef> catalog() {
        return List.of(new ClassDef(new Display(CLASS, "Воин",
                "Меч и щит. Таран оглушает врагов, Бастион защищает и привлекает их внимание.",
                id("textures/gui/warrior.png")), List.of(SWORD)));
    }

    public boolean canSelect(UUID player, ResourceLocation type) {
        return player != null && !NONE.equals(player) && CLASS.equals(type);
    }

    private boolean valid(RunContext node, UUID player) {
        return node.active() && node.members().contains(player) && node.alive(player)
                && CLASS.equals(node.classId(player));
    }

    public boolean start(RunContext node, UUID player) {
        if (!valid(node, player)) return false;
        ServerPlayer actor = node.player(player).orElse(null);
        if (actor == null || actor.getInventory().selected != 0 || !actor.getMainHandItem().isEmpty() || !actor.getOffhandItem().isEmpty()) return false;
        if (states.putIfAbsent(new Key(node.runId(), player), Warrior.START) != null) return false;
        actor.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(Armory.SWORD.get()));
        actor.setItemInHand(InteractionHand.OFF_HAND, new ItemStack(Armory.SHIELD.get()));
        return true;
    }

    public boolean ability(RunContext node, UUID player, int slot) {
        if (!valid(node, player) || !node.type().combat()) return false;
        Key key = new Key(node.runId(), player);
        Warrior state = states.get(key);
        ServerPlayer actor = node.player(player).orElse(null);
        if (state == null || actor == null || actor.level() != node.level().orElse(null)) return false;
        long tick = actor.level().getGameTime();
        Warrior next = state.cast(slot, tick);
        if (next == state) return false;
        var forward = actor.getForward().multiply(1, 0, 1).normalize();
        if (slot == 0 && forward.lengthSqr() < .9) return false;
        states.put(key, next);
        if (slot == 0) {
            actor.setDeltaMovement(forward.scale(1.25));
            actor.hurtMarked = true;
        }
        double range = slot == 0 ? 3 : 8;
        for (Mob target : actor.level().getEntitiesOfClass(Mob.class, actor.getBoundingBox().inflate(range))) {
            if (!node.owns(target.getUUID()) || !target.isAlive() || target.distanceToSqr(actor) > range * range
                    || !actor.hasLineOfSight(target)) continue;
            if (slot == 1) {
                taunts.put(target, new Taunt(actor, tick + Warrior.GUARD));
                target.setTarget(actor);
            } else if (target.position().subtract(actor.position()).normalize().dot(forward) > .65) {
                target.knockback(1, -forward.x, -forward.z);
                stunned.put(target, tick + 30);
                target.getNavigation().stop();
                target.setTarget(null);
                target.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                        net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN, 30, 9));
            }
        }
        return true;
    }

    public CombatSnapshot snapshot(RunContext node, UUID player) {
        var actor = node.player(player).orElse(null);
        var state = states.get(new Key(node.runId(), player));
        if (state == null || actor == null) return CombatSnapshot.EMPTY_COMBAT;
        long tick = actor.level().getGameTime();
        List<ResourceLocation> effects = new ArrayList<>();
        if (state.guarding(tick)) effects.add(id("bastion"));
        if (state.hardened()) effects.add(id("hardened"));
        return new CombatSnapshot(Math.min(actor.getHealth(), actor.getMaxHealth()), actor.getMaxHealth(),
                actor.getMainHandItem().is(Armory.AXE.get()) ? AXE : SWORD, state.ramLeft(tick), state.bastionLeft(tick), effects);
    }

    private static final ResourceLocation AXE = id("battle_axe");
    private final Set<Key> axes = new HashSet<>();
    private final Map<Key, Copy> pending = new HashMap<>();
    private record Copy(Key owner, Warrior state, boolean axe) implements Memento {}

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
        Taunt taunt = taunts.get(enemy);
        if (taunt == null) return;
        if (tick >= taunt.until || !taunt.actor.isAlive() ||
                ServerBridge.current(taunt.actor).filter(node -> node.active() && node.owns(enemy.getUUID())
                        && node.alive(taunt.actor.getUUID())).isEmpty()) {
            taunts.remove(enemy);
            return;
        }
        event.setNewAboutToBeSetTarget(taunt.actor);
    }

    WarriorService() { NeoForge.EVENT_BUS.register(this); }
    void stop() { NeoForge.EVENT_BUS.unregister(this); }

    public Memento capture(RunContext node, UUID player) {
        Key key = new Key(node.runId(), player);
        return pending.computeIfAbsent(key, k -> new Copy(k, states.get(k), axes.contains(k)));
    }

    public boolean restore(RunContext node, UUID player, Memento saved, double hp) {
        Key key = new Key(node.runId(), player);
        if (!(saved instanceof Copy copy) || pending.get(key) != copy || copy.state == null
                || !node.active() || !(hp > 0 && hp <= 1) || !node.members().contains(player)) return false;
        var actor = node.player(player).orElse(null);
        if (actor == null) return false;
        pending.remove(key);
        states.put(key, copy.state);
        if (copy.axe) axes.add(key); else axes.remove(key);
        actor.setHealth((float)(hp * actor.getMaxHealth()));
        return true;
    }

    public boolean switchWeapon(RunContext node, UUID player, int slot) {
        if (slot != 0 && slot != 1 || !valid(node,player)) return false;
        var actor = node.player(player).orElse(null);
        if (actor == null || !states.containsKey(new Key(node.runId(),player))) return false;
        if (slot == 1 && !axes.contains(new Key(node.runId(),player))) return false;
        var inventory = actor.getInventory();
        if (!inventory.getItem(slot).is(slot == 0 ? Armory.SWORD.get() : Armory.AXE.get())) return false;
        inventory.selected = slot;
        actor.connection.send(new net.minecraft.network.protocol.game.ClientboundSetCarriedItemPacket(slot));
        return true;
    }

    public boolean equip(RunContext node, UUID player, ResourceLocation weapon) {
        var key = new Key(node.runId(),player);
        if (!AXE.equals(weapon) || !valid(node,player) || !states.containsKey(key) || axes.contains(key)) return false;
        var actor = node.player(player).orElse(null);
        if (actor == null || !actor.getInventory().getItem(1).isEmpty()) return false;
        actor.getInventory().setItem(1,new ItemStack(Armory.AXE.get()));
        axes.add(key);
        return switchWeapon(node,player,1);
    }

    public boolean upgrade(RunContext node, UUID player, ResourceLocation upgrade) { return false; }
    public Optional<UUID> spawnCarrier(RunContext node, UUID soul) { return Optional.empty(); }

    @SubscribeEvent public void blocked(LivingShieldBlockEvent event) {
        if (!event.getBlocked() || event.getBlockedDamage() <= 0
                || !(event.getEntity() instanceof ServerPlayer actor)) return;
        var source = event.getDamageSource().getEntity();
        ServerBridge.current(actor).ifPresent(run -> {
            if (source != null && run.owns(source.getUUID()) && valid(run,actor.getUUID()))
                states.computeIfPresent(new Key(run.runId(),actor.getUUID()), (k,w) -> w.block());
        });
    }

    @SubscribeEvent public void damage(LivingDamageEvent.Pre event) {
        if (event.getEntity() instanceof ServerPlayer actor) {
            ServerBridge.current(actor).ifPresent(run -> {
                if (!valid(run,actor.getUUID())) return;
                Warrior state = states.get(new Key(run.runId(),actor.getUUID()));
                if (state == null) return;
                if (event.getSource().getEntity() instanceof ServerPlayer other && run.members().contains(other.getUUID()))
                    event.setNewDamage(0);
                else event.setNewDamage(state.incoming(event.getNewDamage(),actor.level().getGameTime()));
            });
        } else if (event.getSource().getDirectEntity() instanceof ServerPlayer actor && event.getNewDamage()>0) {
            ServerBridge.current(actor).ifPresent(run -> {
                if (valid(run,actor.getUUID()) && run.owns(event.getEntity().getUUID()))
                    states.computeIfPresent(new Key(run.runId(),actor.getUUID()), (k,w) -> {
                        event.setNewDamage(w.outgoing(event.getNewDamage()));
                        return w.hit();
                    });
            });
        }
    }

    public void cleanup(UUID run, UUID player) {
        var key = new Key(run,player);
        states.remove(key);
        pending.remove(key);
        axes.remove(key);
        taunts.values().removeIf(t -> t.actor.getUUID().equals(player));
    }
}
