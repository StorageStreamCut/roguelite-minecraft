package dev.lastcitadel.gameplay;

import java.util.HashSet;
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
    public static void threeSoulsAtThrone(GameTestHelper h) {
        try (var run = new BattleFixture(h)) {
            run.type = NodeType.FINAL_BOSS;
            run.marks.clear();
            var throne = Kingdom.manifest().rooms().stream()
                    .filter(r -> r.structure().equals(id("kingdom/throne"))).findFirst().orElseThrow();
            for (var m : throne.markers()) run.mark(m.type(), m.at().x(), m.at().z());
            var survivor = run.add("warrior").getUUID();
            var combat = run.game.combat();
            for (String role : new String[]{"mage", "priest", "ranger"}) {
                var soul = run.add(role).getUUID();
                combat.capture(run,soul);
                run.lethal(soul);
            }
            var task = run.game.encounter(run);
            task.init(run);
            var ids = new HashSet<UUID>();
            for (var soul : run.dead) {
                var carrier = combat.spawnCarrier(run,soul).orElseThrow();
                h.assertTrue(ids.add(carrier) && run.entities.get(carrier).isCurrentlyGlowing(), "Carrier collision");
                h.assertTrue(combat.spawnCarrier(run,soul).orElseThrow().equals(carrier), "Duplicate carrier");
            }
            h.assertTrue(ids.size()==3 && run.entities.size()==4, "Expected king and three carriers");
            for (var carrier : ids) {
                task.onDeath(carrier,survivor);
                task.onDeath(carrier,survivor);
                run.entities.get(carrier).discard();
            }
            h.assertTrue(run.killed==3 && run.ends==0 && run.wallet.balance()==0, "Incorrect soul credit");
            task.cleanup();
            h.assertTrue(run.entities.values().stream().allMatch(e -> e.isRemoved()), "Leftover king");
        }
        h.succeed();
    }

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
