package dev.lastcitadel.exhibit;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;

/** Use actual placed C-R01/C-R02 blocks in a new flat world. */
final class Gallery {
    static final String SAVE = "Oaths-C05";
    static final int Y = -59;

    private static Block prop(String id) {
        return BuiltInRegistries.BLOCK.get(ResourceLocation.fromNamespaceAndPath("lastcitadel", id));
    }

    private static void set(ServerLevel level, BlockPos pos, Block block) {
        level.setBlock(pos, block.defaultBlockState(), 2);
    }

    private static void arcade(ServerLevel level, BlockPos origin, Direction normal, int range) {
        for (int i = -range; i <= range; i++) {
            BlockPos wall = origin.relative(normal.getClockWise(), i);
            int bay = Math.abs(Math.floorMod(i, 6) - 3);
            for (int h = 0; h <= 8; h++) {
                BlockPos at = wall.above(h);
                Block masonry = (i + h) % 7 == 0 ? Blocks.CRACKED_DEEPSLATE_BRICKS : Blocks.DEEPSLATE_BRICKS;
                if (bay == 0 && h > 0 && h < 6) masonry = Blocks.RED_TERRACOTTA;
                set(level, at, masonry);
                if (h == 0 || h >= 6 || bay == 3 || (bay == 2 && h == 5)) {
                    set(level, at.relative(normal), h == 0 || h == 6 ? Blocks.POLISHED_DEEPSLATE : Blocks.DEEPSLATE_TILES);
                }
            }
            if (bay == 3) {
                var column = wall.relative(normal, 2);
                for (int h = 0; h < 4; h++) {
                    set(level, column.above(h), prop(h == 0 ? "pier_base" : h == 3 ? "pier_cap" : "pier_shaft"));
                }
                set(level, column.above(4), Blocks.CHISELED_DEEPSLATE);
                set(level, column.above(5), Blocks.POLISHED_DEEPSLATE);
                level.setBlock(column.above(3).relative(normal), prop("sun_cresset").defaultBlockState()
                        .setValue(BlockStateProperties.HORIZONTAL_FACING, normal), 2);
            }
        }
    }

    static void build(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        if (!level.getServer().getWorldData().getLevelName().equals(SAVE)) throw new IllegalStateException();
        level.setDayTime(6000);
        level.setWeatherParameters(100000, 0, false, false);
        for (int x = -21; x <= 21; x++) {
            for (int z = -9; z <= 15; z++) {
                Block floor = (3 * x + z) % 7 == 0 ? Blocks.CRACKED_STONE_BRICKS : Blocks.STONE_BRICKS;
                if (Math.abs(z) == 2) floor = x % 6 == 0 ? Blocks.CHISELED_TUFF : Blocks.POLISHED_DEEPSLATE;
                if (Math.abs(z) > 2) floor = Blocks.TUFF_BRICKS;
                if (Review.ENABLED) {
                    // Keep the entire blade arc over quiet, matte slate.
                    int ring = Math.max(Math.abs(x), Math.abs(z));
                    floor = ring < 5 ? Blocks.CYAN_TERRACOTTA
                            : ring == 5 ? Blocks.POLISHED_DEEPSLATE : Blocks.DEEPSLATE_BRICKS;
                    // Paving joints provide fixed references for the traveling camera.
                    if (Review.CLASSES && ring < 5 && Math.abs(x) == 1) {
                        floor = Blocks.POLISHED_DEEPSLATE;
                    }
                }
                set(level, new BlockPos(x, Y - 1, z), floor);
            }
        }
        arcade(level, new BlockPos(0, Y, -9), Direction.SOUTH, 21);
        int side = Review.ENABLED ? 14 : 21;
        arcade(level, new BlockPos(-side, Y, 3), Direction.EAST, 12);
        arcade(level, new BlockPos(side, Y, 3), Direction.WEST, 12);
        arcade(level, new BlockPos(0, Y, 15), Direction.NORTH, 21);
        player.getAbilities().flying = true;
        player.onUpdateAbilities();
        // The rear view across the quiver looks straight towards the operator.
        // Leave the flying client above the stage, clear of the reverse angle.
        player.teleportTo(level, .5, Y + (Review.CLASSES ? 8.15 : .15), 10.5, 180, 5);
    }
}
