package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.*;
import java.util.*;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

final class KingdomGameplay implements Gameplay, Gameplay.ContentRegistry {
    private final Heroes heroes;
    KingdomGameplay() { this(ServerBridge::current); }
    KingdomGameplay(java.util.function.Function<net.minecraft.server.level.ServerPlayer, Optional<RunContext>> current) {
        heroes = new Heroes(current);
    }
    private final Map<ResourceLocation, WorldContentManifest> worlds = Map.of(KINGDOM, Kingdom.manifest());
    public ClassService classes() { return heroes; }
    public CombatService combat() { return heroes; }
    public ContentRegistry content() { return this; }
    public Map<ResourceLocation, WorldContentManifest> worlds() { return worlds; }

    public List<WeaponDef> weapons() {
        return Arrays.stream(Gear.values()).map(g -> new WeaponDef(g.display, g.hero.key)).toList();
    }

    public List<OfferDef> offers(RunContext node, UUID player) {
        if (!node.active() || !node.members().contains(player)) return List.of();
        // A caches offers on arrival, including for participants who might revive at this merchant.
        return Gear.shop(node.classId(player)).stream().filter(g -> !heroes.has(node, player, g)).map(Gear::offer).toList();
    }

    public List<RewardDef> rewards(RunContext node, UUID player) {
        return Gear.shop(node.classId(player)).stream().map(Gear::reward).toList();
    }

    public boolean eligible(RunContext node, UUID player, RewardDef reward) {
        var gear = Gear.find(reward.display().id());
        return gear != null && reward.equals(gear.reward()) && gear.hero.key.equals(node.classId(player))
                && !heroes.has(node, player, gear);
    }

    public Map<ResourceLocation,RewardDef> uniques(ResourceLocation world) {
        return KINGDOM.equals(world) ? Gear.relics() : Map.of();
    }

    public EncounterHandler encounter(RunContext node) {
        return switch (node.type()) {
            case BATTLE -> heroes.track(node,new Clearance());
            case MERCHANT -> new Market();
            case FINAL_BOSS -> heroes.track(node,new KingFight());
            default -> new EncounterHandler() {
                public void init(RunContext run) {
                    if (run.type() == NodeType.REST) {
                        for (UUID member : run.members()) if (run.alive(member))
                            run.player(member).ifPresent(p -> p.heal(p.getMaxHealth() * Balance.ECONOMY.rest()));
                        run.complete();
                    } else if (!run.type().chest()) {
                        run.fail("Сцена не входит в M1");
                    }
                }
                public void tick() {}
                public ObjectiveSnapshot snapshot() { return ObjectiveSnapshot.IDLE; }
                public void cleanup() {}
            };
        };
    }
    public void stop() { heroes.stop(); }
}
