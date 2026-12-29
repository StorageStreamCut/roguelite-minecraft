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
        var fixture = new FixtureContext();
        var template = fixture.rooms().getFirst().template();
        var bound = new ArrayList<UUID>();
        var markers = new ArrayList<Marker>();
        for (int x : List.of(2, 6)) {
            var p = helper.absolutePos(new BlockPos(x, 2, 4));
            markers.add(new Marker(MarkerType.ENEMY, new Point(p.getX(), p.getY(), p.getZ()), ""));
        }
        var room = new PlacedRoom(template, new Point(0,0,0), 0, markers);
        var context = (RunContext) Proxy.newProxyInstance(RunContext.class.getClassLoader(),
                new Class<?>[]{RunContext.class}, (proxy, method, args) -> switch (method.getName()) {
                    case "level" -> Optional.of(helper.getLevel());
                    case "rooms" -> List.of(room);
                    case "bind" -> bound.add(((Entity) args[0]).getUUID());
                    case "owns" -> bound.contains(args[0]);
                    case "fail" -> throw new AssertionError(args[0]);
                    default -> method.invoke(fixture, args);
                });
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
        task.cleanup();
        task.tick();
        helper.succeed();
    }
}
