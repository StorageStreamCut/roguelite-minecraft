package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.api.WorldContentManifest.Role;
import java.util.*;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.*;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.gameplay.Balance.range;
import static dev.lastcitadel.gameplay.Bestiary.*;
import static dev.lastcitadel.gameplay.Targeting.*;

/** One boss per FINAL_BOSS room. Only its death completes the node, A handles the single unlock. */
final class KingFight implements Gameplay.EncounterHandler {
    record Rules(float guardPhase, float cursePhase, int combo, int followup, double sweepCos,
                 int guardLimit, int guardInterval, double curseRadius, int curseTell,
                 float curseDamage, int curseRecovery, int zoneLimit) {
        Rules {
            range("guardPhase",guardPhase,.45,.85);
            range("cursePhase",cursePhase,.15,guardPhase-.10);
            range("combo",combo,2,5);
            range("followup",followup,10,40);
            range("sweepCos",sweepCos,0,.8);
            range("guardLimit",guardLimit,1,4);
            range("guardInterval",guardInterval,40,400);
            range("curseRadius",curseRadius,1,4);
            range("curseTell",curseTell,20,80);
            range("curseDamage",curseDamage,1,15);
            range("curseRecovery",curseRecovery,20,160);
            range("zoneLimit",zoneLimit,1,4);
        }
    }

    static final Rules SETTINGS = Balance.load("king",Rules.class);
    private static final Stats SWORD = Kind.KING.stats();
    private RunContext run;
    private Revenant king;
    private final Map<UUID,Revenant> guards = new LinkedHashMap<>();
    private final List<Vec3> zones = new ArrayList<>();
    private int phase, time, summonAt, windup, recovery, combo;
    private Vec3 origin, direction;
    private boolean ended;

    public void init(RunContext node) {
        if (ended || run != null || !node.active()) return;
        run = node;
        if (node.type() == NodeType.FINAL_BOSS)
            king = node.rooms().stream().filter(room -> room.template().role()==Role.FINAL_BOSS)
                    .flatMap(room -> room.markers().stream()).filter(m -> m.type()==MarkerType.ENEMY)
                    .findFirst().map(m -> Revenant.spawn(node,Dungeon.feet(m),Kind.KING,Affix.NONE)).orElse(null);
        if (king == null) fail("Нет безопасной точки для короля");
        else advance(1);
    }

    private void fail(String reason) {
        ended = true;
        run.fail(reason);
    }

    private void advance(int next) {
        phase = next;
        // A single burst cannot jump past a phase boundary before the server has run its first tick.
        king.healthFloor = king.getMaxHealth() * (phase==1 ? SETTINGS.guardPhase : phase==2 ? SETTINGS.cursePhase : 0);
        windup = recovery = combo = 0;
        zones.clear();
        king.windup(false);
        king.getNavigation().stop();
        if (phase == 2) summonAt = time;
        var level = run.level().orElseThrow();
        level.playSound(null,king.blockPosition(),SoundEvents.WITHER_AMBIENT,SoundSource.HOSTILE,.75f,1.3f-.18f*phase);
        circle(level,king.position(),1.5,ParticleTypes.SOUL_FIRE_FLAME);
    }

    public void tick() {
        if (ended || king == null || !run.active()) return;
        if (run.members().stream().noneMatch(run::alive)) { fail("Группа погибла"); return; }
        if (++time > Dungeon.RULES.timeLimit()) { fail("Время битвы истекло"); return; }
        if (!king.present()) { fail("Король исчез"); return; }
        if (phase < 3 && king.getHealth() <= king.healthFloor + .001f) advance(phase+1);
        guards.values().removeIf(g -> !g.present() || !g.isAlive());
        if (phase == 2 && time >= summonAt && guards.size() < SETTINGS.guardLimit) summon();
        for (var guard : List.copyOf(guards.values())) {
            guard.ai.tick();
            if (!run.active()) return;
        }
        var slow = king.getEffect(MobEffects.MOVEMENT_SLOWDOWN);
        if (slow != null && slow.getAmplifier() >= 9) {
            king.getNavigation().stop();
            if (windup > 0) {
                king.windup(false);
                windup = combo = 0;
                zones.clear();
            }
            return;
        }
        if (recovery > 0) { recovery--; return; }
        if (windup > 0) {
            if (--windup == 0) impact();
            else if (windup % 4 == 0) telegraph();
            return;
        }
        var targets = players();
        if (targets.isEmpty() || king.distanceToSqr(targets.getFirst()) > DATA.aggro()*DATA.aggro()) {
            king.getNavigation().stop();
            return;
        }
        king.setTarget(targets.getFirst());
        if (!(king.getTarget() instanceof ServerPlayer p) || !targets.contains(p)) return;
        if (!king.hasLineOfSight(p) || phase != 3 && king.distanceToSqr(p) > SWORD.range()*SWORD.range()) {
            if (time % 8 == 1 || king.getNavigation().isDone()) king.getNavigation().moveTo(p,1.12);
            return;
        }
        king.getNavigation().stop();
        origin = king.position();
        direction = p.position().subtract(origin).multiply(1,0,1).normalize();
        if (direction.lengthSqr()<.9) direction = king.getLookAngle().multiply(1,0,1).normalize();
        float yaw = (float)Math.toDegrees(Math.atan2(-direction.x,direction.z));
        king.setYRot(yaw);
        king.setYHeadRot(yaw);
        king.setYBodyRot(yaw);
        king.windup(true);
        if (phase==3) {
            zones.add(p.position());
            for (var target : targets) {
                if (zones.size()>=SETTINGS.zoneLimit) break;
                if (king.hasLineOfSight(target) && zones.stream().noneMatch(z ->
                        z.distanceToSqr(target.position()) < SETTINGS.curseRadius*SETTINGS.curseRadius))
                    zones.add(target.position());
            }
            windup = SETTINGS.curseTell;
        } else windup = combo==0 ? SWORD.windup() : SETTINGS.followup;
        run.level().orElseThrow().playSound(null,king.blockPosition(),phase==3 ?
                SoundEvents.EVOKER_PREPARE_ATTACK : SoundEvents.IRON_GOLEM_ATTACK,SoundSource.HOSTILE,.85f,.85f);
        telegraph();
    }

    private List<ServerPlayer> players() {
        return run.members().stream().filter(run::alive).map(run::player).flatMap(Optional::stream)
                .filter(p -> p.isAlive() && !p.isSpectator() && p.level()==king.level())
                .sorted(Comparator.comparingDouble((ServerPlayer p) -> king.distanceToSqr(p))
                        .thenComparing(ServerPlayer::getUUID)).toList();
    }

    private void summon() {
        for (int i=0; i<8; i++) {
            double angle = (i+4*guards.size())*Math.PI/4;
            var at = king.position().add(2.5*Math.cos(angle),0,2.5*Math.sin(angle));
            var guard = Revenant.spawn(run,at,Kind.SOLDIER,Affix.NONE);
            if (guard != null) {
                guards.put(guard.getUUID(),guard);
                circle(run.level().orElseThrow(),at,.9,ParticleTypes.SOUL);
                summonAt = time+SETTINGS.guardInterval;
                return;
            }
        }
        summonAt = time + 20;
    }

    private void telegraph() {
        var level = run.level().orElseThrow();
        if (phase==3) {
            for (var point : zones) circle(level,point,SETTINGS.curseRadius,ParticleTypes.WITCH);
            return;
        }
        float arc = (float)Math.acos(SETTINGS.sweepCos);
        for (int i=-8; i<=8; i++) {
            var edge = origin.add(direction.yRot(i*arc/8).scale(SWORD.range()));
            level.sendParticles(ParticleTypes.FLAME,edge.x,edge.y+.2,edge.z,1,0,0,0,0);
            if (Math.abs(i)==8) trail(level,origin.add(0,.15,0),edge.add(0,.15,0),ParticleTypes.FLAME);
        }
    }

    private void impact() {
        king.windup(false);
        king.swing(InteractionHand.MAIN_HAND,true);
        var level = run.level().orElseThrow();
        level.playSound(null,king.blockPosition(),phase==3 ? SoundEvents.GENERIC_EXPLODE.value() :
                SoundEvents.PLAYER_ATTACK_SWEEP,SoundSource.HOSTILE,.7f,1);
        for (var at : zones) level.sendParticles(ParticleTypes.DRAGON_BREATH,at.x,at.y+.6,at.z,48,1,.4,1,.025);
        for (var p : players()) {
            if (!run.active()) return;
            Vec3 delta = p.position().subtract(origin);
            boolean hit = phase==3 ? zones.stream().anyMatch(pt -> p.distanceToSqr(pt)<=SETTINGS.curseRadius*SETTINGS.curseRadius)
                    : delta.lengthSqr() <= SWORD.range()*SWORD.range()
                    && (delta.lengthSqr()<.2 || delta.multiply(1,0,1).normalize().dot(direction) >= SETTINGS.sweepCos);
            if (hit && king.hasLineOfSight(p)) {
                float base = phase==3 ? SETTINGS.curseDamage : SWORD.damage();
                p.hurt(king.damageSources().mobAttack(king),(float)(base*(1+DATA.difficultyDamage()*run.difficulty().ordinal())));
            }
        }
        zones.clear();
        if (phase!=1 || ++combo>=SETTINGS.combo) {
            combo = 0;
            recovery = phase==3 ? SETTINGS.curseRecovery : SWORD.recovery();
        }
    }

    public void onDeath(UUID entity,UUID killer) {
        if (ended || king==null || !run.active() || !run.owns(entity)) return;
        if (guards.remove(entity)!=null || !king.getUUID().equals(entity)) return;
        ended = true;
        if (run.members().stream().anyMatch(run::alive)) run.complete();
        else run.fail("Группа погибла");
    }

    public ObjectiveSnapshot snapshot() {
        if (king == null) return ObjectiveSnapshot.IDLE;
        String cue = switch (phase) {
            case 1 -> "Клинок";
            case 2 -> "Стража";
            default -> "Проклятие";
        };
        return new ObjectiveSnapshot(id("king"),Kind.KING.title+" · "+cue,0,0,windup,
                king.getHealth()/king.getMaxHealth(),phase);
    }

    public void cleanup() {
        ended = true;
        guards.values().forEach(Entity::discard);
        guards.clear();
        zones.clear();
        if (king != null) king.discard();
        king = null;
        run = null;
    }
}
