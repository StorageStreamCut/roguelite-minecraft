package dev.lastcitadel.api;

import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import static dev.lastcitadel.api.Contract.*;

/** Implemented by B. Each instance belongs to a single logical server. All methods run on its thread. */
public interface Gameplay {
    ClassService classes();
    CombatService combat();
    ContentRegistry content();
    EncounterHandler encounter(RunContext node);
    default void lobby(ServerPlayer player, WorldContentManifest.Marker marker, ProfileStore.Profile profile) {}
    default void stop() {}

    record Display(ResourceLocation id, String name, String description, ResourceLocation icon) {}
    record ClassDef(Display display, List<ResourceLocation> starter) {
        public ClassDef { starter = List.copyOf(starter); }
    }
    record WeaponDef(Display display, ResourceLocation classId) {}
    record UpgradeDef(Display display, ResourceLocation classId, int stackLimit) {}
    record EventDef(Display display, boolean groupChoice) {}
    record OfferDef(Display display, ResourceLocation classId, int cost, ResourceLocation item, int ttlTicks) {}
    enum Tier { COMMON, RARE, GOLD, UNIQUE }
    enum Kind { WEAPON, UPGRADE }
    record RewardDef(Display display, ResourceLocation classId, Kind kind, Tier tier, int weight) {}
    record ChallengeDef(Display display, ResourceLocation cosmetic) {}
    record Choice(Display display, int cost, boolean leaderOnly) {}

    interface ClassService {
        List<ClassDef> catalog();
        boolean canSelect(UUID player, ResourceLocation classId);
        /** Assign and grant exactly one starter on first arrival in the run. */
        boolean start(RunContext run, UUID player);
    }

    /** Opaque copy of B's server-side combat state, never serialized onto the network. */
    interface Memento {}
    interface CombatService {
        CombatSnapshot snapshot(RunContext run, UUID player);
        Memento capture(RunContext run, UUID player);
        boolean restore(RunContext run, UUID player, Memento state, double healthFraction);
        boolean ability(RunContext run, UUID player, int slot);
        boolean switchWeapon(RunContext run, UUID player, int slot);
        boolean equip(RunContext run, UUID player, ResourceLocation weapon);
        boolean upgrade(RunContext run, UUID player, ResourceLocation upgrade);
        Optional<UUID> spawnCarrier(RunContext run, UUID soul);
        default void disconnected(RunContext run, UUID player) {}
        default void reconnected(RunContext run, UUID player) {}
        void cleanup(UUID runId, UUID player);
    }

    interface ContentRegistry {
        Map<ResourceLocation, WorldContentManifest> worlds();
        List<OfferDef> offers(RunContext run, UUID player);
        List<RewardDef> rewards(RunContext run, UUID player);
        /** Exactly one entry for each of the four classes, regardless of party composition. */
        Map<ResourceLocation, RewardDef> uniques(ResourceLocation world);
        default int chestCredit(RunContext run) { return 0; }
        default List<ChallengeDef> challenges() { return List.of(); }
        default List<Display> cosmetics() { return List.of(); }
        default List<WeaponDef> weapons() { return List.of(); }
        default boolean eligible(RunContext context, UUID player, RewardDef reward) { return true; }
        default void wear(ServerPlayer player, ResourceLocation cosmetic) {}
        default void unlocked(UUID player, Set<ResourceLocation> unlocked) {}
    }

    interface EncounterHandler {
        void init(RunContext context);
        void tick();
        ObjectiveSnapshot snapshot();
        default void onDeath(UUID entity, UUID killer) {}
        default void onInteract(UUID player, WorldContentManifest.Marker marker) {}
        default List<Choice> choices(UUID player) { return List.of(); }
        /** A wraps a validated choice in a wallet transaction. False must leave B's state untouched. */
        default boolean choose(UUID player, ResourceLocation choice) { return false; }
        default void expired() {}
        void cleanup();
    }
    interface ObjectiveHandler extends EncounterHandler {}
    interface EventHandler extends EncounterHandler {}
}
