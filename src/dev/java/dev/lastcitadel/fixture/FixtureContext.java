package dev.lastcitadel.fixture;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.RunContext;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

/** World-free double for B's tests. The injected API can be exercised without starting a game. */
public final class FixtureContext implements RunContext, RunContext.WalletService,
        RunContext.RewardService, RunContext.RevivalService {
    public final UUID playerId = new UUID(0, 3);
    private final Set<UUID> sources = new HashSet<>();
    private boolean ended;
    private boolean dead;
    private int coins;
    public UUID runId() { return new UUID(0, 1); }
    public UUID partyId() { return new UUID(0, 2); }
    public UUID leaderId() { return playerId; }
    public long seed() { return 1211; }
    public ResourceLocation worldId() { return KINGDOM; }
    public Difficulty difficulty() { return Difficulty.NORMAL; }
    public int stage() { return 1; }
    public int nodeId() { return 0; }
    public NodeType type() { return NodeType.BATTLE; }
    public Set<UUID> members() { return Set.of(playerId); }
    public boolean alive(UUID player) { return !ended && playerId.equals(player) && !dead; }
    public ResourceLocation classId(UUID player) { return playerId.equals(player) ? FixtureGameplay.TEST_CLASS : EMPTY; }
    public List<PlacedRoom> rooms() {
        var room = Fixtures.room(Role.START);
        return List.of(new PlacedRoom(room, new Point(0, 0, 0), 0, room.markers()));
    }
    public Optional<ServerLevel> level() { return Optional.empty(); }
    public Optional<ServerPlayer> player(UUID id) { return Optional.empty(); }
    public boolean bind(Entity entity) { return false; }
    public boolean owns(UUID entity) { return false; }
    public boolean active() { return !ended; }
    public WalletService wallet() { return this; }
    public RewardService rewards() { return this; }
    public RevivalService revivals() { return this; }
    public boolean complete() { if (ended) return false; ended = true; return true; }
    public boolean fail(String reason) { return complete(); }
    public int balance() { return coins; }
    public boolean credit(UUID source, int amount) {
        if (ended || amount <= 0 || amount > Integer.MAX_VALUE - coins || !sources.add(source)) return false;
        coins += amount;
        return true;
    }
    public boolean purchase(UUID player, UUID source, int cost, BooleanSupplier grant) {
        if (!alive(player) || cost < 0 || coins < cost || !sources.add(source)) return false;
        if (!grant.getAsBoolean()) { sources.remove(source); return false; }
        coins -= cost;
        return true;
    }
    public boolean offer(UUID player, UUID source, List<Gameplay.RewardDef> choices) {
        return alive(player) && !choices.isEmpty() && choices.size() <= 3 && sources.add(source);
    }
    public boolean lethal(UUID player) { if (!alive(player)) return false; dead = true; return true; }
    public boolean carrierKilled(UUID entity) { return false; }
    public boolean carrierMissing(UUID entity) { return false; }
}
