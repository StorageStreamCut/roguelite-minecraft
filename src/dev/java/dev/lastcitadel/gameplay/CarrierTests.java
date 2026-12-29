package dev.lastcitadel.gameplay;

import java.util.UUID;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.Contract.*;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public class CarrierTests {
    @GameTest(template = "kingdom/throne")
    public static void missingCarrier(GameTestHelper h) {
        try (var run = new BattleFixture(h)) {
            var combat = run.game.combat();
            var alive = run.add("warrior").getUUID();
            var soul = run.add("warrior").getUUID();
            var task = run.game.encounter(run);
            task.init(run);
            h.assertTrue(combat.spawnCarrier(run,soul).isEmpty(),"Live player got carrier");
            combat.capture(run,soul);
            run.lethal(soul);
            var first = combat.spawnCarrier(run,soul).orElseThrow();
            h.assertTrue(combat.spawnCarrier(run,soul).orElseThrow().equals(first),"Double spawn");
            run.entities.get(first).discard();
            task.tick();
            task.tick();
            h.assertTrue(run.missing==1 && run.killed==0 && !run.alive(soul),"Technical death revived");
            var second = combat.spawnCarrier(run,soul).orElseThrow();
            h.assertTrue(!first.equals(second),"Reused missing id");
            task.onDeath(first,alive);
            task.onDeath(UUID.randomUUID(),alive);
            task.onDeath(second,alive);
            task.onDeath(second,alive);
            h.assertTrue(run.killed==1 && run.wallet.balance()==0 && task.snapshot().progress()==0,"False credit");
            run.entities.get(second).discard();
            run.lethal(alive);
            h.assertTrue(combat.spawnCarrier(run,soul).isEmpty(),"Post-wipe spawn");
            task.cleanup();
            h.assertTrue(combat.spawnCarrier(run,soul).isEmpty(),"Stale encounter");
        }
        h.succeed();
    }
}
