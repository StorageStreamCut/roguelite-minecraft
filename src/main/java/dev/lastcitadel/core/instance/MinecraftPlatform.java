package dev.lastcitadel.core.instance;

import dev.lastcitadel.TidewatchLobby;
import com.mojang.logging.LogUtils;
import dev.lastcitadel.api.WorldContentManifest;
import dev.lastcitadel.api.WorldContentManifest.*;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.instance.ArenaObjects.Address;
import dev.lastcitadel.core.net.Payloads;
import dev.lastcitadel.core.profile.PlayerReturn;
import dev.lastcitadel.core.run.Platform;
import dev.lastcitadel.core.run.RunEngine;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.function.BiConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.core.instance.RoomPlacement.pos;

/** All world data is confined to the logical server. Each generation owns its lease and objects. */
public final class MinecraftPlatform implements Platform, AutoCloseable {
    public static final ResourceKey<Level> DIMENSION = ResourceKey.create(Registries.DIMENSION, id("arena"));
    public static final ResourceKey<Level> TIDEWATCH = ResourceKey.create(Registries.DIMENSION, TidewatchLobby.DIMENSION);
    private static final Address LOBBY = new Address(NONE, -1);

    private final ServerLevel level;
    private final ServerLevel lobbyLevel;
    private final AreaPool pool;
    private final WorldContentManifest world;
    private final boolean shortRun;
    private final BiConsumer<ServerPlayer, Marker> onLobbySpawn;
    private final Map<Address, Space> spaces = new HashMap<>();
    private final Map<UUID, Space> occupied = new HashMap<>();
    private Space lobby;

    public MinecraftPlatform(MinecraftServer server, Rules rules, WorldContentManifest world, boolean shortRun,
                             BiConsumer<ServerPlayer, Marker> onLobbySpawn) {
        this(java.util.Objects.requireNonNull(server.getLevel(DIMENSION), "Missing lastcitadel:arena"),
                rules, AreaLedger.open(server), world, shortRun, onLobbySpawn);
    }

    MinecraftPlatform(ServerLevel level, Rules rules, AreaLedger ledger, WorldContentManifest world,
                      boolean shortRun, BiConsumer<ServerPlayer, Marker> onLobbySpawn) {
        this.level = level;
        Plans.validate(world);
        this.world = world;
        lobbyLevel = TidewatchLobby.STRUCTURE.equals(world.lobby().structure())
                ? java.util.Objects.requireNonNull(level.getServer().getLevel(TIDEWATCH), "Missing lastcitadel:tidewatch")
                : level;
        this.shortRun = shortRun;
        this.onLobbySpawn = onLobbySpawn;
        pool = new AreaPool(level, rules, ledger);
    }

    @Override public Optional<ServerLevel> level() { return Optional.of(level); }
    @Override public Optional<ServerPlayer> player(UUID id) {
        return Optional.ofNullable(level.getServer().getPlayerList().getPlayer(id));
    }
    @Override public void publish(UUID id, View view) { player(id).ifPresent(p -> Payloads.send(p, view)); }
    @Override public long nextSeed() { return level.getRandom().nextLong(); }

    public void tick(RunEngine engine) {
        pool.tick();
        if (lobby == null) pool.lobby(world, lobbyLevel).ifPresent(area -> lobby = new Space(LOBBY, area));
        for (var space : spaces.values()) {
            if (space.status() == Status.READY) space.objects.tick();
        }
        for (var id : List.copyOf(occupied.keySet())) {
            var p = player(id).orElse(null);
            var space = occupied.get(id);
            if (p == null || space == null || !engine.joined(id)) continue;
            if (p.isSpectator() && p.getCamera() != p && !space.objects.owns(p.getCamera())
                    && occupied.get(p.getCamera().getUUID()) != space) p.setCamera(p);
            if (!space.inside(p)) {
                if (space != lobby && !p.isSpectator() && p.getY() < space.floor) engine.lethal(id);
                if (!space.place(p, p.isSpectator() ? Life.SPECTATING_DEAD : Life.ALIVE)) {
                    p.connection.disconnect(Component.literal("Не удалось вернуть игрока в границы Цитадели"));
                }
            }
        }
    }

    public void disconnected(UUID id) { occupied.remove(id); }
    public boolean ready() { return lobby != null && lobby.status() == Status.READY; }

    @Override public boolean enter(UUID id) {
        var p = player(id).orElse(null);
        if (!ready() || p == null || p.level() == level || p.level() == lobbyLevel
                || !PlayerReturn.begin(p)) return false;
        try {
            lobby(id);
            return true;
        } catch (RuntimeException error) {
            exit(id);
            throw error;
        }
    }

    @Override public void lobby(UUID id) {
        var p = player(id).orElseThrow();
        PlayerReturn.resetForLobby(p);
        if (!ready() || !lobby.move(id, Life.ALIVE)) throw new IllegalStateException("Cannot enter lobby");
        // The placed marker includes the world coordinates and content tag. Re-read the
        // profile after every arrival, including reconnects and the end of a run.
        try {
            onLobbySpawn.accept(p, lobby.area.plan().spawnMarker());
        } catch (RuntimeException error) {
            // A decoration failure must not undo the transfer or strand a returning player.
            LogUtils.getLogger().error("Last Citadel lobby appearance failed for {}", id, error);
        }
    }

    @Override public void exit(UUID id) {
        player(id).ifPresent(PlayerReturn::restore);
        occupied.remove(id);
    }

    @Override public void spectator(UUID id) {
        var p = player(id).orElseThrow();
        p.stopUsingItem();
        p.setCamera(p);
        p.setHealth(Math.max(1, p.getHealth()));
        p.setGameMode(GameType.SPECTATOR);
        p.setDeltaMovement(Vec3.ZERO);
        p.clearFire();
        p.resetFallDistance();
    }

    @Override public boolean nearLobby(UUID id, MarkerType type) { return ready() && lobby.near(id, type); }

    @Override public Optional<Arena> reserve(UUID run, int node, long seed, NodeType kind,
                                              WorldContentManifest manifest, Entry entry) {
        var address = new Address(run, node, entry);
        if (run.equals(NONE) || node < 0 || spaces.containsKey(address)) return Optional.empty();
        return pool.dungeon(manifest, kind, seed, shortRun, entry).map(area -> {
            LogUtils.getLogger().info("Last Citadel run={} node={} kind={} seed={} slot={} rooms={} entry={}",
                    run, node, kind, seed, area.slot(), area.plan().rooms().size(), entry);
            return new Space(address, area);
        });
    }

    /** Only an already opened, occupied Tidewatch can issue its placed marker. No loading from a lease check. */
    public Marker trainingMarker(ServerPlayer player) {
        if (lobby == null || !lobby.opened || lobby.failed || lobby.released || occupied.get(player.getUUID()) != lobby
                || player.level().dimension() != TIDEWATCH || !lobby.inside(player)) return null;
        return lobby.training;
    }

    static Marker takeTrainingMarker(List<Marker> markers) {
        var training = markers.stream().filter(m -> m.type() == MarkerType.TRAINING).toList();
        markers.removeIf(m -> m.type() == MarkerType.TRAINING);
        if (training.size() != 1) return null;
        var marker = training.getFirst();
        return marker.at() != null && "training".equals(marker.tag()) ? marker : null;
    }

    public boolean portal(RunEngine engine, ServerPlayer player, BlockHitResult hit) {
        UUID id = player.getUUID();
        if (lobby == null || occupied.get(id) != lobby || player.level() != lobbyLevel
                || !lobby.area.lease().permanent() || !engine.joined(id) || !ready()) return false;
        var marker = lobby.objects.apertureHit(player, hit);
        if (marker.isEmpty()) return false;
        engine.interact(id, NONE, -1, marker.get());
        return true;
    }

    public boolean interact(RunEngine engine, ServerPlayer player, Entity target) {
        var space = occupied.get(player.getUUID());
        if (space == null || !space.objects.owns(target)) return false;
        space.objects.clicked(player, target).ifPresent(marker ->
                engine.interact(player.getUUID(), space.address.runId(), space.address.node(), marker));
        return true;
    }

    public void death(RunEngine engine, Entity entity, Entity killer) {
        if (entity.level() != level || !ArenaObjects.tagged(entity)) return;
        for (var space : spaces.values()) {
            if (!space.objects.owns(entity)) continue;
            UUID id = killer instanceof ServerPlayer p && occupied.get(p.getUUID()) == space ? p.getUUID() : NONE;
            engine.death(space.address.runId(), space.address.node(), entity.getUUID(), id);
            return;
        }
    }

    public boolean belongs(ServerPlayer p, Entity entity) {
        var area = occupied.get(p.getUUID());
        return area != null && area != lobby && area.inside(p) && area.objects.owns(entity);
    }

    public static boolean transientObject(Entity entity) { return ArenaObjects.tagged(entity); }

    @Override public void close() {
        List.copyOf(spaces.values()).forEach(Space::release);
        occupied.clear();
        pool.stop();
    }

    static boolean teleport(ServerPlayer p, ServerLevel level, Vec3 feet, float yaw) {
        return teleport(p, level, feet, yaw, 0);
    }

    private static boolean teleport(ServerPlayer p, ServerLevel level, Vec3 feet, float yaw, float pitch) {
        p.teleportTo(level, feet.x, feet.y, feet.z, yaw, pitch);
        if (p.level() != level || p.position().distanceToSqr(feet) > .01) return false;
        // Same-dimension teleports don't reset the connection's movement baseline.
        // The client may acknowledge and step before the next connection tick.
        p.connection.resetPosition();
        p.setDeltaMovement(Vec3.ZERO);
        p.resetFallDistance();
        return true;
    }

    private final class Space implements Arena {
        private final Address address;
        private final AreaPool.Area area;
        private final ArenaObjects objects;
        private final int floor;
        private Marker training;
        private boolean opened;
        private boolean failed;
        private boolean released;
        private boolean routing;

        Space(Address address, AreaPool.Area area) {
            this.address = address;
            this.area = area;
            this.objects = new ArenaObjects(area.level(), area.lease(), address);
            floor = rooms().stream().mapToInt(r -> r.min().y()).min().orElseThrow();
            spaces.put(address, this);
        }

        @Override public Status status() {
            if (released || failed) return Status.FAILED;
            var status = area.lease().status();
            if (status == Status.READY && !opened) {
                try {
                    var markers = new ArrayList<Marker>();
                    for (var room : rooms()) for (var marker : room.markers()) {
                        var role = room.template().role();
                        if (marker.type() == MarkerType.OBJECTIVE && role != Role.OBJECTIVE
                                && role != Role.MINIBOSS && role != Role.FINAL_BOSS) continue;
                        markers.add(marker);
                    }
                    if (address.equals(LOBBY) && area.lease().permanent()) training = takeTrainingMarker(markers);
                    objects.open(markers);
                    opened = true;
                    if (area.lease().permanent())
                        LogUtils.getLogger().info("Last Citadel lobby ready structure={} dimension={} spawn={} markers={} chunks={}",
                                world.lobby().structure(), area.level().dimension().location(), area.plan().spawn(),
                                markers.size(), area.lease().tickets());
                } catch (RuntimeException ex) {
                    failed = true;
                    objects.close();
                    LogUtils.getLogger().error("Cannot bind Last Citadel markers {}", address, ex);
                    return Status.FAILED;
                }
            }
            return status;
        }
        @Override public List<PlacedRoom> rooms() { return area.plan().rooms(); }
        boolean inside(ServerPlayer p) { return p.level() == area.level() && area.lease().contains(p.blockPosition()); }

        @Override public boolean move(UUID member, Life life) {
            var p = player(member).orElse(null);
            if (p == null || !PlayerReturn.pending(p) || status() != Status.READY) return false;
            return place(p, life);
        }

        private boolean place(ServerPlayer p, Life life) {
            BlockPos start = pos(area.plan().spawn());
            if (life == Life.REVIVING) {
                for (var entry : occupied.entrySet()) {
                    if (entry.getValue() != this || entry.getKey().equals(p.getUUID())) continue;
                    var friend = player(entry.getKey()).orElse(null);
                    if (friend != null && !friend.isSpectator() && inside(friend) && area.lease().safe(friend.blockPosition())) {
                        start = friend.blockPosition();
                        break;
                    }
                }
            }
            if (!area.lease().safe(start)) return false;
            var feet = Vec3.atBottomCenterOf(start);
            p.setCamera(p);
            p.stopRiding();
            p.stopUsingItem();
            var mode = life == Life.SPECTATING_DEAD ? GameType.SPECTATOR : GameType.ADVENTURE;
            p.setGameMode(mode);
            if (p.gameMode.getGameModeForPlayer() != mode) return false;
            boolean island = area.lease().permanent();
            if (!teleport(p, area.level(), feet, island ? TidewatchLobby.YAW : facing(start),
                    island ? TidewatchLobby.PITCH : 0)) return false;
            occupied.put(p.getUUID(), this);
            return true;
        }

        private float facing(BlockPos from) {
            Point target = area.plan().entryTarget();
            return (float) Math.toDegrees(Math.atan2(from.getX() - target.x(), target.z() - from.getZ()));
        }

        @Override public boolean near(UUID member, MarkerType marker) {
            return occupied.get(member) == this && player(member).filter(p -> objects.near(p, marker)).isPresent();
        }
        @Override public boolean bind(Entity entity) { return objects.bind(entity); }
        @Override public boolean owns(UUID id) { return objects.owns(id); }
        @Override public boolean present(UUID id) { return objects.present(id); }
        @Override public Set<UUID> mobs() { return objects.mobs(); }

        @Override public void marketExit() { objects.marketExit(pos(area.plan().spawn())); }

        @Override public void portals(Set<UUID> members) {
            if (!routing) {
                objects.beginRouting();
                routing = true;
            }
            for (var member : members) {
                if (occupied.get(member) != this) continue;
                player(member).ifPresent(p -> {
                    if (!objects.ensurePortal(p, () -> move(member, Life.ALIVE)))
                        throw new IllegalStateException("No accessible route portal in " + address);
                });
            }
        }
        @Override public void closePortals() { objects.clearStations(); }

        @Override public void release() {
            if (released) return;
            released = true;
            spaces.remove(address, this);
            occupied.values().removeIf(space -> space == this);
            objects.close();
            pool.release(area);
        }
    }
}
