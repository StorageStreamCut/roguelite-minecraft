package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.*;
import java.util.*;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.gameplay.WarriorService.*;

final class KingdomGameplay implements Gameplay, Gameplay.ContentRegistry {
    private final WarriorService warriors;
    KingdomGameplay() { this(ServerBridge::current); }
    KingdomGameplay(java.util.function.Function<net.minecraft.server.level.ServerPlayer, Optional<RunContext>> current) {
        warriors = new WarriorService(current);
    }
    private final Map<ResourceLocation, WorldContentManifest> worlds = Map.of(KINGDOM, Kingdom.manifest());
    public ClassService classes() { return warriors; }
    public CombatService combat() { return warriors; }
    public ContentRegistry content() { return this; }
    public Map<ResourceLocation, WorldContentManifest> worlds() { return worlds; }

    private static Display item(String key, String name, String description) {
        return new Display(id(key), name, description, id("textures/gui/warrior.png"));
    }
    private static final Display AXE = item("battle_axe","Боевой топор","Тяжёлый рубящий удар");
    private static final Display STARTER = item("sword_shield","Меч и щит","Блок усиливает следующий удар");
    public List<WeaponDef> weapons() {
        return List.of(new WeaponDef(STARTER, CLASS), new WeaponDef(AXE, CLASS));
    }
    public List<OfferDef> offers(RunContext node, UUID player) {
        if (!CLASS.equals(node.classId(player)) || !node.alive(player) || !node.active()) return List.of();
        return List.of(new OfferDef(AXE, CLASS, Balance.ECONOMY.axeCost(), AXE.id(), Balance.ECONOMY.offerTicks()));
    }
    public List<RewardDef> rewards(RunContext node, UUID player) {
        return CLASS.equals(node.classId(player))
                ? List.of(new RewardDef(AXE, CLASS, Kind.WEAPON, Tier.RARE, 1)) : List.of();
    }
    private static RewardDef relic(String type, String key, String title) {
        return new RewardDef(item(key, title, "Реликвия Проклятого королевства"),
                id(type), Kind.WEAPON, Tier.UNIQUE, 1);
    }
    public Map<ResourceLocation,RewardDef> uniques(ResourceLocation world) {
        if (!KINGDOM.equals(world)) return Map.of();
        return Map.of(CLASS, relic("warrior","fallen_crown","Клинок павшей короны"),
                id("ranger"), relic("ranger","last_order","Стрела последнего приказа"),
                id("mage"), relic("mage","rift","Скипетр раскола"),
                id("priest"), relic("priest","redemption","Печать искупления"));
    }
    public EncounterHandler encounter(RunContext node) {
        return switch (node.type()) {
            case BATTLE -> warriors.souls.track(node,new Clearance());
            case MERCHANT -> new Market();
            case FINAL_BOSS -> warriors.souls.track(node,new KingFight());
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
    public void stop() { warriors.stop(); }
}
