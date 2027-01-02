package dev.lastcitadel.gameplay;

import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

import static dev.lastcitadel.api.Contract.*;

/** Small server fixture only. No station entities or callbacks. */
@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public class TideGateTests {
    private static boolean pick(ServerLevel world,BlockPos marker,Vec3 eye,Vec3 end) {
        return TideGate.targets(world,marker,world.clip(new ClipContext(eye,end,
                ClipContext.Block.OUTLINE,ClipContext.Fluid.NONE,CollisionContext.empty())));
    }

    @GameTest(template = "fixture/lobby")
    public static void gateRequiresClearSouthFaceAndIntactKeystone(GameTestHelper h) {
        ServerLevel world=h.getLevel();
        BlockPos marker=h.absolutePos(new BlockPos(10,1,10));
        BlockPos key=TideGate.anchor(marker), lower=key.below(2);
        var heart=BuiltInRegistries.BLOCK.get(id("tide_gate")).defaultBlockState();
        var back=BuiltInRegistries.BLOCK.get(id("tide_gate_back")).defaultBlockState();
        world.setBlockAndUpdate(key,heart);
        world.setBlockAndUpdate(lower,back);
        h.assertTrue(world.getBlockEntity(key) instanceof TideGate.Heart,"Missing anchor");
        var eye=Vec3.atBottomCenterOf(marker).add(0,1.62,0);
        h.assertTrue(pick(world,marker,eye,key.getCenter()),"Lost keystone");
        h.assertTrue(pick(world,marker,eye,lower.getCenter()),"Lost lower aperture");
        h.assertTrue(!pick(world,marker,lower.north(2).getCenter(),lower.getCenter()),"Rear hit");
        world.setBlockAndUpdate(lower.south(),Blocks.STONE.defaultBlockState());
        h.assertTrue(!pick(world,marker,eye,lower.getCenter()),"Obstructed ray");
        world.setBlockAndUpdate(lower.south(),Blocks.AIR.defaultBlockState());
        world.setBlockAndUpdate(lower,Blocks.SEA_LANTERN.defaultBlockState());
        h.assertTrue(!pick(world,marker,eye,lower.getCenter()),"Unrelated block");
        world.setBlockAndUpdate(lower,back);
        world.setBlockAndUpdate(key,back);
        h.assertTrue(!pick(world,marker,eye,lower.getCenter()),"Missing keystone accepted");
        h.succeed();
    }
}
