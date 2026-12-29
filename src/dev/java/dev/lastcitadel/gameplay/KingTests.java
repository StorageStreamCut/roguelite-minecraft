package dev.lastcitadel.gameplay;

import java.util.*;
import net.minecraft.gametest.framework.*;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.gametest.*;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.gameplay.Hero.*;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public class KingTests {
    @GameTest(template="kingdom/throne",timeoutTicks=800)
    public static void sword(GameTestHelper h) { duel(h,WARRIOR); }
    @GameTest(template="kingdom/throne",timeoutTicks=800)
    public static void arrows(GameTestHelper h) { duel(h,RANGER); }
    @GameTest(template="kingdom/throne",timeoutTicks=800)
    public static void spells(GameTestHelper h) { duel(h,MAGE); }
    @GameTest(template="kingdom/throne",timeoutTicks=800)
    public static void light(GameTestHelper h) { duel(h,PRIEST); }
    @GameTest(template="kingdom/throne",timeoutTicks=800)
    public static void fourHeroes(GameTestHelper h) { duel(h,Hero.values()); }

    /** Test pilot circles on a clear floor. FakePlayer has no input, equipment tick or item-use tick. */
    private static void duel(GameTestHelper h, Hero... party) {
        var run = new BattleFixture(h);
        run.type = NodeType.FINAL_BOSS;
        var actors = Arrays.stream(party).map(hero -> (BattleFixture.TestPlayer)run.add(hero.key.getPath())).toList();
        for (var p : actors) {
            p.getMainHandItem().forEachModifier(EquipmentSlot.MAINHAND,(attribute,modifier) -> {
                var a = p.getAttribute(attribute);
                if (a != null) a.addOrUpdateTransientModifier(modifier);
            });
        }
        var task = run.game.encounter(run);
        task.init(run);
        var king = (Revenant)run.entities.values().iterator().next();
        var phases = new LinkedHashSet<Integer>();
        var label = Arrays.toString(party);
        h.onEachTick(() -> {
            int age = (int)h.getTick();
            phases.add(task.snapshot().bossPhase());
            for (int i=0;i<actors.size() && king.isAlive() && run.active;i++) {
                var p = actors.get(i);
                if (!run.alive(p.getUUID())) continue;
                if (p.invulnerableTime>0) p.invulnerableTime--;
                var offset = new Vec3(0,0,-2.55).yRot(i*1.57f+age*.092f);
                p.setPos(king.position().add(offset));
                p.setYRot((float)Math.toDegrees(Math.atan2(offset.x,-offset.z)));
                p.setYHeadRot(p.getYRot());
                if (age==1 && party[i]!=WARRIOR) run.game.combat().ability(run,p.getUUID(),0);
                if (age==2 && party[i]!=RANGER) run.game.combat().ability(run,p.getUUID(),1);
                if (party[i]==WARRIOR) {
                    if (age % (int)Math.ceil(p.getCurrentItemAttackStrengthDelay())==0) {
                        p.charge();
                        p.attack(king);
                    }
                } else {
                    var item = p.getMainHandItem();
                    if (!p.isUsingItem()) item.use(p.level(),p,InteractionHand.MAIN_HAND);
                    else NeoForge.EVENT_BUS.post(new LivingEntityUseItemEvent.Tick(p,item,72000-age));
                }
            }
            task.tick();
            if (king.isAlive() && run.active && age<780) return;
            if (!king.isAlive()) {
                task.onDeath(king.getUUID(),run.leaderId());
                task.onDeath(king.getUUID(),run.leaderId());
            }
            String result = "B KING " + label + " ticks=" + age + " phases=" + phases + " boss=" + king.getHealth()
                    + " HP=" + actors.stream().map(p -> p.getHealth()).toList() + " deaths=" + run.dead.size();
            System.out.println(result);
            task.cleanup();
            run.close();
            h.assertTrue(run.failure==null && run.ends==1 && !king.isAlive()
                    && phases.equals(Set.of(1,2,3)) && run.dead.isEmpty(),result);
            h.succeed();
        });
    }

    @GameTest(template="kingdom/throne")
    public static void burstAndSafeSpot(GameTestHelper h) {
        try (var run = new BattleFixture(h)) {
            run.type = NodeType.FINAL_BOSS;
            var p = run.add("warrior");
            var task = run.game.encounter(run);
            task.init(run);
            var boss = (Revenant)run.entities.values().iterator().next();
            var service = (Heroes)run.game.combat();
            for (int phase=2; phase<=3; phase++) {
                service.strike(run,p,boss,1000,true);
                service.strike(run,p,boss,1000,true);
                task.tick();
                h.assertTrue(task.snapshot().bossPhase()==phase && boss.isAlive(), "Burst skipped phase");
            }
            var hp = p.getHealth();
            h.assertTrue(task.snapshot().ticksLeft()==KingFight.SETTINGS.curseTell(),"Missing curse warning");
            p.setPos(p.position().add(6,0,0));
            for (int t=0;t<KingFight.SETTINGS.curseTell();t++) task.tick();
            h.assertTrue(hp==p.getHealth(),"Unsafe escape");
            boss.discard();
            task.tick();
            task.onDeath(boss.getUUID(),p.getUUID());
            h.assertTrue(run.ends==1 && run.failure!=null,"Missing boss granted victory");
            task.cleanup();
        }
        h.succeed();
    }
}
