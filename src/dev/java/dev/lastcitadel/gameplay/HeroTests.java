package dev.lastcitadel.gameplay;

import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Items;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.Contract.*;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public class HeroTests {
    private static Mob first(BattleFixture run) {
        Mob mob = (Mob)run.entities.values().iterator().next();
        mob.setNoAi(true);
        mob.getAttribute(Attributes.MAX_HEALTH).setBaseValue(100);
        mob.setHealth(100);
        return mob;
    }

    @GameTest(template = "kingdom/throne")
    public static void rangerHold(GameTestHelper h) {
        var run = new BattleFixture(h);
        var p = run.add("ranger");
        var id = p.getUUID();
        var c = run.game.combat();
        var task = run.game.encounter(run);
        task.init(run);
        Mob mob = first(run);
        var bow = p.getMainHandItem();
        h.assertTrue(bow.is(Armory.BOW.get()) && p.getInventory().getItem(1).is(Armory.DAGGER.get()), "Ranger kit");
        bow.use(p.level(), p, InteractionHand.MAIN_HAND);
        float hp = mob.getHealth();
        h.assertTrue(p.isUsingItem() && hp < 100, "Missing initial shot");
        Runnable held = () -> NeoForge.EVENT_BUS.post(new LivingEntityUseItemEvent.Tick(p,bow,71000));
        held.run();
        h.assertTrue(mob.getHealth() == hp, "Repeat in same tick");
        h.runAfterDelay(5, () -> {
            held.run();
            h.assertTrue(mob.getHealth() == hp, "Fired early");
        });
        h.runAfterDelay(6, () -> {
            held.run();
            h.assertTrue(hp - mob.getHealth() > 100 - hp, "Repeat or Hunter missing");
            h.assertTrue(p.getInventory().countItem(Items.ARROW) == 0, "Inventory arrows");
            h.assertTrue(c.switchWeapon(run,id,1) && !p.isUsingItem(), "Switch did not stop firing");
            h.assertTrue(c.ability(run,id,0) && !c.ability(run,id,0), "Fan spam");
            h.assertTrue(c.ability(run,id,1) && !p.hurt(mob.damageSources().mobAttack(mob), 3), "Dodge");
            h.assertTrue(c.switchWeapon(run,id,0), "Switch back");
            bow.use(p.level(),p,InteractionHand.MAIN_HAND);
            c.capture(run,id);
            h.assertTrue(!p.isUsingItem(), "Capture did not interrupt");
            task.cleanup();
            run.close();
            h.succeed();
        });
    }

    @GameTest(template = "kingdom/throne")
    public static void ramAndDagger(GameTestHelper h) {
        try (var run = new BattleFixture(h)) {
            var p = run.add("warrior");
            var ranger = (BattleFixture.TestPlayer)run.add("ranger");
            var task = run.game.encounter(run);
            task.init(run);
            var mob = first(run);
            var combat = run.game.combat();
            mob.setPos(p.position().add(0,0,4));
            h.assertTrue(combat.ability(run,p.getUUID(),0) && !mob.hasEffect(MobEffects.MOVEMENT_SLOWDOWN), "Early ram");
            p.setPos(p.position().add(0,0,1.25));
            task.tick();
            h.assertTrue(mob.hasEffect(MobEffects.MOVEMENT_SLOWDOWN), "Ram missed after movement");
            mob.setPos(ranger.position().add(0,0,2));
            ranger.getMainHandItem().use(ranger.level(),ranger,InteractionHand.MAIN_HAND);
            h.assertTrue(combat.switchWeapon(run,ranger.getUUID(),1), "Dagger");
            mob.invulnerableTime=0;
            ranger.charge();
            ranger.attack(mob);
            h.assertTrue(combat.snapshot(run,ranger.getUUID()).effects().contains(id("hunter_2")), "Dagger broke Hunter");
            task.cleanup();
        }
        h.succeed();
    }

    private static SpellMark mark(BattleFixture run, SpellMark.Kind kind) {
        var found = run.entities.values().stream().filter(SpellMark.class::isInstance)
                .map(SpellMark.class::cast).filter(m -> m.isAlive() && m.kind() == kind).toList();
        run.helper.assertTrue(found.size() == 1, "Expected one active " + kind + ", got " + found.size());
        var mark = found.getFirst();
        run.helper.assertTrue(run.helper.getLevel().getEntity(mark.getUUID()) == mark, "Unspawned marker");
        return mark;
    }

    @GameTest(template = "kingdom/throne")
    public static void spellFields(GameTestHelper h) {
        var run = new BattleFixture(h);
        var priest = run.add("priest");
        var mage = run.add("mage");
        var task = run.game.encounter(run);
        task.init(run);
        var service = run.game.combat();
        h.assertTrue(service.ability(run, priest.getUUID(), 1), "Sanctuary");
        var ring = mark(run, SpellMark.Kind.SANCTUARY);
        long now = h.getLevel().getGameTime();
        h.assertTrue(ring.position().equals(priest.position()) && ring.radius() == Hero.PRIEST.value("radius")
                && ring.progress(now, 0) == 0 && ring.progress(now + Hero.PRIEST.ticks("duration"), 0) == 1,
                "Sanctuary geometry or lifetime");
        h.assertTrue(service.ability(run, mage.getUUID(), 0), "Meteor");
        var impact = mark(run, SpellMark.Kind.METEOR);
        service.capture(run, priest.getUUID());
        run.lethal(priest.getUUID());
        h.assertTrue(ring.isRemoved() && impact.isAlive(), "Death cancelled the wrong fields");
        service.disconnected(run, mage.getUUID());
        h.assertTrue(impact.isRemoved(), "Disconnected caster still targeting");
        service.reconnected(run, mage.getUUID());
        var fields = new Fields();
        fields.add(run, mage, SpellMark.Kind.RIFT, mage.position());
        var first = mark(run, SpellMark.Kind.RIFT);
        var target = mage.position().add(1,0,0);
        fields.add(run, mage, SpellMark.Kind.RIFT, target);
        var second = mark(run, SpellMark.Kind.RIFT);
        h.assertTrue(first.isRemoved() && second.position().equals(target)
                && second.radius() == Gear.SETTINGS.rift().radius(), "Rift did not move");
        h.runAfterDelay(Gear.SETTINGS.riftTicks()-1, () -> {
            fields.tick(run, (Heroes) service);
            h.assertTrue(second.isAlive(), "Rift expired early");
        });
        h.runAfterDelay(Gear.SETTINGS.riftTicks(), () -> {
            fields.tick(run, (Heroes) service);
            h.assertTrue(second.isRemoved(), "Rift leaked past expiry");
            task.cleanup();
            run.close();
            h.succeed();
        });
    }

    @GameTest(template = "kingdom/throne")
    public static void mageOverload(GameTestHelper h) {
        var run = new BattleFixture(h);
        var p = run.add("mage");
        var service = (Heroes)run.game.combat();
        var task = run.game.encounter(run);
        task.init(run);
        Mob mob = first(run);
        for (int i = 0; i < 3; i++) service.strike(run,p,mob,4,true);
        h.assertTrue(mob.getHealth() < 87 && mob.getHealth() > 83
                && service.snapshot(run,p.getUUID()).effects().isEmpty(), "Overload count " + mob.getHealth());
        h.assertTrue(service.ability(run,p.getUUID(),1) && mob.hasEffect(MobEffects.MOVEMENT_SLOWDOWN), "Frost");
        h.assertTrue(service.upgrade(run,p.getUUID(),Talent.WILDFIRE.key), "Wildfire");
        h.assertTrue(service.ability(run,p.getUUID(),0), "Meteor");
        var impact = mark(run, SpellMark.Kind.METEOR);
        float hp = mob.getHealth();
        task.tick();
        h.assertTrue(hp == mob.getHealth(), "Meteor too early");
        h.runAfterDelay(Hero.MAGE.ticks("delay"), () -> {
            task.tick();
            h.assertTrue(mob.getHealth() < hp, "Missing impact");
            var fire = mark(run, SpellMark.Kind.FIRE);
            h.assertTrue(impact.isRemoved() && fire.position().equals(impact.position())
                    && fire.radius()==impact.radius(), "Fire does not match impact");
            float after = mob.getHealth();
            task.tick();
            h.assertTrue(mob.getHealth() == after, "Double impact");
            task.cleanup();
            h.assertTrue(fire.isRemoved(), "Fire survived node cleanup");
            run.close();
            h.succeed();
        });
    }

    @GameTest(template = "kingdom/throne")
    public static void partyAndOutsider(GameTestHelper h) {
        try (var run = new BattleFixture(h); var other = new BattleFixture(h)) {
            var p = run.add("priest");
            var ally = run.add("warrior");
            run.add("mage");
            run.add("ranger");
            var stranger = other.add("warrior");
            var task = run.game.encounter(run);
            task.init(run);
            var mob = first(run);
            var c = run.game.combat();
            p.setHealth(5);
            ally.setHealth(5);
            stranger.setHealth(5);
            for (var id : run.members()) {
                h.assertTrue(c.ability(run,id,0) && c.ability(run,id,1), "Cast both");
                h.assertTrue(!c.ability(run,id,0) && !c.ability(run,id,1), "Spam");
            }
            h.assertTrue(mob.getHealth() < 100, "Smite missed");
            task.tick();
            h.assertTrue(p.getHealth() > 5 && ally.getHealth() > 5 && stranger.getHealth() == 5, "Healing leaked");
            var hp = p.getHealth();
            task.onDeath(mob.getUUID(),p.getUUID());
            task.onDeath(mob.getUUID(),p.getUUID());
            h.assertTrue(p.getHealth() == hp + Hero.PRIEST.value("grace"), "Grace did not fire once");
            for (var id : run.members()) {
                var before = c.snapshot(run,id);
                var state = c.capture(run,id);
                run.lethal(id);
                run.players.get(id).getInventory().clearContent();
                h.assertTrue(c.restore(run,id,state,.5), "Revive");
                run.dead.remove(id);
                var after = c.snapshot(run,id);
                h.assertTrue(before.firstCooldown() == after.firstCooldown()
                        && before.weaponId().equals(after.weaponId()), "Lost state");
            }
            task.cleanup();
        }
        h.succeed();
    }
}
