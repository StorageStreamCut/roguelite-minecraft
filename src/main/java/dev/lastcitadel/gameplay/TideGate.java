package dev.lastcitadel.gameplay;

import java.util.function.Supplier;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.EntityBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BlockEntityType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import static dev.lastcitadel.api.Contract.MOD_ID;

/** A stationary Tidewatch aperture. No ticker, menus, packets, station ownership or run logic. */
public final class TideGate {
    public static final String TAG = "kingdom";
    public static final double CENTRE = 2.76;
    public static final double RX = 2.52, RY = 3.28;
    // Shape queries do not initialise game registries. A single physical block entity anchors the visual.
    private static final class Registry {
        private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MOD_ID);
        private static final DeferredRegister<BlockEntityType<?>> TYPES =
                DeferredRegister.create(Registries.BLOCK_ENTITY_TYPE, MOD_ID);
        private static final Supplier<Block> BACK = BLOCKS.registerBlock("tide_gate_back", Block::new, backing());
        private static final Supplier<Block> HEART = BLOCKS.registerBlock("tide_gate", Keystone::new, backing());
        private static final Supplier<BlockEntityType<Heart>> TYPE = TYPES.register("tide_gate",
                () -> BlockEntityType.Builder.of(Heart::new, HEART.get()).build(null));
    }

    public static BlockEntityType<Heart> type() { return Registry.TYPE.get(); }

    private TideGate() {}

    static void register(IEventBus bus) {
        Registry.BLOCKS.register(bus);
        Registry.TYPES.register(bus);
    }

    private static BlockBehaviour.Properties backing() {
        // Keep the old 7 x 7 wall's full collision and light. The south surface is the ray plane.
        return BlockBehaviour.Properties.ofFullCopy(Blocks.SEA_LANTERN).lightLevel(state -> 12).noLootTable();
    }

    private static final class Keystone extends Block implements EntityBlock {
        Keystone(Properties properties) { super(properties); }
        @Override public BlockEntity newBlockEntity(BlockPos pos, BlockState state) { return new Heart(pos, state); }
    }

    public static final class Heart extends BlockEntity {
        public Heart(BlockPos pos, BlockState state) { super(type(), pos, state); }
    }

    /** Marker is PORTAL/kingdom in world coordinates, already translated by the lobby origin. */
    public static BlockPos anchor(BlockPos marker) { return marker.north(3).above(3); }

    /** Exact mask in the mouth of the arch, independent of the animated ribbons. */
    public static boolean inside(BlockPos marker, Vec3 point) {
        double x = (point.x - marker.getX() - .5) / RX;
        double h = point.y - marker.getY();
        double y = (h - CENTRE) / RY;
        return h >= 0 && x*x + y*y <= 1 && Math.abs(point.z - (marker.getZ() - 2)) < .001;
    }

    /** Geometric predicate only. A must validate dimension, station tag, reach, LOS and membership. */
    public static boolean targets(BlockGetter level, BlockPos marker, BlockHitResult hit) {
        if (hit.getType() != HitResult.Type.BLOCK || hit.getDirection() != Direction.SOUTH
                || hit.isInside() || !inside(marker, hit.getLocation())) return false;
        BlockPos at = hit.getBlockPos(), key = anchor(marker);
        Vec3 p = hit.getLocation();
        if (at.getZ() != key.getZ() || Math.abs(at.getX()-key.getX()) > 3 || Math.abs(at.getY()-key.getY()) > 3
                || Math.abs(p.x - at.getX() - .5) > .501
                || Math.abs(p.y - at.getY() - .5) > .501) return false;
        return level.getBlockState(key).is(Registry.HEART.get())
                && (at.equals(key) || level.getBlockState(at).is(Registry.BACK.get()));
    }
}
