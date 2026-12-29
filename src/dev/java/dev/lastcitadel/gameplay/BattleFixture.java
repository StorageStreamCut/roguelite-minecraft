package dev.lastcitadel.gameplay;

import com.mojang.authlib.GameProfile;
import dev.lastcitadel.api.*;
import dev.lastcitadel.fixture.FixtureContext;
import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.common.util.FakePlayer;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

/** Server-level test arena. Never takes over ServerBridge or a real player's inventory. */
final class BattleFixture implements RunContext, RunContext.RevivalService, AutoCloseable {
    final GameTestHelper helper;
    final FixtureContext wallet = new FixtureContext();
    final Map<UUID, ServerPlayer> players = new LinkedHashMap<>();
    final KingdomGameplay game = new KingdomGameplay(p ->
            players.get(p.getUUID()) == p ? Optional.of(this) : Optional.empty());
    final Map<UUID, ResourceLocation> roles = new HashMap<>();
    final Map<UUID, Entity> entities = new LinkedHashMap<>();
    final Set<UUID> dead = new HashSet<>();
    final List<Marker> marks = new ArrayList<>();
    final UUID run = UUID.randomUUID();
    NodeType type = NodeType.BATTLE;
    boolean active = true;
    String failure;
    int ends, killed, missing;
    long seed = 539;

    BattleFixture(GameTestHelper helper) {
        this.helper = helper;
        mark(MarkerType.ENEMY,10,11);
        mark(MarkerType.ENEMY,6,12);
        mark(MarkerType.OBJECTIVE,10,14);
        mark(MarkerType.SOUL,13,9);
    }

    void mark(MarkerType type, int x, int z) {
        var p = helper.absolutePos(new BlockPos(x,2,z));
        marks.add(new Marker(type, new Point(p.getX(),p.getY(),p.getZ()),""));
    }

    static final class TestPlayer extends FakePlayer {
        TestPlayer(ServerLevel level, GameProfile profile) { super(level, profile); }
        void charge() { attackStrengthTicker = 100; }
    }

    ServerPlayer add(String role) {
        var id = UUID.randomUUID();
        var actor = new TestPlayer(helper.getLevel(),new GameProfile(id,"Tester" + players.size()));
        var p = helper.absolutePos(new BlockPos(10 + players.size(),2,8));
        actor.moveTo(p.getX()+.5,p.getY(),p.getZ()+.5,0,0);
        actor.setYHeadRot(0);
        players.put(id,actor);
        roles.put(id,id(role));
        helper.assertTrue(game.classes().start(this,id),"Could not start " + role);
        return actor;
    }

    public UUID runId() { return run; }
    public UUID partyId() { return run; }
    public UUID leaderId() { return players.keySet().iterator().next(); }
    public long seed() { return seed; }
    public ResourceLocation worldId() { return KINGDOM; }
    public Difficulty difficulty() { return Difficulty.NORMAL; }
    public int stage() { return 1; }
    public int nodeId() { return 0; }
    public NodeType type() { return type; }
    public Set<UUID> members() { return players.keySet(); }
    public boolean alive(UUID player) { return members().contains(player) && !dead.contains(player); }
    public ResourceLocation classId(UUID player) { return roles.getOrDefault(player,EMPTY); }
    public List<PlacedRoom> rooms() {
        var template = Kingdom.manifest().rooms().stream().filter(r -> r.role()==Role.OBJECTIVE).findFirst().orElseThrow();
        return List.of(new PlacedRoom(template,new Point(0,0,0),0,List.copyOf(marks)));
    }
    public Optional<ServerLevel> level() { return Optional.of(helper.getLevel()); }
    public Optional<ServerPlayer> player(UUID id) { return Optional.ofNullable(players.get(id)); }
    public boolean bind(Entity entity) { return active && entities.putIfAbsent(entity.getUUID(),entity)==null; }
    public boolean owns(UUID id) { return entities.containsKey(id); }
    public boolean active() { return active; }
    public WalletService wallet() { return wallet; }
    public RewardService rewards() { return wallet; }
    public RevivalService revivals() { return this; }
    public boolean complete() { ends++; boolean ok = active; active = false; return ok; }
    public boolean fail(String reason) { failure = reason; return complete(); }
    public boolean lethal(UUID player) { return alive(player) && dead.add(player); }
    public boolean carrierKilled(UUID entity) { killed++; return true; }
    public boolean carrierMissing(UUID entity) { missing++; return true; }
    public void close() {
        for (var player : members()) game.combat().cleanup(run,player);
        game.stop();
        entities.values().forEach(Entity::discard);
    }
}
