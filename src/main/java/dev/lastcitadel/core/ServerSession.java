package dev.lastcitadel.core;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.ServerBridge;
import dev.lastcitadel.core.instance.MinecraftPlatform;
import dev.lastcitadel.core.profile.PlayerReturn;
import dev.lastcitadel.core.profile.ProfileData;
import dev.lastcitadel.core.run.RunEngine;
import dev.lastcitadel.gameplay.PracticeRange;
import java.io.IOException;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.neoforged.bus.api.EventPriority;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.TriState;
import net.neoforged.neoforge.event.entity.item.ItemTossEvent;
import net.neoforged.neoforge.event.entity.living.LivingDeathEvent;
import net.neoforged.neoforge.event.entity.living.LivingDropsEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.ItemEntityPickupEvent;
import net.neoforged.neoforge.event.entity.player.PlayerContainerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import net.neoforged.neoforge.event.entity.player.PlayerXpEvent;
import net.neoforged.neoforge.event.level.BlockEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import static dev.lastcitadel.api.Contract.*;

/** Per logical server. No static player or arena state survives an integrated world change. */
public final class ServerSession implements AutoCloseable {
    private final MinecraftServer server;
    private final MinecraftPlatform platform;
    private final RunEngine engine;
    private final PracticeLoans practice;

    public ServerSession(MinecraftServer server, Gameplay game, boolean shortRun) throws IOException {
        this.server = server;
        var rules = Rules.load(server.getResourceManager());
        var profiles = ProfileData.open(server);
        var worlds = game.content().worlds();
        var key = worlds.containsKey(KINGDOM) ? KINGDOM : worlds.keySet().stream().sorted().findFirst().orElseThrow();
        platform = new MinecraftPlatform(server, rules, worlds.get(key), shortRun,
                (player, spawn) -> game.lobby(player, spawn, profiles.read(player.getUUID())));
        practice = new PracticeLoans(server, platform::trainingMarker, PracticeRange.of(game).orElse(null));
        engine = new RunEngine(platform, rules, profiles, game, shortRun, practice);
        NeoForge.EVENT_BUS.register(this);
        ServerBridge.install(server, engine::current);
    }

    public void handle(ServerPlayer player, Intent in) {
        if (player.server != server || !server.isSameThread()) throw new IllegalStateException("Invalid server thread");
        if (server.getPlayerList().getPlayer(player.getUUID()) != player) return;
        engine.request(player.getUUID(), in);
    }

    public boolean joined(UUID id) { return engine.joined(id); }

    public void connected(ServerPlayer p) {
        if (server == p.server) engine.connect(p.getUUID(), p.getGameProfile().getName());
    }

    @SubscribeEvent public void clonePlayer(PlayerEvent.Clone event) {
        if (event.getOriginal() instanceof ServerPlayer previous && joined(previous)
                && event.getEntity() instanceof ServerPlayer next) {
            practice.close(previous);
            PlayerReturn.respawn(previous, next);
        }
    }

    @SubscribeEvent public void changedWorld(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getEntity() instanceof ServerPlayer p && p.server == server) practice.close(p);
    }

    @SubscribeEvent public void container(PlayerContainerEvent.Open event) {
        if (event.getEntity() instanceof ServerPlayer p && p.server == server) practice.close(p);
    }

    @SubscribeEvent public void logout(PlayerEvent.PlayerLoggedOutEvent event) {
        if (event.getEntity() instanceof ServerPlayer p && p.server == server) {
            engine.disconnect(p.getUUID());
            platform.disconnected(p.getUUID());
        }
    }

    @SubscribeEvent public void tick(ServerTickEvent.Post event) {
        if (event.getServer() != server) return;
        platform.tick(engine);
        engine.tick();
    }

    private boolean joined(Entity entity) {
        return entity instanceof ServerPlayer p && p.server == server && engine.joined(p.getUUID());
    }

    private boolean frozen(ServerPlayer p) {
        return engine.current(p.getUUID()).isEmpty() || engine.frozen(p.getUUID());
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public void hurt(LivingIncomingDamageEvent event) {
        var attacker = event.getSource().getEntity();
        var target = event.getEntity();
        if (target instanceof ServerPlayer p && joined(p)) {
            if (event.getSource().is(DamageTypes.STARVE) || frozen(p)
                    || attacker instanceof Player || attacker != null && !platform.belongs(p, attacker))
                event.setCanceled(true);
        } else if (attacker instanceof ServerPlayer p && joined(p) && (frozen(p) || !platform.belongs(p, target))
                && !practice.permitsDamage(p, target, event.getSource())) {
            event.setCanceled(true);
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public void death(LivingDeathEvent event) {
        var entity = event.getEntity();
        if (entity instanceof ServerPlayer p) {
            // B may have cancelled this already. Cover lobby, void and other unhandled lethal damage.
            if (joined(p) && engine.lethal(p.getUUID())) {
                if (p.getHealth() <= 0) p.setHealth(1);
                event.setCanceled(true);
            }
        } else platform.death(engine, entity, event.getSource().getEntity());
    }

    @SubscribeEvent public void drops(LivingDropsEvent event) {
        if (event.getEntity().level() == server.getLevel(MinecraftPlatform.DIMENSION)
                && MinecraftPlatform.transientObject(event.getEntity())) event.setCanceled(true);
    }

    @SubscribeEvent public void attack(AttackEntityEvent event) {
        if (event.getEntity() instanceof ServerPlayer p && joined(p)
                && (frozen(p) || !platform.belongs(p, event.getTarget()))
                && !practice.permitsAttack(p, event.getTarget())) event.setCanceled(true);
    }

    @SubscribeEvent public void breakBlock(BlockEvent.BreakEvent event) {
        if (joined(event.getPlayer())) event.setCanceled(true);
    }

    @SubscribeEvent public void placeBlock(BlockEvent.EntityPlaceEvent event) {
        if (joined(event.getEntity())) event.setCanceled(true);
    }

    @SubscribeEvent public void block(PlayerInteractEvent.RightClickBlock event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || !joined(player)) return;
        event.setUseBlock(TriState.FALSE);
        if (event.getHand() == InteractionHand.MAIN_HAND && platform.portal(engine, player, event.getHitVec())) {
            event.setCancellationResult(InteractionResult.SUCCESS);
            event.setCanceled(true);
        }
    }

    @SubscribeEvent public void pickup(ItemEntityPickupEvent.Pre event) {
        if (joined(event.getPlayer())) event.setCanPickup(TriState.FALSE);
    }

    @SubscribeEvent public void xp(PlayerXpEvent.PickupXp event) {
        if (joined(event.getEntity())) event.setCanceled(true);
    }

    @SubscribeEvent public void toss(ItemTossEvent event) {
        if (!joined(event.getPlayer())) return;
        event.setCanceled(true);
        // ItemTossEvent fires AFTER removal. Return exactly the detached stack.
        var stack = event.getEntity().getItem();
        event.getPlayer().getInventory().add(stack);
        event.getPlayer().inventoryMenu.sendAllDataToRemote();
    }

    @SubscribeEvent public void interact(PlayerInteractEvent.EntityInteract event) {
        if (event.getEntity() instanceof ServerPlayer p && joined(p)) {
            if (practice.owns(p, event.getTarget())) return;
            if (event.getHand() == InteractionHand.MAIN_HAND) platform.interact(engine, p, event.getTarget());
            event.setCancellationResult(InteractionResult.SUCCESS);
            event.setCanceled(true);
        }
    }

    @Override public void close() {
        NeoForge.EVENT_BUS.unregister(this);
        try { engine.stop(); }
        finally {
            ServerBridge.clear();
            platform.close();
        }
    }
}
