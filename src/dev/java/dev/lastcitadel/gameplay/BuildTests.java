package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.gameplay.Talent.*;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public class BuildTests {
    @GameTest(template = "kingdom/throne")
    public static void treasureTimeout(GameTestHelper h) {
        for (var kind : NodeType.values()) if (kind.chest()) try (var run = new BattleFixture(h)) {
            var p = run.add("mage");
            run.type = kind;
            run.mark(MarkerType.CHEST,10,14);
            var chest = run.game.encounter(run);
            chest.init(run);
            var model = (Landmark)run.entities.values().iterator().next();
            h.assertTrue(model.form().name().equals(kind.name()) && !model.isPickable(),"Wrong model or second hitbox");
            chest.onInteract(p.getUUID(),run.marks.getLast());
            for (int i=1;i<Balance.ECONOMY.chestWait();i++) chest.tick();
            h.assertTrue(run.ends==0 && model.state()==0,"Distant or early opening");
            chest.tick();
            chest.expired();
            h.assertTrue(run.ends==1 && run.failure==null && model.state()==1,"Chest did not open exactly once");
            chest.cleanup();
            h.assertTrue(model.isRemoved(),"Leaked model");
        }
        h.succeed();
    }

    @GameTest(template = "kingdom/throne")
    public static void rewardAndRestore(GameTestHelper h) {
        try (var run = new BattleFixture(h)) {
            var p = run.add("warrior");
            var id = p.getUUID();
            var other = run.add("mage");
            var c = run.game.combat();
            var speed = p.getAttribute(Attributes.MOVEMENT_SPEED);
            double base = speed.getValue();
            run.type = NodeType.CHEST_BRONZE;
            run.mark(MarkerType.CHEST,10,10);
            var chest = run.game.encounter(run);
            chest.init(run);
            chest.init(run);
            var marker = run.marks.getLast();
            chest.onInteract(java.util.UUID.randomUUID(),marker);
            chest.onInteract(id,run.marks.getFirst());
            h.assertTrue(run.ends==0 && run.active,"False opening");
            chest.onInteract(id,marker);
            chest.onInteract(id,marker);
            h.assertTrue(run.ends == 1 && run.failure == null && !run.active && run.wallet.balance() == 0, "A owns credit");
            chest.cleanup();
            h.assertTrue(run.entities.values().stream().allMatch(e -> e.isRemoved()), "Treasure leaked");
            h.assertTrue(run.game.chestCredit(run) == Balance.ECONOMY.bronze(), "Credit");
            h.assertTrue(c.upgrade(run,id,VITALITY.key) && c.upgrade(run,id,STRIDE.key), "Cleared reward");
            h.assertTrue(p.getMaxHealth() == 24 && speed.getValue() > base && other.getMaxHealth() == 20, "Attributes");
            h.assertTrue(!c.upgrade(run,id,WILDFIRE.key) && !c.upgrade(run,id,EMPTY), "Foreign upgrade");
            double boosted = speed.getValue();
            run.type = NodeType.BATTLE;
            run.active = true;
            h.assertTrue(c.upgrade(run,id,FOCUS.key) && c.upgrade(run,id,MOMENTUM.key), "Skills");
            h.assertTrue(c.upgrade(run,id,WAVE.key) && !c.upgrade(run,id,WAVE.key), "Stack limit");
            var task = run.game.encounter(run);
            task.init(run);
            var mob = (Mob) run.entities.values().stream().filter(Mob.class::isInstance).findFirst().orElseThrow();
            h.assertTrue(c.ability(run,id,0) && mob.getHealth() < mob.getMaxHealth(), "Ram wave");
            h.assertTrue(c.snapshot(run,id).firstCooldown() == 216, "Cooldown");
            task.onDeath(mob.getUUID(),id);
            task.onDeath(mob.getUUID(),id);
            var before = c.snapshot(run,id);
            h.assertTrue(before.firstCooldown() == 196, "Momentum once");
            var copy = c.capture(run,id);
            run.lethal(id);
            p.getInventory().clearContent();
            h.assertTrue(c.restore(run,id,copy,.5), "Restore");
            run.dead.remove(id);
            h.assertTrue(p.getHealth() == 12 && p.getMaxHealth() == 24 && speed.getValue() == boosted
                    && c.snapshot(run,id).effects().equals(before.effects()), "Duplicated modifiers");
            task.cleanup();
            c.cleanup(run.runId(),id);
            h.assertTrue(p.getMaxHealth() == 20 && speed.getValue() == base, "Leaked stats");
        }
        h.succeed();
    }
}
