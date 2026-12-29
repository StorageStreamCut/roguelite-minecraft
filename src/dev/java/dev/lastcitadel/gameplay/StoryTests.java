package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay.*;
import java.util.*;
import net.minecraft.gametest.framework.*;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.ItemStack;
import net.neoforged.neoforge.gametest.*;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.MarkerType;
import static dev.lastcitadel.gameplay.Omens.*;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public class StoryTests {
    private static EncounterHandler story(BattleFixture run,Omens event) {
        run.type = NodeType.EVENT;
        run.mark(MarkerType.EVENT,10,7);
        run.mark(MarkerType.ENEMY,14,13);
        while (select(run.seed)!=event) run.seed++;
        var story = run.game.encounter(run);
        story.init(run);
        run.helper.assertTrue(story instanceof EventHandler && story.snapshot().id().equals(event.key()),"Selection "+event);
        return story;
    }

    @GameTest(template="kingdom/throne",timeoutTicks=300)
    public static void refuse(GameTestHelper h) {
        for (var event : Omens.values()) try (var run = new BattleFixture(h)) {
            var p = run.add("mage");
            p.setHealth(6);
            var id = p.getUUID();
            var before = run.game.combat().snapshot(run,id);
            var task = story(run,event);
            var choices = task.choices(id);
            h.assertTrue(choices.size()>1 && choices.equals(task.choices(id)) && choices.contains(event.skip()),"Preview "+event);
            h.assertTrue(!task.choose(UUID.randomUUID(),event.decline) && !task.choose(id,EMPTY),"Forgery");
            h.assertTrue(task.choose(id,event.decline) && !task.choose(id,event.decline),"Refusal "+event);
            task.tick();
            task.expired();
            h.assertTrue(run.ends==1 && run.failure==null && run.entities.isEmpty() && run.wallet.balance()==0
                    && before.equals(run.game.combat().snapshot(run,id)),"Side effects "+event);
            task.cleanup();
        }
        h.succeed();
    }

    @GameTest(template="kingdom/throne",timeoutTicks=300)
    public static void personal(GameTestHelper h) {
        for (var event : Omens.values()) if (!event.group()) try (var run = new BattleFixture(h)) {
            var p = run.add("ranger");
            var id = p.getUUID();
            p.setHealth(5);
            var ally = run.add("priest");
            var task = story(run,event);
            var choices = task.choices(id);
            var pick = choices.getFirst();
            h.assertTrue(choices.size()==(event==TEMPLE ? 4 : 2),"Choices "+event);
            var key = pick.display().id();
            h.assertTrue(task.choose(id,key) && !task.choose(id,key) && !task.choose(id,event.decline),"Replay "+event);
            task.tick();
            h.assertTrue(run.active && task.choices(id).isEmpty() && ally.getMaxHealth()==20 &&
                    run.game.combat().snapshot(run,ally.getUUID()).effects().isEmpty(),"Party isolation");
            var fighter = ((Heroes)run.game.combat()).participant(run,id);
            var b = fighter.build;
            switch (event) {
                case ALTAR -> h.assertTrue(p.getMaxHealth()==20-RULES.sacrifice() && b.outgoing(10,false)>10,"Altar");
                case CONTRACT -> h.assertTrue(Gear.of(p.getMainHandItem().getItem()).tier==Tier.RARE
                        && b.incoming(10)>10,"Contract");
                case EXCHANGE -> h.assertTrue(Gear.of(p.getMainHandItem().getItem()).tier==Tier.RARE
                        && p.getInventory().getItem(1).is(Gear.DAGGER.item()) && !b.cursed,"Exchange");
                case FEAST -> h.assertTrue(p.getHealth()==5+20*RULES.heal()
                        && b.weakened==(event.draw(run.seed(),id).nextDouble()<RULES.poisonChance()),"Feast");
                case FORGE -> h.assertTrue(pick.cost()==RULES.forgePrice() && b.weapon(Gear.BOW,10)>10,"Forge");
                case MIRROR -> h.assertTrue(b.cooldown(0)!=b.cooldown(1),"Mirror");
                case TEMPLE -> h.assertTrue(b.amount(Talent.find(key))>0,"Temple");
                default -> throw new AssertionError(event);
            }
            var before = run.game.combat().snapshot(run,id);
            var copy = run.game.combat().capture(run,id);
            run.lethal(id);
            p.getInventory().clearContent();
            h.assertTrue(run.game.combat().restore(run,id,copy,.5),"Restore "+event);
            run.dead.remove(id);
            var after = run.game.combat().snapshot(run,id);
            h.assertTrue(before.maxHp()==after.maxHp() && before.effects().equals(after.effects())
                    && before.weaponId().equals(after.weaponId()),"Lost event effects "+event);
            for (int i=1;i<=RULES.decisionTicks();i++) task.tick();
            h.assertTrue(run.ends==1 && run.failure==null && !task.choose(ally.getUUID(),event.decline),"AFK "+event);
            task.cleanup();
            run.game.combat().cleanup(run.run,id);
            h.assertTrue(p.getMaxHealth()==20,"Leaked modifier "+event);
        }
        h.succeed();
    }

    @GameTest(template="kingdom/throne")
    public static void waitingForLivingOnly(GameTestHelper h) {
        try (var run = new BattleFixture(h)) {
            var leader = run.add("priest").getUUID();
            var spectator = run.add("warrior").getUUID();
            run.lethal(spectator);
            var task = story(run,TEMPLE);
            h.assertTrue(task.choices(spectator).isEmpty() && task.snapshot().goal()==1
                    && task.choose(leader,TEMPLE.decline),"Spectator received a ballot");
            task.tick();
            h.assertTrue(run.ends==1 && run.failure==null,"Waited for a dead player");
            task.cleanup();
        }
        h.succeed();
    }

    @GameTest(template="kingdom/throne")
    public static void invalidDeals(GameTestHelper h) {
        try (var run = new BattleFixture(h)) {
            var p = run.add("warrior");
            p.getAttribute(Attributes.MAX_HEALTH).setBaseValue(RULES.sacrifice());
            var task = story(run,ALTAR);
            h.assertTrue(task.choices(p.getUUID()).equals(List.of(ALTAR.skip()))
                    && !task.choose(p.getUUID(),ALTAR.accept),"Sacrifice below one HP");
            task.cleanup();
        }
        for (var event : List.of(CONTRACT,EXCHANGE,FORGE)) try (var run = new BattleFixture(h)) {
            var p = run.add("ranger");
            var task = story(run,event);
            var key = task.choices(p.getUUID()).getFirst().display().id();
            p.getInventory().setItem(1,new ItemStack(Items.DIAMOND));
            h.assertTrue(!task.choose(p.getUUID(),key) && p.getInventory().getItem(1).is(Items.DIAMOND)
                    && run.game.combat().snapshot(run,p.getUUID()).effects().isEmpty(),"Partial grant "+event);
            task.cleanup();
        }
        try (var run = new BattleFixture(h)) {
            var p = run.add("ranger");
            run.type = NodeType.CHEST_GOLD;
            h.assertTrue(run.game.combat().equip(run,p.getUUID(),Gear.ORDER.display.id()),"Setup relic");
            var task = story(run,EXCHANGE);
            h.assertTrue(task.choices(p.getUUID()).equals(List.of(EXCHANGE.skip())),"Downgraded a relic");
            task.cleanup();
        }
        h.succeed();
    }

    @GameTest(template="kingdom/throne")
    public static void battle(GameTestHelper h) {
        for (var event : List.of(TRIAL,MIMIC)) for (int outcome=0;outcome<3;outcome++)
            try (var run = new BattleFixture(h)) {
                var id = run.add("warrior").getUUID();
                var ally = run.add("mage").getUUID();
                var task = story(run,event);
                var combat = run.game.combat();
                h.assertTrue(!combat.ability(run,id,1) && !task.choose(ally,event.accept)
                        && !task.choose(ally,event.decline),"Non-leader or early combat");
                h.assertTrue(task.choose(id,event.accept) && !task.choose(id,event.accept),"Duplicate start");
                task.tick();
                h.assertTrue(combat.ability(run,id,1) && run.entities.size()==(event==TRIAL ? 3 : 1),"No fight "+event);
                task.onDeath(UUID.randomUUID(),id);
                if (outcome==1) run.entities.values().iterator().next().discard();
                else if (outcome==2) { run.lethal(id); run.lethal(ally); }
                else for (var e : run.entities.values()) {
                    task.onDeath(e.getUUID(),id);
                    task.onDeath(e.getUUID(),id);
                    e.discard();
                }
                task.tick();
                task.tick();
                task.expired();
                int credit = event==TRIAL ? RULES.trialCoins() : RULES.mimicCoins();
                h.assertTrue(run.ends==1 && (run.failure==null)==(outcome==0)
                        && run.wallet.balance()==(outcome==0 ? credit : 0),"Reward "+event+" "+outcome);
                task.cleanup();
                h.assertTrue(run.entities.values().stream().allMatch(Entity::isRemoved),"Wave leaked");
            }
        h.succeed();
    }
}
