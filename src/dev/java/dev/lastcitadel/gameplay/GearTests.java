package dev.lastcitadel.gameplay;

import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.Gameplay.Tier;
import static dev.lastcitadel.gameplay.Gear.*;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public class GearTests {
    private static Mob target(BattleFixture run, int index) {
        Mob mob = (Mob)run.entities.values().stream().skip(index).findFirst().orElseThrow();
        mob.setNoAi(true);
        mob.getAttribute(Attributes.MAX_HEALTH).setBaseValue(100);
        mob.setHealth(100);
        return mob;
    }

    @GameTest(template = "kingdom/throne", timeoutTicks = 300)
    public static void arsenal(GameTestHelper h) {
        for (Gear gear : Gear.values()) {
            if (gear.tier == Tier.COMMON) continue;
            try (var run = new BattleFixture(h)) {
                var p = (BattleFixture.TestPlayer)run.add(gear.hero.key.getPath());
                var id = p.getUUID();
                var c = run.game.combat();
                var task = run.game.encounter(run);
                task.init(run);
                Mob a = target(run,0), b = target(run,1);
                b.setPos(a.position().add(1.6,0,.4));
                var key = gear.display.id();
                run.type = NodeType.MERCHANT;
                var offers = run.game.offers(run,id);
                h.assertTrue(offers.size() == 2 && offers.stream().allMatch(o -> o.classId().equals(gear.hero.key)
                        && o.cost() > 0 && Gear.find(o.item()).tier == Tier.RARE), "Offers");
                if (gear.tier == Tier.UNIQUE) {
                    h.assertTrue(!c.equip(run,id,key), "Relic at shop");
                    run.type = NodeType.CHEST_GOLD;
                }
                h.assertTrue(c.equip(run,id,key) && !c.equip(run,id,key), "Grant " + gear);
                h.assertTrue(!c.equip(run,id, gear.hero == Hero.WARRIOR ? FIRE.display.id() : AXE.display.id()), "Class");
                run.type = NodeType.BATTLE;
                if (gear.hero == Hero.RANGER) h.assertTrue(p.getInventory().getItem(1).is(DAGGER.item()), "Dagger");
                h.assertTrue(p.getMainHandItem().is(gear.item()), "Wrong hand");
                p.setHealth(8);
                if (gear.hero == Hero.WARRIOR) {
                    p.charge();
                    p.attack(a);
                } else p.getMainHandItem().use(p.level(), p, InteractionHand.MAIN_HAND);
                h.assertTrue(a.getHealth() < 100, "No damage " + gear);
                if (gear == RIFT) {
                    float hp = a.getHealth();
                    task.tick();
                    h.assertTrue(a.getHealth() < hp, "No fissure");
                }
                if (gear == GREATSWORD || gear == CROWN || gear == CHAIN || gear == FIRE || gear == RIFT)
                    h.assertTrue(b.getHealth() < 100, "No secondary damage " + gear);
                if (gear == HOLY || gear == SEAL) h.assertTrue(p.getHealth() > 8, "No heal " + gear);
                if (gear == FROST) h.assertTrue(a.hasEffect(MobEffects.MOVEMENT_SLOWDOWN), "No chill");
                var save = c.capture(run,id);
                run.lethal(id);
                p.getInventory().clearContent();
                h.assertTrue(c.restore(run,id,save,.5) && p.getMainHandItem().is(gear.item()), "Lost " + gear);
                task.cleanup();
            }
        }
        h.succeed();
    }

    @GameTest(template = "kingdom/throne")
    public static void greatswordArc(GameTestHelper h) {
        try (var run = new BattleFixture(h)) {
            var p = (BattleFixture.TestPlayer)run.add("warrior");
            for (int i=0; i<5; i++) run.mark(dev.lastcitadel.api.WorldContentManifest.MarkerType.ENEMY,7+i*2,15);
            var task = run.game.encounter(run);
            task.init(run);
            var primary = target(run,0);
            var behind = target(run,1);
            behind.setPos(p.position().add(0,0,-1.5));
            var far = target(run,2);
            far.setPos(p.position().add(0,0,4.2));
            Mob[] front = { target(run,3),target(run,4),target(run,5),target(run,6) };
            for (int i=0; i<front.length; i++) front[i].setPos(p.position().add(i%2==0?1:-1,0,1+i*.7));
            run.type = NodeType.MERCHANT;
            h.assertTrue(run.game.combat().equip(run,p.getUUID(),GREATSWORD.display.id()),"Equip greatsword");
            run.type = NodeType.BATTLE;
            h.assertTrue(!p.getMainHandItem().canPerformAction(net.neoforged.neoforge.common.ItemAbilities.SWORD_SWEEP),
                    "Unexpected vanilla sweep");
            p.resetAttackStrengthTicker();
            p.attack(primary);
            h.assertTrue(front[0].getHealth()==100,"Partial swing cleaved");
            primary.invulnerableTime=0;
            p.charge();
            p.attack(primary);
            h.assertTrue(behind.getHealth()==100 && far.getHealth()==100,"Cleave exceeded sector");
            for (int i=0; i<front.length; i++)
                h.assertTrue((front[i].getHealth()<100)==(i<SETTINGS.cleave().targets()),"Wrong sweep target "+i);
            task.cleanup();
        }
        h.succeed();
    }

    @GameTest(template = "kingdom/throne")
    public static void markedVolley(GameTestHelper h) {
        var run = new BattleFixture(h);
        var p = run.add("ranger");
        var task = run.game.encounter(run);
        task.init(run);
        Mob a = target(run,0);
        run.type = NodeType.CHEST_GOLD;
        h.assertTrue(run.game.combat().equip(run,p.getUUID(),ORDER.display.id()), "Gold");
        run.type = NodeType.BATTLE;
        Runnable shot = () -> {
            p.stopUsingItem();
            p.getMainHandItem().use(p.level(), p, InteractionHand.MAIN_HAND);
        };
        shot.run();
        h.assertTrue(run.game.combat().snapshot(run,p.getUUID()).effects().contains(id("marked")), "Mark");
        float hp = a.getHealth();
        h.runAfterDelay(6, () -> {
            a.setPos(p.position().add(0,0,3));
            shot.run();
            h.assertTrue(hp - a.getHealth() > 10, "No ghost arrow");
            float next = a.getHealth();
            h.runAfterDelay(6, () -> {
                a.setPos(p.position().add(0,0,3));
                shot.run();
                h.assertTrue(next - a.getHealth() < 8, "Ghost cooldown");
                task.cleanup();
                run.close();
                h.succeed();
            });
        });
    }
}
