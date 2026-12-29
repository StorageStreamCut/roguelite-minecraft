package dev.lastcitadel.gameplay;

import java.util.*;
import net.minecraft.gametest.framework.*;
import net.neoforged.neoforge.gametest.*;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.gameplay.Bestiary.*;
import static dev.lastcitadel.gameplay.Bestiary.Kind.*;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public class BestiaryTests {
    @GameTest(template = "kingdom/throne")
    public static void dodge(GameTestHelper h) {
        for (var kind : List.of(SOLDIER,ARCHER,MAGUS,EXECUTOR,SHIELD,PLAGUE)) {
            for (boolean dodge : List.of(true,false)) {
                try (var run = new BattleFixture(h); var other = new BattleFixture(h)) {
                    var p = run.add("warrior");
                    var foreign = other.add("warrior");
                    var mob = Revenant.spawn(run,p.position().add(0,0,2),kind,Affix.SIPHON);
                    h.assertTrue(mob != null && mob.isCustomNameVisible(),"Missing elite " + kind);
                    mob.setHealth(5);
                    float hp = p.getHealth();
                    for (int i=0; i<kind.stats().windup(); i++) mob.ai.tick();
                    h.assertTrue(mob.windingUp() && p.getHealth()==hp,"No warning " + kind);
                    if (dodge) p.setPos(p.position().add(5,0,0));
                    mob.ai.tick();
                    h.assertTrue((p.getHealth()==hp) == dodge && foreign.getHealth()==hp, "Unfair hit " + kind);
                    h.assertTrue((mob.getHealth()==5) == dodge && mob.ai.recovering(),"Siphon " + kind);
                    h.assertTrue(!mob.hurt(foreign.damageSources().playerAttack(foreign),2),"Foreign attacker");
                }
            }
        }
        h.succeed();
    }

    @GameTest(template = "kingdom/throne")
    public static void frontline(GameTestHelper h) {
        try (var run = new BattleFixture(h); var other = new BattleFixture(h)) {
            var p = run.add("warrior");
            var wall = Revenant.spawn(run,p.position().add(0,0,2),SHIELD,Affix.NONE);
            wall.setYRot(180);
            float hp = wall.getHealth();
            wall.hurt(p.damageSources().playerAttack(p),5);
            h.assertTrue(Math.abs(wall.getHealth() - (hp - 1)) < .01,"Frontal reduction");
            wall.invulnerableTime = 0;
            wall.setYRot(0);
            wall.hurt(p.damageSources().playerAttack(p),5);
            h.assertTrue(Math.abs(wall.getHealth() - (hp - 6)) < .01,"Rear did not bypass shield");
            var stranger = Revenant.spawn(other,p.position().add(3,0,0),SOLDIER,Affix.NONE);
            stranger.setHealth(1);
            var priest = Revenant.spawn(run,p.position().add(3,0,3),PLAGUE,Affix.HASTE);
            priest.ai.tick();
            h.assertTrue(wall.getHealth()==hp-2 && stranger.getHealth()==1, "Heal wrong arena");
            for (int i=1;i<DATA.healInterval();i++) priest.ai.tick();
            h.assertTrue(wall.getHealth()==hp-2, "Unbounded heal");
            priest.ai.tick();
            h.assertTrue(wall.getHealth()==hp,"Next heal");
        }
        h.succeed();
    }

    @GameTest(template = "kingdom/throne")
    public static void knight(GameTestHelper h) {
        for (boolean missing : List.of(false,true)) try (var run = new BattleFixture(h)) {
            run.type = NodeType.MINIBOSS;
            var p = run.add("warrior");
            var task = run.game.encounter(run);
            task.init(run);
            var mob = (Revenant)run.entities.values().iterator().next();
            h.assertTrue(mob.kind()==KNIGHT && run.entities.size()==1,"Wrong boss");
            var start = mob.position();
            var hp = p.getHealth();
            for (int i=0; i<KNIGHT.stats().windup(); i++) task.tick();
            h.assertTrue(mob.windingUp() && mob.position().equals(start),"Early charge");
            for (int i=0; i<10; i++) task.tick();
            h.assertTrue(mob.ai.recovering() && mob.distanceToSqr(p)<1 && p.getHealth()<hp,"Charge");
            p.invulnerableTime=0;
            hp = p.getHealth();
            for (int i=0; i<KNIGHT.stats().recovery(); i++) task.tick();
            h.assertTrue(mob.windingUp() && hp == p.getHealth(),"Missing slam tell");
            for (int i=0; i<KNIGHT.stats().windup(); i++) task.tick();
            h.assertTrue(mob.ai.recovering() && p.getHealth()<hp,"Slam");
            task.onDeath(UUID.randomUUID(),p.getUUID());
            h.assertTrue(run.active(),"False victory");
            if (missing) mob.discard();
            else task.onDeath(mob.getUUID(),p.getUUID());
            task.tick();
            task.onDeath(mob.getUUID(),p.getUUID());
            h.assertTrue(run.ends==1 && missing==(run.failure!=null) && run.wallet.balance()==0,"Knight resolution");
            task.cleanup();
            h.assertTrue(mob.isRemoved(),"Knight leaked");
        }
        h.succeed();
    }
}
