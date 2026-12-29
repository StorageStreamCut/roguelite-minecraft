package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.api.WorldContentManifest.Role;
import java.util.*;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Husk;
import net.minecraft.world.item.*;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.api.Contract.*;

final class KingFight implements Gameplay.EncounterHandler {
    private RunContext run;
    private Husk king;
    private final List<Husk> guards = new ArrayList<>();
    private int phase, time;
    private Vec3 target;
    private boolean ended;

    public void init(RunContext node) {
        if (ended || run != null || !node.active()) return;
        run = node;
        var marker = node.rooms().stream().filter(room -> room.template().role() == Role.FINAL_BOSS)
                .flatMap(room -> room.markers().stream())
                .filter(m -> m.type() == MarkerType.ENEMY).findFirst();
        if (node.type() != NodeType.FINAL_BOSS || marker.isEmpty() || node.level().isEmpty()) {
            fail("Нет арены короля");
            return;
        }
        var p = marker.get().at();
        king = spawn(new Vec3(p.x()+.5,p.y(),p.z()+.5),true);
        if (king == null) fail("Не удалось разместить короля");
        else phase = 1;
    }

    private Husk spawn(Vec3 point, boolean boss) {
        var level = run.level().orElseThrow();
        var mob = new Husk(EntityType.HUSK,level);
        mob.setPos(point.x,point.y,point.z);
        mob.setPersistenceRequired();
        mob.setCustomName(Component.literal(boss ? "Проклятый король" : "Королевский страж"));
        mob.setItemSlot(EquipmentSlot.MAINHAND,new ItemStack(boss ? Items.IRON_SWORD : Items.STONE_SWORD));
        mob.setDropChance(EquipmentSlot.MAINHAND,0);
        if (boss) {
            mob.setItemSlot(EquipmentSlot.HEAD,new ItemStack(Items.GOLDEN_HELMET));
            mob.setDropChance(EquipmentSlot.HEAD,0);
            mob.getAttribute(Attributes.MAX_HEALTH).setBaseValue(100 + 50 * (run.partySize()-1));
            mob.setHealth(mob.getMaxHealth());
        }
        if (level.noCollision(mob) && run.bind(mob) && level.addFreshEntity(mob)) return mob;
        mob.discard();
        return null;
    }

    private void fail(String reason) {
        ended = true;
        run.fail(reason);
    }

    public void tick() {
        if (ended || king == null || !run.active()) return;
        if (run.members().stream().noneMatch(run::alive)) { fail("Группа погибла"); return; }
        if (king.isRemoved()) { fail("Король исчез"); return; }
        float hp = king.getHealth()/king.getMaxHealth();
        phase = Math.max(phase, hp > .67f ? 1 : hp > .33f ? 2 : 3);
        if (phase == 2 && time % 80 == 0) {
            guards.removeIf(g -> !g.isAlive());
            if (guards.size() < 2) {
                var guard = spawn(king.position().add(guards.isEmpty() ? 2 : -2,0,0),false);
                if (guard != null) guards.add(guard);
            }
        }
        var level = run.level().orElseThrow();
        if (time % 60 == 0) {
            target = king.position();
            if (phase == 3 && king.getTarget() != null && run.alive(king.getTarget().getUUID()))
                target = king.getTarget().position();
        }
        if (target != null) {
            double radius = phase == 3 ? 4 : 2.5;
            if (time % 60 < 20 && time % 3 == 0) {
                for (int i=0; i<32; i++) {
                    double angle = i*Math.PI/16;
                    level.sendParticles(ParticleTypes.FLAME,target.x+radius*Math.cos(angle),target.y+.2,
                            target.z+radius*Math.sin(angle),1,0,0,0,0);
                }
            } else if (time % 60 == 20) {
                for (var id : run.members()) {
                    if (!run.active()) return;
                    if (run.alive(id)) run.player(id).filter(p -> p.level() == level
                            && p.position().distanceToSqr(target) <= radius*radius)
                            .ifPresent(p -> p.hurt(king.damageSources().mobAttack(king), phase == 3 ? 8 : 5));
                }
                target = null;
            }
        }
        time++;
    }

    public void onDeath(UUID entity, UUID killer) {
        if (ended || king == null || !run.active() || !king.getUUID().equals(entity) || !run.owns(entity)) return;
        ended = true;
        if (run.members().stream().anyMatch(run::alive)) run.complete();
        else run.fail("Группа погибла");
    }

    public ObjectiveSnapshot snapshot() {
        return king == null ? ObjectiveSnapshot.IDLE : new ObjectiveSnapshot(id("king"),"Проклятый король",
                0,0,0,king.getHealth()/king.getMaxHealth(),phase);
    }

    public void cleanup() {
        ended = true;
        guards.forEach(Entity::discard);
        guards.clear();
        if (king != null) king.discard();
        king = null;
        run = null;
    }
}
