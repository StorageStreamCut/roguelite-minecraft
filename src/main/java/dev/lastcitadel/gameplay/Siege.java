package dev.lastcitadel.gameplay;

import java.util.*;
import java.util.function.Function;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.gameplay.Bestiary.Affix;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

/** Approach guards cannot damage the altar before the party reaches its room. */
final class Siege extends Dungeon {
    private int hp = RULES.altarHealth(), wave, next, blocked;
    private Marker altar;
    private final Map<UUID,Integer> strikes = new HashMap<>();
    private final List<Marker> gates = new ArrayList<>();
    private final List<Landmark> warnings = new ArrayList<>();
    private boolean defending;
    private final Function<Revenant,ServerPlayer> taunt;
    private final Set<UUID> diverted = new HashSet<>();

    Siege() { this(enemy -> null); }
    Siege(Function<Revenant,ServerPlayer> taunt) { this.taunt = taunt; }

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
                if (next-time == Math.min(40, RULES.waveDelay()) || blocked > 0 && next-time == 19)
                    signalGates(size);
                if (next-time <= 40) for (int i=0;i<size;i++) indicate(gate(i),ParticleTypes.FLAME);
                return;
            }
            clearGates();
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
        for (var mob : List.copyOf(enemies.values())) {
            if (!active()) return;
            var id = mob.getUUID();
            if (taunt.apply(mob) != null) {
                if (diverted.add(id)) {
                    cancelStrike(mob);
                    mob.getNavigation().stop();
                }
                mob.ai.tick();
                continue;
            }
            if (diverted.remove(id)) mob.ai.returnToAltar();
            var slow = mob.getEffect(MobEffects.MOVEMENT_SLOWDOWN);
            boolean stunned = slow != null && slow.getAmplifier() >= 9;
            boolean distant = mob.distanceToSqr(at) > RULES.altarRadius() * RULES.altarRadius();
            if (!mob.isAlive() || stunned || distant) {
                cancelStrike(mob);
                if (stunned) mob.getNavigation().stop();
                else if (mob.isAlive() && time % 10 == 0) mob.getNavigation().moveTo(at.x,at.y,at.z,1.1);
                continue;
            }
            mob.getNavigation().stop();
            // The first strike always gives the full warning. Haste shortens only repeats.
            int due = strikes.computeIfAbsent(id, ignored -> {
                mob.altarStrike(RULES.attackInterval()-1);
                return time + RULES.attackInterval() - 1;
            });
            mob.ai.face(at);
            if (mob.affix()==Affix.REPULSE && !mob.windingUp() && due > time)
                mob.warn(Threat.circles(List.of(at), RULES.altarRadius(), mob.level().getGameTime(), due-time));
            if ((due-time) % 8 == 0) Targeting.trail(node.level().orElseThrow(),mob.getEyePosition(),
                    at.add(0,1,0),ParticleTypes.FLAME);
            if (time >= due) {
                int repeat = RULES.attackInterval();
                if (mob.affix()==Affix.HASTE) repeat = (int)Math.round(repeat * Bestiary.DATA.haste());
                strikes.put(id,time + repeat);
                mob.altarStrike(repeat);
                if (mob.affix()==Affix.SIPHON) mob.heal(Bestiary.DATA.siphon());
                if (mob.affix()==Affix.REPULSE) repel(mob,at);
                hp = Math.max(0, hp - RULES.altarDamage());
                display(altar,100 * hp / RULES.altarHealth());
                mob.swing(net.minecraft.world.InteractionHand.MAIN_HAND,true);
                node.level().orElseThrow().playSound(null,net.minecraft.core.BlockPos.containing(at),
                        net.minecraft.sounds.SoundEvents.ANVIL_LAND,net.minecraft.sounds.SoundSource.HOSTILE,.5f,.85f);
                if (hp == 0) { fail("Алтарь уничтожен"); return; }
            }
        }
    }

    private void repel(Revenant mob, Vec3 at) {
        var area = mob.threat();
        mob.warn(null);
        if (area == null) return;
        for (var id : node.members()) {
            var player = node.player(id).orElse(null);
            if (player == null || !node.alive(id) || !player.isAlive() || player.isSpectator()
                    || player.level() != mob.level() || !area.contains(player.position())
                    || !mob.hasLineOfSight(player)) continue;
            player.knockback(Bestiary.DATA.repulse(),at.x-player.getX(),at.z-player.getZ());
            player.hurtMarked = true;
        }
    }

    private void signalGates(int count) {
        for (int i=0; i<count; i++) {
            var gate = Landmark.place(node,gate(i),Landmark.Form.BREACH);
            if (gate != null) {
                gate.state(Landmark.WAVE_GATE);
                warnings.add(gate);
            }
        }
        node.level().orElseThrow().playSound(null,net.minecraft.core.BlockPos.containing(feet(altar)),
                net.minecraft.sounds.SoundEvents.EVOKER_PREPARE_ATTACK,
                net.minecraft.sounds.SoundSource.HOSTILE,.55f,.65f);
    }

    private void clearGates() {
        warnings.forEach(Landmark::discard);
        warnings.clear();
    }

    private void cancelStrike(Revenant mob) {
        mob.altarStrike(0);
        strikes.remove(mob.getUUID());
        if (mob.windingUp()) mob.warn(null);
    }

    @Override public void cleanup() {
        clearGates();
        diverted.clear();
        strikes.clear();
        super.cleanup();
    }

    private Marker gate(int index) {
        return gates.get(Math.floorMod(node.seed() + wave + index,gates.size()));
    }

    @Override public void onDeath(UUID entity, UUID killer) {
        var attacker = enemies.get(entity);
        boolean last = active() && enemies.size() == 1 && attacker != null;
        super.onDeath(entity,killer);
        if (attacker != null && !enemies.containsKey(entity)) {
            diverted.remove(entity);
            cancelStrike(attacker);
        }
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
