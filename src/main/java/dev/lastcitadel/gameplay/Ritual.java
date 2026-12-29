package dev.lastcitadel.gameplay;

import java.util.*;
import net.minecraft.core.particles.ParticleTypes;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.Marker;

final class Ritual extends Dungeon {
    private final Set<Marker> lit = new HashSet<>();

    @Override void begin() { spawnInitial(); }

    @Override public void onInteract(UUID player, Marker marker) {
        if (!objectives.contains(marker) || lit.contains(marker) || !nearby(player,marker)) return;
        lit.add(marker);
        Targeting.circle(node.level().orElseThrow(),feet(marker),1,ParticleTypes.END_ROD);
    }

    @Override void update() {
        if (lit.size() == objectives.size()) success();
        else for (Marker m : objectives) indicate(m, lit.contains(m) ? ParticleTypes.HAPPY_VILLAGER : ParticleTypes.ENCHANT);
    }

    @Override public ObjectiveSnapshot snapshot() {
        return new ObjectiveSnapshot(id("ritual"),"Активируйте обелиски",lit.size(),objectives.size(),left(),0,0);
    }
}
