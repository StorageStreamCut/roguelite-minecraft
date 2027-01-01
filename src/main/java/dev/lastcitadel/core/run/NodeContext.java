package dev.lastcitadel.core.run;

import dev.lastcitadel.api.Gameplay.RewardDef;
import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.api.WorldContentManifest.PlacedRoom;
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

/** A stale node capability cannot award resources, revive, spawn or resolve the next node. */
final class NodeContext implements RunContext, RunContext.WalletService, RunContext.RewardService, RunContext.RevivalService {
    private final Journey run;
    private final int node;
    private final NodeType type;
    private final long seed;
    private final int stage;
    private final List<PlacedRoom> rooms;
    private final Set<UUID> participants;
    private final Thread owner = Thread.currentThread();

    NodeContext(Journey run) {
        this.run = run;
        node = run.current;
        type = run.approach == null ? run.type() : NodeType.BATTLE;
        seed = run.nodeSeed(node);
        stage = run.path.size();
        rooms = List.copyOf(run.arena.rooms());
        participants = java.util.Collections.unmodifiableSet(new java.util.LinkedHashSet<>(run.party.seats.keySet()));
    }
    public UUID runId() { return run.id; }
    public UUID partyId() { return run.party.id; }
    public UUID leaderId() { return run.party.leader; }
    public long seed() { return seed; }
    public ResourceLocation worldId() { return run.party.world; }
    public Difficulty difficulty() { return run.party.difficulty; }
    public int stage() { return stage; }
    public int nodeId() { return node; }
    public NodeType type() { return type; }
    public Set<UUID> members() { return participants; }
    public boolean alive(UUID player) { return current() && run.live(player); }
    public ResourceLocation classId(UUID player) {
        var seat = run.party.seats.get(player);
        return participants.contains(player) && seat != null ? seat.role : EMPTY;
    }
    public List<PlacedRoom> rooms() { return rooms; }
    private boolean current() {
        return owner == Thread.currentThread() && this == run.context && !run.terminal()
                && run.party.run == run && run.current == node && run.arena != null;
    }
    public boolean active() {
        return current() && run.phase == Phase.ACTIVE_NODE && !run.resolving;
    }
    public Optional<ServerLevel> level() { return current() ? run.host.level() : Optional.empty(); }
    public Optional<ServerPlayer> player(UUID id) {
        return current() && participants.contains(id) ? run.host.player(id) : Optional.empty();
    }
    public boolean bind(Entity entity) { return active() && run.arena.bind(entity); }
    public boolean owns(UUID entityId) { return current() && run.arena.owns(entityId); }
    public WalletService wallet() { return this; }
    public RewardService rewards() { return this; }
    public RevivalService revivals() { return this; }
    public int balance() { return current() ? run.wallet.balance() : 0; }
    public boolean credit(UUID source, int amount) {
        if (!active()) return false;
        if (run.approach != null) return run.approach.defer(source, amount);
        if (!run.wallet.credit(source, amount)) return false;
        run.changed();
        return true;
    }
    public boolean purchase(UUID player, UUID source, int cost, BooleanSupplier grant) {
        if (!active() || run.approach != null || !run.live(player) || !run.wallet.purchase(source, cost, grant))
            return false;
        run.changed();
        return true;
    }
    public boolean offer(UUID player, UUID source, List<RewardDef> choices) {
        return active() && run.approach == null && !type.chest() && type != NodeType.MINIBOSS
                && run.commerce.offer(player, source, choices);
    }
    public boolean lethal(UUID player) { return current() && run.souls.die(player); }
    public boolean carrierKilled(UUID entity) { return active() && run.souls.killed(entity); }
    public boolean carrierMissing(UUID entity) { return active() && run.souls.missing(entity); }
    public boolean complete() { return active() && run.resolve(true, ""); }
    public boolean fail(String reason) { return active() && run.resolve(false, reason); }
}
