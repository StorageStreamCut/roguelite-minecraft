package dev.lastcitadel.core.profile;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.Gameplay.ChallengeDef;
import dev.lastcitadel.api.Gameplay.Display;
import dev.lastcitadel.api.Gameplay.RewardDef;
import dev.lastcitadel.api.Gameplay.Tier;
import dev.lastcitadel.api.ProfileStore;
import dev.lastcitadel.api.ProfileStore.Profile;
import dev.lastcitadel.api.RunContext;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.SplittableRandom;
import java.util.UUID;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

public final class Profiles {
    public static final ResourceLocation SURVIVOR = id("no_deaths");
    public static final ResourceLocation ASCETIC = id("no_merchants");
    private final ProfileStore store;
    private final Gameplay game;
    public Profiles(ProfileStore store, Gameplay game) { this.store = store; this.game = game; }
    public Profile read(UUID id) { return store.read(id); }
    public void wear(UUID player, ResourceLocation item) {
        Profile p = read(player);
        if (!item.equals(EMPTY) && !p.cosmetics().contains(item)) throw new IllegalArgumentException("Locked cosmetic");
        store.write(player, new Profile(p.relics(), p.cosmetics(), p.challenges(), item));
    }
    public boolean challenge(ResourceLocation id) {
        return goal(id).isPresent();
    }

    private Optional<ChallengeDef> goal(ResourceLocation id) {
        if (!id.equals(SURVIVOR) && !id.equals(ASCETIC)) return Optional.empty();
        return game.content().challenges().stream().filter(c -> c.display().id().equals(id)).findFirst();
    }

    public String challengeName(ResourceLocation id) {
        return goal(id).map(c -> c.display().name()).orElse("");
    }

    /** The result is personal and read-only. A previous unlock does not imply success this time. */
    public List<Option> challengeReport(UUID player, ResourceLocation id, boolean passed) {
        var goal = goal(id);
        if (goal.isEmpty()) return List.of();
        var definition = goal.get();
        var d = definition.display();
        String report = "Условие не выполнено";
        if (passed && read(player).challenges().contains(id)) {
            report = game.content().cosmetics().stream().filter(c -> c.id().equals(definition.cosmetic()))
                    .map(c -> "Выполнено  ·  У портного — " + c.name()).findFirst().orElse("Выполнено");
        }
        return List.of(new Option(d.id(), d.name(), report, d.icon(), 0, false, NONE));
    }

    /** One draw for the whole party, including classes absent from this run. */
    public RewardDef victory(RunContext node, long seed) {
        var pool = game.content().uniques(node.worldId());
        var keys = pool.keySet().stream().sorted().toList();
        var ids = new HashSet<ResourceLocation>();
        if (keys.size() != 4) throw new IllegalArgumentException("Expected four unique class drops");
        for (var key : keys) {
            var def = pool.get(key);
            if (!key.equals(def.classId()) || def.tier() != Tier.UNIQUE || !ids.add(def.display().id()))
                throw new IllegalArgumentException("Invalid unique class drop " + key);
        }
        return pool.get(keys.get(new SplittableRandom(seed).nextInt(keys.size())));
    }
    public void unlock(UUID player, ResourceLocation relic, ResourceLocation challenge) {
        Profile old = read(player);
        Set<ResourceLocation> items = new HashSet<>(old.relics());
        Set<ResourceLocation> cosmetics = new HashSet<>(old.cosmetics());
        Set<ResourceLocation> completed = new HashSet<>(old.challenges());
        items.add(relic);
        goal(challenge).ifPresent(c -> {
            completed.add(challenge);
            cosmetics.add(c.cosmetic());
        });
        store.write(player, new Profile(items, cosmetics, completed, old.worn()));
    }
    public List<Option> options(UUID player, ResourceLocation world, Panel panel, ResourceLocation challenge) {
        var p = read(player);
        var list = new ArrayList<Option>();
        switch (panel) {
            case RELICS -> {
                // B's general catalog also includes the four final drops. Reserve their IDs
                // even when locked, so the equipment list cannot expose or repeat them.
                var known = new HashSet<ResourceLocation>();
                var relics = game.content().uniques(world).values().stream()
                        .sorted(java.util.Comparator.comparing(RewardDef::classId)).toList();
                for (var r : relics) {
                    var item = r.display();
                    if (known.add(item.id()) && p.relics().contains(item.id()))
                        list.add(equipment(item, r.classId(), "Реликвия"));
                }
                for (var w : game.content().weapons())
                    if (known.add(w.display().id())) list.add(equipment(w.display(), w.classId(), "Оружие"));
            }
            case ARMORY -> {
                var weapons = game.content().weapons();
                for (var c : game.classes().catalog()) {
                    for (var item : c.starter()) {
                        var display = weapons.stream().filter(w -> w.display().id().equals(item))
                                .map(Gameplay.WeaponDef::display).findFirst()
                                .orElse(new Display(item, item.getPath(), "", c.display().icon()));
                        list.add(equipment(display, c.display().id(), "Старт"));
                    }
                }
            }
            case TAILOR -> {
                list.add(new Option(EMPTY, "Снять украшение", "", EMPTY, 0, !p.worn().equals(EMPTY), NONE));
                for (var c : game.content().cosmetics()) if (p.cosmetics().contains(c.id()))
                    list.add(option(c, !p.worn().equals(c.id())));
            }
            case CHALLENGES -> {
                list.add(new Option(EMPTY, "Без испытания", "", EMPTY, 0, !challenge.equals(EMPTY), NONE));
                for (var c : game.content().challenges()) {
                    var d = c.display();
                    if (!challenge(d.id())) continue;
                    String label = (p.challenges().contains(d.id()) ? "✓ " : "") + d.name();
                    list.add(new Option(d.id(), label, d.description(), d.icon(), 0, !d.id().equals(challenge), NONE));
                }
            }
            default -> {}
        }
        return List.copyOf(list);
    }

    private Option equipment(Display d, ResourceLocation role, String kind) {
        String label = game.classes().catalog().stream().map(Gameplay.ClassDef::display)
                .filter(c -> c.id().equals(role)).map(c -> c.name() + "  ·  " + kind).findFirst().orElse(kind);
        String text = d.description().isBlank() ? label : label + "  ·  " + d.description();
        // Preserve the original description if the extra label would exceed protocol v1.
        return new Option(d.id(), d.name(), text.length() <= 512 ? text : d.description(), d.icon(), 0, false, NONE);
    }

    public static Option option(Display d, boolean enabled) {
        return new Option(d.id(), d.name(), d.description(), d.icon(), 0, enabled, NONE);
    }
}
