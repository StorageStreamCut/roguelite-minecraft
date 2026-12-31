package dev.lastcitadel.gameplay;

import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.damagesource.DamageContainer;
import net.neoforged.neoforge.event.entity.living.*;
import net.minecraft.world.entity.Mob;
import static dev.lastcitadel.api.Contract.*;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public class CombatTests {
    @GameTest(template = "kingdom/throne")
    public static void warriorEvents(GameTestHelper h) {
        try (var run = new BattleFixture(h)) {
            var p = run.add("warrior");
            var ally = run.add("warrior");
            var combat = run.game.combat();
            var task = new Clearance();
            task.init(run);
            var mob = (Mob) run.entities.values().iterator().next();
            var bus = NeoForge.EVENT_BUS;
            var attack = p.damageSources().playerAttack(p);
            var hit = mob.damageSources().mobAttack(mob);
            h.assertTrue(bus.post(new LivingIncomingDamageEvent(ally,new DamageContainer(attack,8))).isCanceled(),
                    "Friendly fire");
            var outsider = new net.minecraft.world.entity.monster.Husk(net.minecraft.world.entity.EntityType.HUSK,h.getLevel());
            h.assertTrue(bus.post(new LivingIncomingDamageEvent(outsider,new DamageContainer(attack,8))).isCanceled(),
                    "Foreign target");
            h.assertTrue(combat.ability(run,p.getUUID(),1) && mob.getTarget()==p,"Taunt");
            var incoming = bus.post(new LivingDamageEvent.Pre(p,new DamageContainer(hit,8)));
            h.assertTrue(incoming.getNewDamage()==4,"Guard");
            bus.post(new LivingShieldBlockEvent(p,new DamageContainer(hit,8),true));
            h.assertTrue(bus.post(new LivingDamageEvent.Pre(mob,new DamageContainer(attack,8))).getNewDamage()==12,
                    "Block charge");
            h.assertTrue(bus.post(new LivingDamageEvent.Pre(mob,new DamageContainer(attack,8))).getNewDamage()==8,
                    "Repeated charge");
            h.assertTrue(combat.ability(run,p.getUUID(),0) && mob.getTarget()==null,"Stun overrides taunt");
            h.assertTrue(!combat.ability(run,p.getUUID(),0),"Ram spam");
            p.setHealth(0);
            h.assertTrue(bus.post(new LivingDeathEvent(p,hit)).isCanceled() && !run.alive(p.getUUID())
                    && p.getHealth()>0,"Intercept lethal");
            task.cleanup();
        }
        h.succeed();
    }

    @GameTest(template = "kingdom/throne")
    public static void restoreKit(GameTestHelper h) {
        try (var run = new BattleFixture(h)) {
            var p = run.add("warrior");
            var other = run.add("warrior");
            var id = p.getUUID();
            var combat = run.game.combat();
            var inv = p.getInventory();
            h.assertTrue(!run.game.classes().start(run,id),"Double starter");
            h.assertTrue(!combat.switchWeapon(run,id,1),"Empty slot");
            h.assertTrue(combat.ability(run,id,1) && !combat.ability(run,id,1),"Bastion cooldown");
            h.assertTrue(combat.equip(run,id,id("battle_axe")) && !combat.equip(run,id,id("battle_axe")),"Buy once");
            var before = combat.snapshot(run,id);
            var copy = combat.capture(run,id);
            run.lethal(id);
            h.assertTrue(!combat.ability(run,id,0) && !combat.switchWeapon(run,id,0),"Dead input");
            inv.clearContent();
            inv.setItem(1,new ItemStack(Items.DIAMOND));
            h.assertTrue(!combat.restore(run,id,copy,.5) && inv.getItem(0).isEmpty()
                    && inv.getItem(1).is(Items.DIAMOND),"Atomic refusal");
            inv.clearContent();
            inv.setItem(5,new ItemStack(Armory.AXE.get()));
            h.assertTrue(!combat.restore(run,id,copy,.5),"Moved stack duplicated");
            inv.clearContent();
            h.assertTrue(!combat.restore(run,other.getUUID(),copy,.5),"Wrong recipient");
            h.assertTrue(!combat.restore(run,id,copy,Double.NaN),"NaN");
            h.assertTrue(combat.restore(run,id,copy,.5) && !combat.restore(run,id,copy,.5),"Replay");
            run.dead.remove(id);
            var after = combat.snapshot(run,id);
            h.assertTrue(after.hp()==after.maxHp()/2 && before.secondCooldown()==after.secondCooldown()
                    && before.effects().equals(after.effects()) && before.weaponId().equals(after.weaponId()),"State");
            h.assertTrue(inv.getItem(0).is(Armory.SWORD.get()) && p.getMainHandItem().is(Armory.AXE.get())
                    && p.getOffhandItem().is(Armory.SHIELD.get()),"Loadout");
            combat.cleanup(run.runId(),id);
            h.assertTrue(combat.snapshot(run,id).equals(CombatSnapshot.EMPTY_COMBAT),"Cleanup");
        }
        h.succeed();
    }
}
