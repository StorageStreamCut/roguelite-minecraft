package dev.lastcitadel.gameplay;

import java.util.*;
import net.minecraft.core.particles.ParticleTypes;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.Marker;

/** Closing the last source stops summoning. Existing enemies must still be defeated. */
final class Rifts extends Dungeon {
    private final Set<Marker> sealed = new HashSet<>();
    private int age;
    private final Map<Marker,Integer> summons = new HashMap<>();

    @Override void begin() {
        spawnInitial();
        if (active()) for (var marker : objectives) place(marker, Landmark.Form.BREACH);
    }

    @Override public void onInteract(UUID player, Marker marker) {
        if (!objectives.contains(marker) || sealed.contains(marker) || !nearby(player,marker)) return;
        sealed.add(marker);
        display(marker,Landmark.SEALED);
        node.level().orElseThrow().playSound(null,net.minecraft.core.BlockPos.containing(feet(marker)),
                net.minecraft.sounds.SoundEvents.GLASS_BREAK,net.minecraft.sounds.SoundSource.BLOCKS,.8f,1.1f);
        Targeting.circle(node.level().orElseThrow(),feet(marker),1,ParticleTypes.SOUL);
    }

    @Override void update() {
        if (sealed.size() == objectives.size()) {
            if (enemies.isEmpty()) success();
            return;
        }
        // The player can explore the preceding rooms without a hidden horde accumulating at the exit.
        if (age == 0 && node.members().stream().filter(node::alive).map(node::player).flatMap(Optional::stream)
                .noneMatch(p -> p.isAlive() && !p.isSpectator() && p.level()==node.level().orElse(null)
                        && objectives.stream().anyMatch(m -> p.distanceToSqr(feet(m)) <= RULES.riftWake()*RULES.riftWake())))
            return;
        age++;
        for (Marker m : objectives) {
            if (sealed.contains(m)) continue;
            boolean open = summons.getOrDefault(m,0) < RULES.riftLimit();
            int left = RULES.riftInterval() - age % RULES.riftInterval();
            boolean warning = open && left <= 24;
            display(m,warning ? Landmark.SUMMONING : Landmark.OPEN);
            indicate(m,warning ? ParticleTypes.FLAME : ParticleTypes.REVERSE_PORTAL);
            if (age % RULES.riftInterval() == 0 && open && spawn(m))
                summons.merge(m,1,Integer::sum);
        }
    }

    @Override public ObjectiveSnapshot snapshot() {
        boolean summoning = age > 0 && objectives.stream().anyMatch(m -> !sealed.contains(m)
                && summons.getOrDefault(m,0) < RULES.riftLimit());
        String title = sealed.size() == objectives.size() ? "Осталось врагов · " + enemies.size() : "Закройте разломы";
        if (summoning) title += " · призыв через " + Math.ceilDiv(RULES.riftInterval()-age%RULES.riftInterval(),20) + " с";
        return new ObjectiveSnapshot(id("rifts"),title,sealed.size(),objectives.size(),left(),0,0);
    }
}
