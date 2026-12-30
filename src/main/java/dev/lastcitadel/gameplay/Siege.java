package dev.lastcitadel.gameplay;

import java.util.*;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.effect.MobEffects;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

/** Approach guards cannot damage the altar before the party reaches its room. */
final class Siege extends Dungeon {
    private int hp = RULES.altarHealth(), wave, next, blocked;
    private Marker altar;
    private final Map<UUID,Integer> windups = new HashMap<>();
    private final List<Marker> gates = new ArrayList<>();
    private boolean defending;

    @Override void begin() {
        altar = objectives.getFirst();
        place(altar,Landmark.Form.SANCTUM);
        display(altar,100);
        for (var room : node.rooms()) if (room.template().role() == Role.OBJECTIVE)
            for (var marker : room.markers()) if (marker.type() == MarkerType.ENEMY) gates.add(marker);
        // Keep distant gates first, then fall back to the original ENEMY pad if players stand on a gate.
        gates.sort(Comparator.comparingDouble((Marker m) -> feet(m).distanceToSqr(feet(altar))).reversed());
        if (gates.isEmpty()) { fail("Нет входов волн у алтаря"); return; }
        for (Marker spawn : spawns) if (!gates.contains(spawn) && !spawn(spawn)) {
            fail("Не удалось разместить охрану осады");
            return;
        }
    }

    @Override boolean huntsPlayers(Revenant enemy) { return !defending; }

    @Override void update() {
        indicate(altar, ParticleTypes.TOTEM_OF_UNDYING);
        if (!defending) {
            if (!enemies.isEmpty() || node.members().stream().noneMatch(id -> nearby(id,altar))) return;
            defending = true;
            next = time + RULES.waveDelay();
        }
        if (enemies.isEmpty()) {
            if (wave >= RULES.waves()) { success(); return; }
            int size = Math.min(gates.size(), RULES.siegeBase() + wave + reinforcements());
            if (time < next) {
                if (next-time <= 40) for (int i=0;i<size;i++) indicate(gate(i),ParticleTypes.FLAME);
                return;
            }
            int count = 0;
            for (int i=0; i<gates.size() && count<size; i++) if (spawn(gate(i))) count++;
            if (count == 0) {
                if (++blocked >= 5) fail("Входы осады заблокированы");
                next = time + 20;
                return;
            }
            blocked = 0;
            wave++;
            next = 0;
            return;
        }

        var at = feet(altar);
        windups.keySet().retainAll(enemies.keySet());
        for (var entry : enemies.entrySet()) {
            var mob = entry.getValue();
            var slow = mob.getEffect(MobEffects.MOVEMENT_SLOWDOWN);
            if (!mob.isAlive() || slow != null && slow.getAmplifier() >= 9) {
                windups.remove(entry.getKey());
                continue;
            }
            if (mob.distanceToSqr(at) > 2.5 * 2.5) {
                windups.remove(entry.getKey());
                if (time % 10 == 0) mob.getNavigation().moveTo(at.x,at.y,at.z,1.1);
                continue;
            }
            int elapsed = windups.merge(entry.getKey(),1,Integer::sum);
            if (elapsed % 8 == 1) Targeting.trail(node.level().orElseThrow(),mob.getEyePosition(),
                    at.add(0,1,0),ParticleTypes.FLAME);
            if (elapsed >= RULES.attackInterval()) {
                windups.remove(entry.getKey());
                hp = Math.max(0, hp - RULES.altarDamage());
                display(altar,100 * hp / RULES.altarHealth());
                mob.swing(net.minecraft.world.InteractionHand.MAIN_HAND,true);
                node.level().orElseThrow().playSound(null,net.minecraft.core.BlockPos.containing(at),
                        net.minecraft.sounds.SoundEvents.ANVIL_LAND,net.minecraft.sounds.SoundSource.HOSTILE,.5f,.85f);
                if (hp == 0) { fail("Алтарь уничтожен"); return; }
            }
        }
    }

    private Marker gate(int index) {
        return gates.get(Math.floorMod(node.seed() + wave + index,gates.size()));
    }

    @Override public void onDeath(UUID entity, UUID killer) {
        boolean last = active() && enemies.size() == 1 && enemies.containsKey(entity);
        super.onDeath(entity,killer);
        if (last && enemies.isEmpty()) next = time + RULES.waveDelay();
    }

    @Override public ObjectiveSnapshot snapshot() {
        String title = !defending ? enemies.isEmpty() ? "Подойдите к алтарю" : "Зачистите путь к алтарю"
                : next > time && wave < RULES.waves() ? "До волны " + (wave+1) + "/" + RULES.waves() + " · алтарь"
                : "Осада · волна " + wave + "/" + RULES.waves() + " · алтарь";
        return new ObjectiveSnapshot(id("siege"),title,hp,RULES.altarHealth(),
                next > time && wave < RULES.waves() ? next-time : left(),0,0);
    }
}
