package dev.lastcitadel.core.instance;

import dev.lastcitadel.StationFocus;
import dev.lastcitadel.TidePortal;
import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.api.WorldContentManifest.Point;
import dev.lastcitadel.core.run.Platform.Entry;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.api.Contract.NONE;
import static dev.lastcitadel.core.instance.RoomPlacement.pos;

/** Transient objects of one generation. Serialized tags identify orphans, never grant ownership. */
final class ArenaObjects implements AutoCloseable {
    private static final String OWNER = "lastcitadel:arena_object";
    private static final double REACH_SQR = StationFocus.REACH * StationFocus.REACH;
    record Address(UUID runId, int node, Entry entry) {
        Address(UUID runId, int node) { this(runId, node, Entry.NODE); }
    }
    private record Station(Marker marker, Interaction hit, Entity label) {}

    private final ServerLevel level;
    private final RoomLease lease;
    private final Address address;
    private final Map<UUID, Entity> bound = new HashMap<>();
    private final Map<UUID, Station> stations = new HashMap<>();
    private final Map<UUID, Station> routes = new HashMap<>();
    // The Tidewatch marker owns no entity. In-run route stations keep their independent UUIDs.
    private Marker aperture;
    private boolean closed;

    ArenaObjects(ServerLevel level, RoomLease lease, Address address) {
        this.level = level;
        this.lease = lease;
        this.address = address;
    }

    static boolean tagged(Entity entity) {
        return !(entity instanceof Player) && entity.getPersistentData().contains(OWNER);
    }

    boolean bind(Entity entity) {
        if (closed || entity == null || entity instanceof Player || entity.isRemoved() || entity.level() != level
                || entity.isAddedToLevel() || !lease.contains(entity.blockPosition()) || tagged(entity)
                || level.getEntity(entity.getUUID()) != null || bound.containsKey(entity.getUUID())) return false;
        var tag = new CompoundTag();
        tag.putUUID("run", address.runId());
        tag.putInt("node", address.node());
        entity.getPersistentData().put(OWNER, tag);
        bound.put(entity.getUUID(), entity);
        return true;
    }

    boolean owns(UUID id) { return bound.containsKey(id); }
    boolean owns(Entity entity) { return bound.get(entity.getUUID()) == entity; }
    boolean present(UUID id) {
        Entity entity = bound.get(id);
        return entity != null && entity.isAlive() && level.getEntity(id) == entity;
    }
    Set<UUID> mobs() {
        return bound.values().stream().filter(Mob.class::isInstance).map(Entity::getUUID)
                .filter(this::present).collect(java.util.stream.Collectors.toUnmodifiableSet());
    }

    void open(List<Marker> markers) {
        for (Marker m : markers) {
            if (m.type() == MarkerType.PORTAL && address.runId().equals(NONE) && lease.permanent()) {
                if (aperture != null || address.node() != -1 || !m.equals(TidewatchLobby.portal())
                        || !lease.safe(pos(m.at())) || !TidePortal.intact(level, pos(m.at())))
                    throw new IllegalStateException("Missing or invalid PORTAL/kingdom in Tidewatch");
                aperture = m;
                continue;
            }
            String title = switch (m.type()) {
                case PORTAL -> address.runId().equals(NONE) ? "Портал" : null;
                case BARRACKS -> "Казармы · класс";
                case ARMORY -> "Оружейная";
                case TAVERN -> "Таверна";
                case RELICS -> "Хранитель реликвий";
                case TAILOR -> "Портной";
                case CHALLENGES -> "Доска испытаний";
                case EXIT -> "Вернуться в мир";
                case MERCHANT -> ""; // The world shelf is anchored to the unlabelled target.
                case EVENT -> "Событие";
                case CHEST -> "Сундук";
                case REST -> "Отдых";
                case OBJECTIVE -> "Цель";
                default -> null;
            };
            if (title != null) station(m, title);
        }
    }

    // Interaction is a non-living, non-colliding vanilla hit target. The label has no hitbox.
    private Station station(Marker marker, String title) {
        var feet = Vec3.atBottomCenterOf(pos(marker.at()));
        var hit = EntityType.INTERACTION.create(level);
        var label = title.isEmpty() ? null : EntityType.TEXT_DISPLAY.create(level);
        if (hit == null || (!title.isEmpty() && label == null) || !lease.safe(pos(marker.at())))
            throw new IllegalStateException("Unavailable station at " + marker);
        var box = hit.saveWithoutId(new CompoundTag());
        box.putFloat("height", 1.65f);
        box.putFloat("width", 1.0f);
        hit.load(box);
        hit.setPos(feet);
        if (marker.type() == MarkerType.MERCHANT) StationFocus.MERCHANT.mark(hit);
        if (marker.type() == MarkerType.PORTAL && !address.runId().equals(NONE)) StationFocus.ROUTE.mark(hit);
        if (label != null) {
            var text = label.saveWithoutId(new CompoundTag());
            text.putString("billboard", "center");
            var caption = Component.literal("[" + title + "]").withColor(0xFFDC94);
            text.putString("text", Component.Serializer.toJson(caption, level.registryAccess()));
            text.putInt("background", 0xD91B142E);
            label.load(text);
            label.setPos(feet.add(0, 1.35, 0));
        }
        if (!bind(hit) || !level.addFreshEntity(hit)
                || (label != null && (!bind(label) || !level.addFreshEntity(label)))) {
            remove(hit);
            if (label != null) remove(label);
            throw new IllegalStateException("Cannot create station at " + marker);
        }
        var station = new Station(marker, hit, label);
        stations.put(hit.getUUID(), station);
        return station;
    }

    private boolean reachable(ServerPlayer p, Station station) {
        var hit = station.hit();
        return p.level() == level && p.isAlive() && !p.isSpectator() && present(hit.getUUID())
                && p.distanceToSqr(hit) <= REACH_SQR
                && (station.marker().type() == MarkerType.MERCHANT
                        ? StationFocus.counterVisible(p, hit) : p.hasLineOfSight(hit));
    }

    Optional<Marker> clicked(ServerPlayer p, Entity target) {
        var station = stations.get(target.getUUID());
        return station != null && station.hit() == target && reachable(p, station)
                ? Optional.of(station.marker()) : Optional.empty();
    }

    Optional<Marker> apertureHit(ServerPlayer p, BlockHitResult claimed) {
        if (claimed == null || aperture == null || !eligibleForPortal(p)
                || !lease.contains(p.blockPosition()) || !lease.safe(pos(aperture.at()))) return Optional.empty();
        return TidePortal.aimed(p, pos(aperture.at()), claimed) ? Optional.of(aperture) : Optional.empty();
    }

    boolean near(ServerPlayer p, MarkerType type) {
        if (type == MarkerType.PORTAL && aperture != null)
            return eligibleForPortal(p) && lease.contains(p.blockPosition()) && lease.safe(pos(aperture.at()))
                    && TidePortal.near(p, pos(aperture.at()));
        return stations.values().stream().anyMatch(s -> s.marker().type() == type && reachable(p, s));
    }

    private boolean eligibleForPortal(ServerPlayer player) {
        return !closed && player.level() == level && player.isAlive() && !player.isSpectator();
    }

    boolean ensurePortal(ServerPlayer player, java.util.function.BooleanSupplier returnToEntry) {
        if (!eligibleForPortal(player)) return false;
        // Only a missing landing may trigger relocation. Never promote a spectator to adventure mode.
        return portal(player) || (returnToEntry.getAsBoolean() && portal(player));
    }

    boolean portal(ServerPlayer player) {
        if (!eligibleForPortal(player)) return false;
        var old = routes.get(player.getUUID());
        if (old != null && reachable(player, old)) return true;
        var gate = stations.values().stream()
                .filter(s -> s.marker().type() == MarkerType.PORTAL && reachable(player, s))
                .findFirst().orElseGet(() -> placePortal(player));
        if (gate == null) return false;
        routes.put(player.getUUID(), gate);
        // A rejoin can put the player back at the start, far from the original gate.
        if (old != null && !routes.containsValue(old)) remove(old);
        return true;
    }

    /** Put the live exit beside the counter, never between the spawn and the merchant. */
    void marketExit(BlockPos spawn) {
        var counter = stations.values().stream().filter(s -> s.marker().type() == MarkerType.MERCHANT)
                .findFirst().orElseThrow().hit().blockPosition();
        boolean alongX = Math.abs(counter.getX() - spawn.getX()) > Math.abs(counter.getZ() - spawn.getZ());
        var side = alongX ? Direction.SOUTH : Direction.EAST;
        for (int step : new int[]{2, -2, 1, -1}) {
            var spot = counter.relative(side, step);
            if (lease.safe(spot) && lease.safe(counter.relative(side, Integer.signum(step)))) {
                route(spot);
                return;
            }
        }
        // The entry landing is guaranteed by the room plan even in narrow custom stalls.
        route(spawn);
    }

    private Station route(BlockPos spot) {
        var point = new Point(spot.getX(), spot.getY(), spot.getZ());
        return station(new Marker(MarkerType.PORTAL, point, ""), "");
    }

    /** Retain the gate just clicked when the shop gives way to the route map. */
    void beginRouting() {
        for (var s : List.copyOf(stations.values())) if (s.marker().type() != MarkerType.PORTAL) remove(s);
    }

    private Station placePortal(ServerPlayer player) {
        var here = player.blockPosition();
        var facing = player.getDirection();
        var candidates = List.of(here.relative(facing, 2), here.relative(facing),
                here.relative(facing.getClockWise()), here.relative(facing.getCounterClockWise()),
                here.relative(facing.getOpposite()), here);
        // Prefer the current floor. A kill may arrive in mid-jump, on steps or during knockback.
        for (int dy : new int[]{0, -1, -2, -3, -4, 1}) for (BlockPos column : candidates) {
            var spot = column.above(dy);
            if (player.distanceToSqr(Vec3.atBottomCenterOf(spot)) > REACH_SQR || !lease.safe(spot)) continue;
            var gate = route(spot);
            if (reachable(player, gate)) return gate;
            remove(gate);
        }
        return null;
    }

    void effects() {
        for (var s : stations.values()) {
            var hit = s.hit();
            boolean gate = s.marker().type() == MarkerType.PORTAL;
            if (gate && address.runId().equals(NONE)) continue; // Readiness is party-specific.
            level.sendParticles(gate ? ParticleTypes.PORTAL : ParticleTypes.END_ROD, hit.getX(),
                    hit.getY() + .6, hit.getZ(), gate ? 12 : 1, .2, .4, .2, gate ? .25 : .008);
        }
    }

    private void remove(Entity entity) {
        if (bound.remove(entity.getUUID(), entity) && !entity.isRemoved()) entity.discard();
    }

    private void remove(Station s) {
        stations.remove(s.hit().getUUID());
        remove(s.hit());
        if (s.label() != null) remove(s.label());
    }

    void clearStations() {
        aperture = null;
        routes.clear();
        List.copyOf(stations.values()).forEach(this::remove);
    }

    void tick() {
        // Keep ownership through LivingDeathEvent, then retire disappeared or escaped entities.
        for (var e : List.copyOf(bound.values())) {
            if (e.isRemoved() || e.level() != level || !lease.contains(e.blockPosition())) remove(e);
        }
        if (level.getGameTime() % 10 == 0) effects();
    }

    @Override public void close() {
        closed = true;
        clearStations();
        List.copyOf(bound.values()).forEach(this::remove);
    }
}
