package dev.lastcitadel.gameplay;

import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import static dev.lastcitadel.api.Contract.id;

/** Vanilla GameTestServer has no Tidewatch. Reuse the production yard geometry in its test level. */
public final class PracticeFixture implements AutoCloseable {
    public final PracticeRange range;

    public PracticeFixture(ServerLevel level, BlockPos marker) {
        for (var stand : new PracticeYard(marker).stands()) {
            var state = BuiltInRegistries.BLOCK.get(id("tide_quintain")).defaultBlockState()
                    .setValue(BlockStateProperties.HORIZONTAL_FACING, stand.face());
            level.setBlock(stand.feet(), state.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.LOWER), 2);
            level.setBlock(stand.feet().above(), state.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.UPPER), 2);
        }
        range = new PracticeRange(level.dimension(), p -> Optional.empty());
    }

    @Override public void close() { range.stop(); }
}
