package dev.lastcitadel.gameplay;

import com.mojang.authlib.GameProfile;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.Contract.MOD_ID;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public class TrainingTests {
    @GameTest(template = "kingdom/court")
    public static void serverRayMustHitTheSameUnobstructedFace(GameTestHelper h) {
        var p = new FakePlayer(h.getLevel(), new GameProfile(UUID.randomUUID(), "Practice"));
        var local = Court.TARGETS.get(1).above();
        var target = h.absolutePos(local);
        h.assertBlockPresent(Blocks.TARGET, local);
        double y = target.getY() + .5 - p.getEyeHeight();
        p.moveTo(target.getX() + 4, y, target.getZ() + .5, 90, 0);
        var hit = Training.aim(p, target);
        h.assertTrue(hit != null && Training.accuracy(hit.getLocation().subtract(target.getCenter())) == 3,
                "Front centre must score three");
        h.assertTrue(Training.aim(p, target.north(2)) == null, "Forged position");
        p.moveTo(target.getX() + 6, y, target.getZ() + .5, 90, 0);
        h.assertTrue(Training.aim(p, target) == null, "Out of reach");
        p.moveTo(target.getX() + .5, y, target.getZ() - .5, 0, 0);
        h.assertTrue(Training.aim(p, target) == null, "Side of dummy");
        p.moveTo(target.getX() + 4, y, target.getZ() + .5, 90, 0);
        h.setBlock(local.east(2), Blocks.STONE);
        h.assertTrue(Training.aim(p, target) == null, "Ray crossed a wall");
        h.succeed();
    }
}
