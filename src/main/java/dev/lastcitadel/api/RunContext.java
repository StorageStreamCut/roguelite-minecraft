package dev.lastcitadel.api;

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

/** Server-thread capability, valid for one run + node only. Never cache it across transitions. */
public interface RunContext {
    UUID runId();
    UUID partyId();
    UUID leaderId();
    long seed();
    ResourceLocation worldId();
    Difficulty difficulty();
    int stage();
    int nodeId();
    NodeType type();
    Set<UUID> members();
    default int partySize() { return members().size(); }
    boolean alive(UUID player);
    ResourceLocation classId(UUID player);
    List<PlacedRoom> rooms();
    Optional<ServerLevel> level();
    Optional<ServerPlayer> player(UUID id);
    boolean bind(Entity entity);
    boolean owns(UUID entityId);
    boolean active();
    WalletService wallet();
    RewardService rewards();
    RevivalService revivals();
    boolean complete();
    boolean fail(String reason);

    interface WalletService {
        int balance();
        boolean credit(UUID source, int amount);
        boolean purchase(UUID player, UUID source, int cost, BooleanSupplier grant);
    }
    interface RewardService {
        boolean offer(UUID player, UUID source, List<Gameplay.RewardDef> choices);
    }
    interface RevivalService {
        boolean lethal(UUID player);
        boolean carrierKilled(UUID entity);
        boolean carrierMissing(UUID entity);
    }
}
