package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.function.BooleanSupplier;
import java.util.function.Function;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.*;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import static dev.lastcitadel.api.Contract.id;

/**
 * Opt-in, server-thread range. A owns lobby membership, class selection and equipment custody.
 * Neither a client packet nor proximity alone creates a session. No run is manufactured here.
 */
public final class PracticeRange {
    static final ResourceKey<Level> TIDEWATCH = ResourceKey.create(Registries.DIMENSION, id("tidewatch"));
    private final Map<ServerPlayer, PracticeSession> visitors = new IdentityHashMap<>();
    private final ResourceKey<Level> dimension;
    private final Function<ServerPlayer, Optional<RunContext>> current;

    PracticeRange(ResourceKey<Level> dimension, Function<ServerPlayer, Optional<RunContext>> current) {
        this.dimension = dimension;
        this.current = current;
        NeoForge.EVENT_BUS.register(this);
    }

    /** The caller keeps the returned service only for the lifetime of this Gameplay instance. */
    public static Optional<PracticeRange> of(Gameplay game) {
        return game instanceof KingdomGameplay kingdom ? Optional.of(kingdom.practice) : Optional.empty();
    }

    /** Item identities only. Empty secondary and offhand slots are represented by null. */
    public record Kit(Item primary, Item secondary, Item offhand) {}

    public static Optional<Kit> kit(ResourceLocation selectedClass) {
        var hero = Hero.find(selectedClass);
        if (hero == null) return Optional.empty();
        var kit = Armory.starter(hero);
        return Optional.of(new Kit(kit.primary(), kit.secondary(), kit.shield()));
    }

    private boolean eligible(ServerPlayer player) {
        return player != null && player.server.isSameThread() && player.level().dimension().equals(dimension)
                && player.isAlive() && !player.isRemoved() && !player.isSpectator()
                && current.apply(player).isEmpty();
    }

    /**
     * Marker is absolute, issued by the server's placed lobby. The lease must check the same
     * lobby, selected class and absence of a pending transition on every invocation.
     */
    public boolean open(ServerPlayer player, Marker marker, ResourceLocation selectedClass, BooleanSupplier lease) {
        if (!eligible(player) || visitors.containsKey(player) || marker == null
                || marker.type() != MarkerType.TRAINING || !"training".equals(marker.tag())
                || marker.at() == null || lease == null) return false;
        var hero = Hero.find(selectedClass);
        if (hero == null) return false;
        var yard = new PracticeYard(Court.pos(marker.at()));
        var session = new PracticeSession(player, hero, yard, () -> eligible(player) && lease.getAsBoolean());
        if (!session.open()) return false;
        visitors.put(player, session);
        return true;
    }

    private PracticeSession active(ServerPlayer p) {
        if (p == null || !p.server.isSameThread()) return null;
        var session = visitors.get(p);
        if (session == null) return null;
        if (session.valid()) return session;
        close(p);
        return null;
    }

    public Optional<PracticeReport> report(ServerPlayer player) {
        return Optional.ofNullable(active(player)).map(PracticeSession::report);
    }

    public boolean ability(ServerPlayer player, int slot) {
        var session = active(player);
        return session != null && session.cast(slot);
    }

    public boolean reset(ServerPlayer player) {
        var session = active(player);
        return session != null && session.reset();
    }

    public void close(ServerPlayer player) {
        if (player == null || !player.server.isSameThread()) return;
        var session = visitors.remove(player);
        if (session != null) session.close(player.level().dimension().equals(dimension)
                && current.apply(player).isEmpty());
    }

    /** Narrow predicates for A's guards. A must still check lobby ownership and input state. */
    public boolean permitsAttack(ServerPlayer player, Entity target) {
        var session = active(player);
        return session != null && session.melee(target);
    }

    public boolean permitsDamage(ServerPlayer player, Entity target, DamageSource source) {
        var session = active(player);
        return session != null && resolving(session, target, source);
    }

    private static boolean resolving(PracticeSession session, Entity target, DamageSource source) {
        return target instanceof PracticeTarget dummy && session.owns(dummy)
                && dummy.resolving(source) && source.getDirectEntity() == session.actor;
    }

    public boolean owns(ServerPlayer player, Entity target) {
        var session = active(player);
        return session != null && target instanceof PracticeTarget dummy && session.owns(dummy);
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public void attack(AttackEntityEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer p)) return;
        var session = active(p);
        if (session != null && !session.melee(event.getTarget())
                || event.getTarget() instanceof PracticeTarget dummy && !dummy.broadcastToPlayer(p))
            event.setCanceled(true);
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public void windup(CriticalHitEvent event) {
        if (event.getEntity() instanceof ServerPlayer p && event.getTarget() instanceof PracticeTarget dummy) {
            var session = active(p);
            if (session != null && session.melee(dummy)) session.swing(dummy, event.isCriticalHit());
        }
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public void protect(LivingIncomingDamageEvent event) {
        if (event.getEntity() instanceof ServerPlayer p && active(p) != null) {
            event.setCanceled(true);
        } else if (event.getSource().getEntity() instanceof ServerPlayer actor) {
            var session = active(actor);
            if (session != null && !resolving(session, event.getEntity(), event.getSource())) event.setCanceled(true);
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public void startUse(LivingEntityUseItemEvent.Start event) { fire(event); }
    @SubscribeEvent public void hold(LivingEntityUseItemEvent.Tick event) { fire(event); }

    private void fire(LivingEntityUseItemEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer p) || !visitors.containsKey(p)
                || !(event.getItem().getItem() instanceof VolleyItem weapon)) return;
        var session = active(p);
        if (session != null && !session.shoot(weapon)) {
            if (event instanceof LivingEntityUseItemEvent.Start start) start.setCanceled(true);
            if (event instanceof LivingEntityUseItemEvent.Tick tick) tick.setCanceled(true);
        }
    }

    @SubscribeEvent public void changedWorld(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getEntity() instanceof ServerPlayer p) close(p);
    }

    @SubscribeEvent public void logout(PlayerEvent.PlayerLoggedOutEvent event) {
        if (event.getEntity() instanceof ServerPlayer p) close(p);
    }

    @SubscribeEvent public void tick(ServerTickEvent.Post event) {
        for (var player : List.copyOf(visitors.keySet())) {
            if (player.server != event.getServer()) continue;
            var session = active(player);
            if (session != null) session.tick();
        }
    }

    void stop() {
        List.copyOf(visitors.keySet()).forEach(this::close);
        NeoForge.EVENT_BUS.unregister(this);
    }
}
