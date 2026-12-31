package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.RunContext;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

/** One shared opening. NodeCommerce still owns the credit and individual reward rolls. */
final class Treasure implements Gameplay.EncounterHandler {
    private RunContext node;
    private Marker chest;
    private Landmark model;
    private int remaining = Balance.ECONOMY.chestWait();
    private boolean done;

    @Override public void init(RunContext run) {
        if (node != null || done || !run.active()) return;
        node = run;
        var markers = run.rooms().stream().filter(r -> r.template().role()==Role.CHEST)
                .flatMap(r -> r.markers().stream()).filter(m -> m.type()==MarkerType.CHEST).toList();
        if (!run.type().chest() || run.level().isEmpty() || markers.size()!=1) {
            done = true;
            run.fail("Нет единственной точки сундука");
            return;
        }
        chest = markers.getFirst();
        model = Landmark.place(node,chest,Landmark.Form.valueOf(node.type().name()));
    }

    @Override public void onInteract(UUID player, Marker marker) {
        if (!done && chest != null && chest.equals(marker) && Dungeon.reachable(node,player,chest)) open();
    }

    @Override public void tick() {
        if (!done && node != null && node.active() && --remaining <= 0) open();
    }

    private void open() {
        if (done || node == null || !node.active() || node.members().stream().noneMatch(node::alive)) return;
        done = true;
        remaining = 0;
        var at = Dungeon.feet(chest);
        var level = node.level().orElseThrow();
        if (model != null) model.state(1);
        level.playSound(null, BlockPos.containing(at), SoundEvents.CHEST_OPEN, SoundSource.BLOCKS, .85f, .9f);
        level.sendParticles(ParticleTypes.END_ROD,at.x,at.y+.65,at.z,22,.24,.18,.24,.075);
        node.complete();
    }

    @Override public void expired() { open(); }

    @Override public ObjectiveSnapshot snapshot() {
        if (node == null || chest == null) return ObjectiveSnapshot.IDLE;
        String metal = switch (node.type()) {
            case CHEST_BRONZE -> "Бронзовый";
            case CHEST_SILVER -> "Серебряный";
            default -> "Золотой";
        };
        return new ObjectiveSnapshot(id("treasure"),metal+" сундук · откройте или дождитесь",0,0,remaining,0,0);
    }

    @Override public void cleanup() {
        done = true;
        if (model != null) model.discard();
        model = null;
        node = null;
    }
}
