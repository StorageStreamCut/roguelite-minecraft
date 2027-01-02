package dev.lastcitadel.gameplay;

import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.*;
import java.util.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import static dev.lastcitadel.api.Contract.*;

final class KingdomGameplay implements Gameplay, Gameplay.ContentRegistry {
    private final Heroes heroes;
    private final Regalia regalia = new Regalia();
    final PracticeRange practice;
    private final Training training = new Training();
    KingdomGameplay() { this(ServerBridge::current); }
    KingdomGameplay(java.util.function.Function<net.minecraft.server.level.ServerPlayer, Optional<RunContext>> current) {
        heroes = new Heroes(current);
        practice = new PracticeRange(PracticeRange.TIDEWATCH, current);
    }
    private final Map<ResourceLocation, WorldContentManifest> worlds =
            Map.of(KINGDOM, TidewatchLobby.attach(Kingdom.manifest()));
    public ClassService classes() { return heroes; }
    public CombatService combat() { return heroes; }
    public ContentRegistry content() { return this; }
    public Map<ResourceLocation, WorldContentManifest> worlds() { return worlds; }

    @Override public List<ChallengeDef> challenges() { return Regalia.CHALLENGES; }
    @Override public List<Display> cosmetics() { return Regalia.COSMETICS; }
    @Override public void wear(ServerPlayer player, ResourceLocation cosmetic) { regalia.wear(player, cosmetic); }
    @Override public void lobby(ServerPlayer player, WorldContentManifest.Marker marker, ProfileStore.Profile profile) {
        regalia.visit(player, marker, profile);
        if (!TidewatchLobby.DIMENSION.equals(player.level().dimension().location())) training.arrive(player, marker);
    }

    public List<WeaponDef> weapons() {
        return Arrays.stream(Gear.values()).map(g -> new WeaponDef(g.card(), g.hero.key)).toList();
    }

    public List<OfferDef> offers(RunContext node, UUID player) {
        if (!node.active() || !node.members().contains(player)) return List.of();
        // A caches offers on arrival, including for participants who might revive at this merchant.
        return Gear.shop(node.classId(player)).stream().filter(g -> !heroes.has(node, player, g)).map(Gear::offer).toList();
    }

    public List<RewardDef> rewards(RunContext node, UUID player) {
        var pool = new ArrayList<RewardDef>();
        var hero = Hero.find(node.classId(player));
        if (hero == null) return List.of();
        for (var talent : Talent.values()) if (talent.matches(hero)) pool.add(talent.reward());
        for (var gear : Gear.shop(hero.key)) pool.add(gear.reward());
        return List.copyOf(pool);
    }

    public boolean eligible(RunContext node, UUID player, RewardDef reward) {
        if (reward.kind() == Kind.UPGRADE) {
            var talent = Talent.find(reward.display().id());
            return talent != null && reward.equals(talent.reward()) && heroes.canLearn(node,player,talent);
        }
        var gear = Gear.find(reward.display().id());
        return gear != null && reward.equals(gear.reward()) && gear.hero.key.equals(node.classId(player))
                && !heroes.has(node, player, gear);
    }

    public Map<ResourceLocation,RewardDef> uniques(ResourceLocation world) {
        return KINGDOM.equals(world) ? Gear.relics() : Map.of();
    }

    public int chestCredit(RunContext node) {
        return switch (node.type()) {
            case CHEST_BRONZE -> Balance.ECONOMY.bronze();
            case CHEST_SILVER -> Balance.ECONOMY.silver();
            case CHEST_GOLD -> Balance.ECONOMY.gold();
            default -> 0;
        };
    }

    public EncounterHandler encounter(RunContext node) {
        return switch (node.type()) {
            case BATTLE -> heroes.track(node,Dungeon.select(node.seed(), node.rooms().size(), heroes::tauntTarget));
            case MERCHANT -> new Market();
            case CHEST_BRONZE, CHEST_SILVER, CHEST_GOLD -> new Treasure();
            case EVENT -> new Story(heroes,Omens.select(node.seed()));
            case MINIBOSS -> heroes.track(node,new KnightFight());
            case FINAL_BOSS -> heroes.track(node,new KingFight());
            default -> new EncounterHandler() {
                public void init(RunContext run) {
                    if (run != node || !run.active()) return;
                    if (run.type() == NodeType.REST) {
                        for (UUID member : run.members()) if (run.alive(member))
                            run.player(member).ifPresent(p -> p.heal(p.getMaxHealth() * Balance.ECONOMY.rest()));
                        run.complete();
                    } else {
                        run.fail("Неизвестный тип сцены");
                    }
                }
                public void tick() {}
                public ObjectiveSnapshot snapshot() { return ObjectiveSnapshot.IDLE; }
                public void cleanup() {}
            };
        };
    }
    public void stop() {
        regalia.stop();
        practice.stop();
        training.stop();
        heroes.stop();
    }
}
