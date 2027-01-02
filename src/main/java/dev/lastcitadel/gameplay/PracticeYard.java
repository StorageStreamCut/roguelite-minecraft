package dev.lastcitadel.gameplay;

import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.api.Contract.id;

/** Offsets from the placed TRAINING/training marker. Never loads a missing chunk or writes a block. */
record PracticeYard(BlockPos marker) {
    record Stand(BlockPos feet, Direction face) {
        boolean present(ServerLevel level) {
            return half(level, feet, DoubleBlockHalf.LOWER)
                    && half(level, feet.above(), DoubleBlockHalf.UPPER);
        }

        private boolean half(ServerLevel level, BlockPos pos, DoubleBlockHalf half) {
            if (!level.isLoaded(pos)) return false;
            var state = level.getBlockState(pos);
            return BuiltInRegistries.BLOCK.getKey(state.getBlock()).equals(id("tide_quintain"))
                    && state.getValue(BlockStateProperties.DOUBLE_BLOCK_HALF) == half
                    && state.getValue(BlockStateProperties.HORIZONTAL_FACING) == face;
        }

        Vec3 center() { return Vec3.atBottomCenterOf(feet); }

        boolean contains(BlockPos pos) { return feet.equals(pos) || feet.above().equals(pos); }
    }

    List<Stand> stands() {
        return List.of(new Stand(marker.west(7), Direction.EAST),
                new Stand(marker.west(4).north(4), Direction.SOUTH),
                new Stand(marker.west(4).south(4), Direction.NORTH));
    }

    boolean inside(Vec3 at) {
        return new AABB(-9, -1, -6, 4, 4, 7).move(marker).contains(at);
    }
}
