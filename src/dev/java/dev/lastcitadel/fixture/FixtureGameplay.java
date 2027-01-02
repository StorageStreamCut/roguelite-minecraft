package dev.lastcitadel.fixture;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.api.WorldContentManifest;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

/** Deterministic doubles for core tests only. No real class, fight, event or HUD behavior. */
public class FixtureGameplay implements Gameplay, Gameplay.ClassService, Gameplay.CombatService, Gameplay.ContentRegistry {
    public static final ResourceLocation TEST_CLASS = id("warrior");
    public static final ResourceLocation STARTER = id("test_blade");
    private final Map<UUID, CombatSnapshot> states = new HashMap<>();

    public static Display label(String path, String name) {
        return new Display(id(path), name, "DEV", id("textures/gui/fixture.png"));
    }

    public ClassService classes() { return this; }
    public CombatService combat() { return this; }
    public ContentRegistry content() { return this; }
    public List<ClassDef> catalog() {
        return List.of(new ClassDef(label("warrior", "Воин · тест"), List.of(STARTER, id("test_shield"))));
    }
    public boolean canSelect(UUID player, ResourceLocation classId) { return TEST_CLASS.equals(classId); }
    public boolean start(RunContext run, UUID player) {
        return states.putIfAbsent(player, new CombatSnapshot(20, 20, STARTER, 0, 0, List.of())) == null;
    }
    public CombatSnapshot snapshot(RunContext run, UUID player) {
        return states.getOrDefault(player, CombatSnapshot.EMPTY_COMBAT);
    }
    private record Copy(CombatSnapshot value) implements Memento {}
    public Memento capture(RunContext run, UUID player) { return new Copy(snapshot(run, player)); }
    public boolean restore(RunContext run, UUID player, Memento state, double fraction) {
        var s = ((Copy) state).value();
        states.put(player, new CombatSnapshot((float)(s.maxHp()*fraction), s.maxHp(), s.weaponId(),
                s.firstCooldown(), s.secondCooldown(), s.effects()));
        return true;
    }
    public boolean ability(RunContext run, UUID player, int slot) { return false; }
    public boolean switchWeapon(RunContext run, UUID player, int slot) { return false; }
    public boolean equip(RunContext run, UUID player, ResourceLocation item) {
        var s = states.get(player);
        if (s == null) return false;
        states.put(player, new CombatSnapshot(s.hp(), s.maxHp(), item, 0, 0, s.effects()));
        return true;
    }
    public boolean upgrade(RunContext run, UUID player, ResourceLocation item) {
        var s = states.get(player);
        if (s == null) return false;
        states.put(player, new CombatSnapshot(s.hp(), s.maxHp(), s.weaponId(), 0, 0, List.of(item)));
        return true;
    }
    public Optional<UUID> spawnCarrier(RunContext run, UUID soul) { return Optional.empty(); }
    public void cleanup(UUID runId, UUID player) { states.remove(player); }
    public Map<ResourceLocation, WorldContentManifest> worlds() { return Map.of(KINGDOM, Fixtures.manifest()); }
    public List<OfferDef> offers(RunContext run, UUID player) {
        return List.of(new OfferDef(label("test_offer", "Тестовый предмет"), TEST_CLASS, 5, id("test_item"), 6000));
    }
    public List<RewardDef> rewards(RunContext run, UUID player) {
        var tier = switch (run.type()) {
            case CHEST_GOLD -> Tier.GOLD;
            case CHEST_SILVER, MINIBOSS -> Tier.RARE;
            default -> Tier.COMMON;
        };
        return java.util.stream.IntStream.range(1, 4)
                .mapToObj(i -> new RewardDef(label("test_reward_" + i, "Печать " + i),
                        EMPTY, Kind.UPGRADE, tier, 1)).toList();
    }
    public int chestCredit(RunContext run) { return 12; }
    public List<ChallengeDef> challenges() {
        return List.of(new ChallengeDef(label("no_deaths", "Без смертей"), id("test_cape")),
                new ChallengeDef(label("no_merchants", "Без торговцев"), id("test_thread")));
    }
    public List<Display> cosmetics() {
        return List.of(label("test_cape", "Плащ · тест"), label("test_thread", "Нить · тест"));
    }
    public Map<ResourceLocation, RewardDef> uniques(ResourceLocation world) {
        var items = new HashMap<ResourceLocation, RewardDef>();
        for (int i = 0; i < 4; i++) {
            var key = i == 0 ? TEST_CLASS : id("test_class_" + i);
            items.put(key, new RewardDef(label("test_relic_" + i, "Реликвия " + (i + 1)),
                    key, Kind.WEAPON, Tier.UNIQUE, 1));
        }
        return Map.copyOf(items);
    }
    public EncounterHandler encounter(RunContext node) {
        return new EncounterHandler() {
            public void init(RunContext context) {}
            private boolean clear;
            public void tick() {
                if (!clear) return;
                clear = false;
                // Settle after the choice transaction has exited, as a separate simulated encounter drop.
                var source = UUID.nameUUIDFromBytes((node.runId() + "/test/" + node.nodeId())
                        .getBytes(java.nio.charset.StandardCharsets.UTF_8));
                if (node.wallet().credit(source, 10)) node.complete();
                else node.fail("fixture credit");
            }
            public ObjectiveSnapshot snapshot() {
                return new ObjectiveSnapshot(id(node.type() == NodeType.MERCHANT ? "market" : "fixture"),
                        "Тестовая задача", 0, 1, 0, 0, 0);
            }
            public List<Choice> choices(UUID player) {
                String action = switch (node.type()) {
                    case MERCHANT -> "Портал маршрута";
                    case FINAL_BOSS -> "Засчитать победу";
                    default -> "Завершить тестовую задачу";
                };
                return List.of(new Choice(label(node.type() == NodeType.MERCHANT ? "leave_market" : "test_complete", action), 0, true));
            }
            public boolean choose(UUID player, ResourceLocation choice) {
                if (!node.leaderId().equals(player)) return false;
                if (node.type() == NodeType.MERCHANT) return choice.equals(id("leave_market")) && node.complete();
                if (!choice.equals(id("test_complete"))) return false;
                if (node.type() == NodeType.BATTLE) {
                    clear = true;
                    return true;
                }
                return node.complete();
            }
            public void cleanup() {}
        };
    }
}
