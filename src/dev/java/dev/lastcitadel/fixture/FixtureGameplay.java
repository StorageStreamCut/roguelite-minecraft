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
public final class FixtureGameplay implements Gameplay, Gameplay.ClassService, Gameplay.CombatService, Gameplay.ContentRegistry {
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
    public boolean upgrade(RunContext run, UUID player, ResourceLocation item) { return false; }
    public Optional<UUID> spawnCarrier(RunContext run, UUID soul) { return Optional.empty(); }
    public void cleanup(UUID runId, UUID player) { states.remove(player); }
    public Map<ResourceLocation, WorldContentManifest> worlds() { return Map.of(KINGDOM, Fixtures.manifest()); }
    public List<OfferDef> offers(RunContext run, UUID player) {
        return List.of(new OfferDef(label("test_offer", "Тестовый предмет"), TEST_CLASS, 5, id("test_item"), 6000));
    }
    public List<RewardDef> rewards(RunContext run, UUID player) { return List.of(); }
    public Map<ResourceLocation, RewardDef> uniques(ResourceLocation world) { return Map.of(); }
    public EncounterHandler encounter(RunContext node) {
        return new EncounterHandler() {
            public void init(RunContext context) {}
            public void tick() {}
            public ObjectiveSnapshot snapshot() {
                return new ObjectiveSnapshot(id("fixture"), "Тестовая задача", 0, 1, 0, 0, 0);
            }
            public void cleanup() {}
        };
    }
}
