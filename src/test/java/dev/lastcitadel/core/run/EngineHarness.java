package dev.lastcitadel.core.run;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.ProfileStore.Profile;
import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.api.WorldContentManifest;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.api.WorldContentManifest.PlacedRoom;
import dev.lastcitadel.api.WorldContentManifest.Point;
import dev.lastcitadel.api.WorldContentManifest.Role;
import dev.lastcitadel.api.WorldContentManifest.RoomTemplate;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.RulesFixture;
import dev.lastcitadel.core.instance.Plans;
import dev.lastcitadel.core.net.Payloads.Command;
import dev.lastcitadel.core.net.Payloads.Snapshot;
import dev.lastcitadel.core.profile.ProfileData;
import dev.lastcitadel.fixture.FixtureGameplay;
import io.netty.buffer.Unpooled;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.fixture.FixtureGameplay.TEST_CLASS;
import static org.junit.jupiter.api.Assertions.*;

final class EngineHarness implements Platform {
    final UUID a = uuid(1), b = uuid(2), c = uuid(3), d = uuid(4), e = uuid(5);
    final List<UUID> users = List.of(a,b,c,d,e);
    final Rules rules = RulesFixture.defaults();
    final Map<UUID, View> views = new HashMap<>();
    final ProfileData profiles;
    final List<Space> arenas = new ArrayList<>();
    final Map<UUID, Integer> starts = new HashMap<>();
    final Map<UUID, Integer> reconnects = new HashMap<>();
    final Map<UUID, UUID> carriers = new HashMap<>();
    final Set<UUID> inLobby = new HashSet<>();
    final Set<UUID> spectators = new HashSet<>();
    final Set<UUID> tooFar = new HashSet<>();
    final Map<UUID, Set<ResourceLocation>> cappedRewards = new HashMap<>();
    final RunEngine engine;
    final boolean shortRun;
    int grants, restores, cleanups, handlerCleanup;
    int guardCredit, guardCleanup, offerCalls;
    Runnable onReserve = () -> {};
    boolean separateRoom;
    boolean rejectGrant, failRestore, throwingTick, rejectReserve;
    Status nextStatus = Status.READY;
    long seed = 539;
    Gameplay.EncounterHandler event;
    final FixtureGameplay game = new FixtureGameplay() {
        public Map<ResourceLocation, WorldContentManifest> worlds() {
            if (!separateRoom) return super.worlds();
            var w = super.worlds().get(KINGDOM);
            var rooms = w.rooms().stream().map(t -> {
                if (t.role() != Role.MERCHANT && t.role() != Role.CHEST) return t;
                var markers = t.markers().stream().filter(m -> m.type() != MarkerType.ENEMY).toList();
                return new RoomTemplate(t.structure(), t.role(), t.size(), t.doors(), markers, t.tags());
            }).toList();
            return Map.of(KINGDOM, new WorldContentManifest(w.schema(), w.worldId(), w.lobby(), rooms));
        }
        public List<OfferDef> offers(RunContext r, UUID player) {
            offerCalls++;
            return super.offers(r, player);
        }
        public boolean start(RunContext r, UUID player) {
            starts.merge(player, 1, Integer::sum);
            return r.active() && r.alive(player) && super.start(r, player);
        }
        public void reconnected(RunContext r, UUID player) {
            reconnects.merge(player, 1, Integer::sum);
        }
        public boolean restore(RunContext r, UUID player, Memento state, double fraction) {
            if (failRestore) return false;
            restores++;
            return super.restore(r, player, state, fraction);
        }
        public Optional<UUID> spawnCarrier(RunContext r, UUID soul) {
            var id = UUID.randomUUID();
            carriers.put(soul, id);
            space(r.runId(), r.nodeId()).entities.add(id);
            return Optional.of(id);
        }
        public boolean equip(RunContext r, UUID player, ResourceLocation item) {
            if (rejectGrant) return false;
            grants++;
            return super.equip(r, player, item);
        }
        public boolean upgrade(RunContext r, UUID player, ResourceLocation item) {
            if (rejectGrant) return false;
            grants++;
            return super.upgrade(r, player, item);
        }
        public boolean eligible(RunContext r, UUID player, RewardDef reward) {
            return !cappedRewards.getOrDefault(player, Set.of()).contains(reward.display().id());
        }
        public void cleanup(UUID id, UUID player) {
            cleanups++;
            super.cleanup(id, player);
        }
        public EncounterHandler encounter(RunContext r) {
            if (event != null && r.type() == NodeType.EVENT) return event;
            var arena = space(r.runId(), r.nodeId());
            if (r.type() == NodeType.BATTLE && arena.entry == Entry.APPROACH) return new ObjectiveHandler() {
                final Set<UUID> guards = new HashSet<>();
                int kills;
                public void init(RunContext ctx) {
                    for (var room : ctx.rooms()) for (var marker : room.markers())
                        if (marker.type() == MarkerType.ENEMY && !marker.tag().equals("reserve"))
                            guards.add(UUID.randomUUID());
                    arena.entities.addAll(guards);
                }
                public void onDeath(UUID entity, UUID killer) {
                    if (!guards.remove(entity)) return;
                    kills++;
                    if (guardCredit > 0) assertTrue(r.wallet().credit(entity, guardCredit));
                }
                public void tick() { if (guards.isEmpty()) r.complete(); }
                public ObjectiveSnapshot snapshot() {
                    return new ObjectiveSnapshot(id("clearance"), "Зачистка", kills, kills + guards.size(), 0, 0, 0);
                }
                public void cleanup() { guardCleanup++; }
            };
            return new EncounterHandler() {
                public void init(RunContext ctx) {}
                public void onInteract(UUID player, Marker marker) {
                    if (r.type().chest() && marker.type() == MarkerType.CHEST) r.complete();
                }
                public List<Choice> choices(UUID player) {
                    return r.type() == NodeType.MERCHANT
                            ? List.of(new Choice(label("leave_market", "Завершить покупки"), 0, true)) : List.of();
                }
                public boolean choose(UUID player, ResourceLocation choice) {
                    return r.type() == NodeType.MERCHANT && choice.equals(id("leave_market")) && r.complete();
                }
                public void tick() { if (throwingTick) throw new IllegalStateException("Test content failure"); }
                public ObjectiveSnapshot snapshot() { return ObjectiveSnapshot.IDLE; }
                public void cleanup() { handlerCleanup++; }
            };
        }
    };
    static UUID uuid(long n) { return new UUID(3,n); }
    EngineHarness(boolean shortRun) {
        this(shortRun, new ProfileData());
    }
    EngineHarness(boolean shortRun, ProfileData profiles) {
        this(shortRun, profiles, new RunEngine.Practice() {});
    }
    EngineHarness(boolean shortRun, ProfileData profiles, RunEngine.Practice practice) {
        this.shortRun = shortRun;
        this.profiles = profiles;
        engine = new RunEngine(this, rules, profiles, game, shortRun, practice);
    }
    private static <T> T roundTrip(StreamCodec<FriendlyByteBuf, T> codec, T packet) {
        var buffer = new FriendlyByteBuf(Unpooled.buffer());
        try {
            codec.encode(buffer, packet);
            var decoded = codec.decode(buffer);
            assertEquals(0, buffer.readableBytes());
            assertEquals(packet, decoded);
            return decoded;
        } finally {
            buffer.release();
        }
    }

    Result send(UUID player, Intent intent) {
        return engine.request(player, roundTrip(Command.CODEC, new Command(intent)).intent());
    }

    void login(UUID id) {
        engine.connect(id, "Player" + id.getLeastSignificantBits());
        assertEquals(Result.OK, send(id, Intent.sync()));
    }
    void arrive(UUID id) { login(id); ok(id, Verb.ENTER); }
    View v(UUID id) { return views.get(id); }
    RunContext ctx(UUID id) { return engine.current(id).orElseThrow(); }
    Result act(UUID player, Verb verb, UUID target, ResourceLocation key, int value) {
        return send(player, v(player).intent(verb, target, key, value));
    }
    Result act(UUID player, Verb verb, int value) { return act(player, verb, NONE, EMPTY, value); }
    void ok(UUID player, Verb verb) { assertEquals(Result.OK, act(player, verb, 0), verb.name()); }
    void open(UUID player, Panel panel) { assertEquals(Result.OK, act(player, Verb.OPEN, panel.ordinal())); }
    void join(UUID leader, UUID player) {
        assertEquals(Result.OK, act(leader, Verb.INVITE, player, EMPTY, 0));
        assertEquals(Result.OK, act(player, Verb.JOIN, leader, EMPTY, 0));
    }
    void group(List<UUID> members) {
        members.forEach(this::arrive);
        for (int i = 1; i < members.size(); i++) join(members.getFirst(), members.get(i));
        for (var player : members) {
            assertEquals(Result.OK, act(player, Verb.SELECT_CLASS, NONE, TEST_CLASS, 0));
            assertEquals(Result.OK, act(player, Verb.READY, 1));
        }
    }
    Result portal(UUID player) {
        engine.interact(player, NONE, -1, new Marker(MarkerType.PORTAL, new Point(1, 1, 1), "kingdom"));
        return v(player).result();
    }
    Result routeGate(UUID player) {
        var ctx = ctx(player);
        engine.interact(player, ctx.runId(), ctx.nodeId(), new Marker(MarkerType.PORTAL, new Point(1, 1, 1), ""));
        return v(player).result();
    }
    void throughGate(UUID player) { assertEquals(Result.OK, portal(player)); }
    void start(int count) {
        group(users.subList(0, count));
        throughGate(a);
        engine.tick();
        assertEquals(Phase.ACTIVE_NODE, v(a).run().phase());
    }
    void tick(int n) { for (int i = 0; i < n; i++) engine.tick(); }
    void clear(UUID leader) {
        assertTrue(ctx(leader).complete());
        assertFalse(ctx(leader).complete());
        engine.tick();
        assertEquals(Phase.ROUTE_SELECTION, v(leader).run().phase());
    }
    int next(UUID leader) {
        open(leader, Panel.ROUTE);
        return v(leader).run().route().stream().filter(RouteNode::available).findFirst().orElseThrow().id();
    }
    void choose(UUID leader, int node) {
        assertEquals(Result.OK, act(leader, Verb.SELECT_NODE, node));
        engine.tick();
        assertEquals(Phase.ACTIVE_NODE, v(leader).run().phase());
    }
    void clearApproach(UUID leader) {
        var battle = ctx(leader);
        var space = space(battle.runId(), battle.nodeId());
        assertEquals(Entry.APPROACH, space.entry);
        assertFalse(space.mobs().isEmpty());
        for (var guard : space.mobs()) kill(battle, guard, leader);
        engine.tick();
        assertFalse(battle.active());
    }
    void kill(RunContext battle, UUID entity, UUID killer) {
        space(battle.runId(), battle.nodeId()).dead.add(entity);
        engine.death(battle.runId(), battle.nodeId(), entity, killer);
    }
    void progress(UUID leader) {
        clear(leader);
        choose(leader, next(leader));
        if (arenas.getLast().entry == Entry.APPROACH) clearApproach(leader);
    }
    Space space(UUID run, int node) {
        return arenas.stream().filter(s -> !s.closed && s.run.equals(run) && s.node == node).findFirst().orElseThrow();
    }
    public Optional<ServerLevel> level() { return Optional.empty(); }
    public Optional<ServerPlayer> player(UUID id) { return Optional.empty(); }
    public void publish(UUID id, View view) { views.put(id, roundTrip(Snapshot.CODEC, new Snapshot(view)).view()); }
    public boolean enter(UUID id) { return inLobby.add(id); }
    public void exit(UUID id) { inLobby.remove(id); spectators.remove(id); }
    public void lobby(UUID id) { inLobby.add(id); spectators.remove(id); }
    public void spectator(UUID id) { spectators.add(id); }
    public boolean nearLobby(UUID id, MarkerType marker) { return inLobby.contains(id) && !tooFar.contains(id); }
    public long nextSeed() { return seed++; }
    public Optional<Arena> reserve(UUID run, int node, long seed, NodeType kind, WorldContentManifest manifest, Entry entry) {
        onReserve.run();
        if (rejectReserve) return Optional.empty();
        var origin = new Point(1024 * (arenas.size() + 1), 80, 0);
        var plan = entry == Entry.APPROACH ? Plans.approach(manifest, origin, kind, seed, rules)
                : Plans.dungeon(manifest, origin, kind, seed, rules, shortRun);
        Space s = new Space(run, node, plan.rooms(), entry);
        arenas.add(s);
        return Optional.of(s);
    }
    Profile read(UUID id) { return profiles.read(id); }
    void write(UUID id, Profile profile) { profiles.write(id, profile); }

    final class Space implements Arena {
        final UUID run;
        final int node;
        final Entry entry;
        final List<PlacedRoom> rooms;
        final Set<UUID> entities = new HashSet<>();
        final Set<UUID> dead = new HashSet<>();
        final Set<UUID> portals = new HashSet<>();
        final Set<UUID> occupants = new HashSet<>();
        Status status = nextStatus;
        boolean closed;
        Space(UUID run, int node, List<PlacedRoom> rooms, Entry entry) {
            this.run = run;
            this.node = node;
            this.rooms = rooms;
            this.entry = entry;
        }
        public Status status() { return status; }
        public List<PlacedRoom> rooms() { return rooms; }
        public boolean move(UUID member, Life life) {
            if (closed) return false;
            inLobby.remove(member);
            if (life == Life.SPECTATING_DEAD) spectators.add(member);
            else spectators.remove(member);
            occupants.add(member);
            return true;
        }
        public boolean near(UUID member, MarkerType type) {
            return !closed && occupants.contains(member) && !tooFar.contains(member)
                    && (type != MarkerType.PORTAL || portals.contains(member));
        }
        public boolean bind(Entity entity) { return false; }
        public boolean owns(UUID id) { return entities.contains(id); }
        public boolean present(UUID id) { return entities.contains(id) && !dead.contains(id); }
        public Set<UUID> mobs() {
            return entities.stream().filter(this::present).collect(java.util.stream.Collectors.toUnmodifiableSet());
        }
        public void marketExit() { portals.addAll(occupants); }
        public void portals(Set<UUID> members) { portals.clear(); portals.addAll(members); }
        public void closePortals() { portals.clear(); }
        public void release() {
            assertFalse(closed);
            closed = true;
            portals.clear();
            entities.clear();
            occupants.clear();
        }
    }
}
