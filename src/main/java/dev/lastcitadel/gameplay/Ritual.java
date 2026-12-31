package dev.lastcitadel.gameplay;

import java.util.*;
import net.minecraft.core.particles.ParticleTypes;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.Marker;

final class Ritual extends Dungeon {
    private final Set<Marker> lit = new HashSet<>();

    @Override void begin() {
        spawnInitial();
        if (active()) for (var marker : objectives) place(marker, Landmark.Form.OBELISK);
    }

    @Override public void onInteract(UUID player, Marker marker) {
        if (!objectives.contains(marker) || lit.contains(marker) || !nearby(player,marker)) return;
        lit.add(marker);
        display(marker,1);
        node.level().orElseThrow().playSound(null,net.minecraft.core.BlockPos.containing(feet(marker)),
                net.minecraft.sounds.SoundEvents.AMETHYST_BLOCK_CHIME,net.minecraft.sounds.SoundSource.BLOCKS,.8f,1.1f);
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
