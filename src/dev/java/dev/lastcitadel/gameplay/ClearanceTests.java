package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Contract;
import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.fixture.FixtureContext;
import java.lang.reflect.Proxy;
import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.WorldContentManifest.*;

@GameTestHolder(Contract.MOD_ID)
@PrefixGameTestTemplate(false)
public class ClearanceTests {
    @GameTest(template = "fixture/middle")
    public static void requiredDeaths(GameTestHelper helper) {
        exercise(helper, false);
    }

    @GameTest(template = "kingdom/throne")
    public static void kingPhases(GameTestHelper helper) {
        exercise(helper, true);
    }

    private static void exercise(GameTestHelper helper, boolean throne) {
        var fixture = new FixtureContext();
        var template = Kingdom.manifest().rooms().stream()
                .filter(t -> t.role() == (throne ? Role.FINAL_BOSS : Role.BATTLE)).findFirst().orElseThrow();
        var bound = new ArrayList<UUID>();
        var markers = new ArrayList<Marker>();
        for (int x : throne ? List.of(10) : List.of(2, 6)) {
            var p = helper.absolutePos(new BlockPos(x, 2, throne ? 10 : 4));
            markers.add(new Marker(MarkerType.ENEMY, new Point(p.getX(), p.getY(), p.getZ()), ""));
        }
        var room = new PlacedRoom(template, new Point(0,0,0), 0, markers);
        // A's combat plans include a BATTLE marker before the boss room.
        var earlier = helper.absolutePos(new BlockPos(4,2,4));
        var approach = new PlacedRoom(Kingdom.manifest().rooms().stream()
                .filter(t -> t.role()==Role.BATTLE).findFirst().orElseThrow(),room.min(),0,
                List.of(new Marker(MarkerType.ENEMY,new Point(earlier.getX(),earlier.getY(),earlier.getZ()),"")));
        var context = (RunContext) Proxy.newProxyInstance(RunContext.class.getClassLoader(),
                new Class<?>[]{RunContext.class}, (proxy, method, args) -> switch (method.getName()) {
                    case "type" -> throne ? Contract.NodeType.FINAL_BOSS : fixture.type();
                    case "level" -> Optional.of(helper.getLevel());
                    case "rooms" -> throne ? List.of(approach, room) : List.of(room);
                    case "bind" -> bound.add(((Entity) args[0]).getUUID());
                    case "owns" -> bound.contains(args[0]);
                    case "fail" -> throw new AssertionError(args[0]);
                    default -> method.invoke(fixture, args);
                });
        if (throne) {
            var fight = new KingFight();
            fight.init(context);
            var king = (net.minecraft.world.entity.LivingEntity) helper.getLevel().getEntity(bound.getFirst());
            helper.assertTrue(king.blockPosition().equals(helper.absolutePos(new BlockPos(10,2,10))),
                    "Boss spawned in the approach");
            helper.assertTrue(fight.snapshot().bossPhase() == 1,"Start phase");
            king.setHealth(king.getMaxHealth() * .5f);
            for (int i=0; i<170; i++) fight.tick();
            helper.assertTrue(fight.snapshot().bossPhase()==2 && bound.size()==3,"Limit two guards");
            king.setHealth(king.getMaxHealth() * .2f);
            fight.tick();
            helper.assertTrue(fight.snapshot().bossPhase()==3,"Curse");
            fight.onDeath(bound.getLast(),fixture.playerId);
            helper.assertTrue(fixture.active(),"Guard cannot end fight");
            fight.onDeath(king.getUUID(),fixture.playerId);
            fight.onDeath(king.getUUID(),fixture.playerId);
            helper.assertTrue(!fixture.active(),"King death");
            fight.cleanup();
            helper.assertTrue(king.isRemoved(),"Cleanup");
            helper.succeed();
            return;
        }
        var task = new Clearance();
        task.init(context);
        helper.assertTrue(bound.size() == 2, "Two bound guards");
        task.onDeath(UUID.randomUUID(), fixture.playerId);
        for (var id : bound) {
            helper.assertTrue(fixture.active(), "Premature completion");
            task.onDeath(id, fixture.playerId);
            task.onDeath(id, fixture.playerId);
            helper.getLevel().getEntity(id).discard();
            task.tick();
        }
        helper.assertTrue(!fixture.active() && task.snapshot().progress() == 2, "All guards required");
        helper.assertTrue(fixture.balance() == 2 * Balance.ECONOMY.killCredit(), "One credit per bound enemy");
        task.cleanup();
        task.tick();
        helper.succeed();
    }
}
