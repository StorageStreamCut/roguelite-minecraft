package dev.lastcitadel.gameplay;

import java.util.*;
import net.minecraft.core.particles.ParticleTypes;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.Marker;

/** Closing the last source stops summoning. Existing enemies must still be defeated. */
final class Rifts extends Dungeon {
    private final Set<Marker> sealed = new HashSet<>();
    private final Map<Marker,Integer> summons = new HashMap<>();

    @Override void begin() { spawnInitial(); }

    @Override public void onInteract(UUID player, Marker marker) {
        if (!objectives.contains(marker) || sealed.contains(marker) || !nearby(player,marker)) return;
        sealed.add(marker);
        Targeting.circle(node.level().orElseThrow(),feet(marker),1,ParticleTypes.SOUL);
    }

    @Override void update() {
        if (sealed.size() == objectives.size()) {
            if (enemies.isEmpty()) success();
            return;
        }
        for (Marker m : objectives) {
            if (sealed.contains(m)) continue;
            indicate(m,ParticleTypes.REVERSE_PORTAL);
            if (time % RULES.riftInterval() == 0 && summons.getOrDefault(m,0) < RULES.riftLimit() && spawn(m))
                summons.merge(m,1,Integer::sum);
        }
    }

    @Override public ObjectiveSnapshot snapshot() {
        String title = sealed.size() < objectives.size() ? "Закройте разломы" : "Осталось врагов · " + enemies.size();
        return new ObjectiveSnapshot(id("rifts"),title,sealed.size(),objectives.size(),left(),0,0);
    }
}
