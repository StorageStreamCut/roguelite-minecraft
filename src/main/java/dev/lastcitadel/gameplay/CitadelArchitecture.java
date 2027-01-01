package dev.lastcitadel.gameplay;

import com.mojang.serialization.MapCodec;
import java.util.EnumMap;
import java.util.Map;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.DoubleHighBlockItem;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockSetType;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import static dev.lastcitadel.api.Contract.MOD_ID;
import static dev.lastcitadel.api.Contract.id;
import static net.minecraft.world.level.block.Block.box;
import static net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER;
import static net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER;

/** Native door hinges and shared, structure-safe block states for the C-R02 and C-R03 kits. */
final class CitadelArchitecture {
    private CitadelArchitecture() {}

    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MOD_ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD_ID);
    private static final EnumProperty<DoubleBlockHalf> HALF = BlockStateProperties.DOUBLE_BLOCK_HALF;

    static void register(IEventBus bus) {
        for (String name : new String[]{"vesper_door", "vigil_door"}) {
            var door = BLOCKS.registerBlock(name, p -> new DoorBlock(BlockSetType.DARK_OAK, p),
                    properties().strength(3F));
            ITEMS.registerItem(name, p -> new DoubleHighBlockItem(door.get(), p));
        }

        stone("pier_base", Shapes.or(box(0,0,0,16,4,16), box(1,4,1,15,16,15)));
        stone("pier_shaft", box(2,0,2,14,16,14));
        stone("pier_cap", Shapes.or(box(2,0,2,14,8,14), box(0,8,0,16,16,16)));
        stone("spire_base", Shapes.or(box(1,0,1,15,4,15), box(2,4,2,14,16,14)));
        stone("spire_shaft", box(3.5,0,3.5,12.5,16,12.5));
        stone("spire_cap", Shapes.or(box(3,0,3,13,9,13), box(1,9,1,15,16,15)));
        // No boxes extend into the 3/4/3 air columns of the hall socket.
        add("arch_spring_left", SoundType.STONE, 0, false, "arch_spring_right",
                Shapes.or(box(0,0,1,5,8,15), box(0,8,1,10,16,15)),
                Shapes.or(box(4,0,1,16,7,15), box(10,7,1,16,12,15)));
        add("arch_spring_right", SoundType.STONE, 0, false, "arch_spring_left",
                Shapes.or(box(11,0,1,16,8,15), box(6,8,1,16,16,15)),
                Shapes.or(box(0,0,1,12,7,15), box(0,7,1,6,12,15)));
        add("arch_spire", SoundType.STONE, 0, false, null,
                box(2,0,2,14,16,14), Shapes.or(box(3,0,3,13,6,13), box(6,6,6,10,16,10)));
        stone("arch_key", Shapes.or(box(0,8,1,16,16,15), box(5,4,2,11,8,14)));
        stone("arch_finial", Shapes.or(box(2,0,3,14,9,13), box(6,9,5,10,16,11)));
        stone("lancet_hood", Shapes.or(box(0,0,2,4,10,14), box(12,0,2,16,10,14), box(2,9,2,14,16,14)));
        stone("lancet_tip", Shapes.or(box(1,0,3,15,5,13), box(5,5,3,11,15,13)));

        for (String name : new String[]{"gate_winch","gate_chain","gate_lintel","gate_grate","gate_teeth"}) {
            var shape = switch (name) {
                case "gate_winch", "gate_chain" -> box(0,0,0,16,16,15);
                case "gate_lintel" -> box(0,0,1,16,16,15);
                default -> box(0,0,6,16,16,10);
            };
            add(name, SoundType.METAL, 0, false, null, shape, null);
        }
        var glass = box(0,0,6,16,16,10);
        for (int x = 0; x < 3; x++) {
            for (int y = 0; y < 4; y++) {
                add("rose_" + x + y, SoundType.GLASS, 0, false, "rose_" + (2-x) + y, glass, null);
            }
        }
        for (String part : new String[]{"foot", "mid", "head"}) {
            add("nocturne_" + part, SoundType.GLASS, 0, false, null, glass, null);
        }

        add("sun_cresset", SoundType.LANTERN, 15, true, null,
                Shapes.or(box(3,2,2,13,13,10), box(6,1,9,10,15,16)), null);
        add("moon_cresset", SoundType.LANTERN, 12, true, null,
                Shapes.or(box(5,1,3,11,16,10), box(6,1,9,10,15,16)), null);
        for (String house : new String[]{"dawn", "dusk"}) {
            add("banner_" + house, SoundType.WOOL, 0, true, null,
                    box(1,1,10,15,16,12), box(0,0,10,16,15,16));
            add("arms_" + house, SoundType.METAL, 0, true, null, box(0,0,11,16,16,16), null);
        }
        KingdomRuins.register();
        BLOCKS.register(bus);
        ITEMS.register(bus);
    }

    private static Properties properties() {
        return Properties.of().strength(2F).noOcclusion().noLootTable().pushReaction(PushReaction.BLOCK);
    }

    private static void stone(String name, VoxelShape outline) {
        add(name, SoundType.STONE, 0, false, null, outline, null);
    }

    private static void add(String name, SoundType sound, int light, boolean wall, @Nullable String reflection,
                            VoxelShape lower, @Nullable VoxelShape upper) {
        add(name, sound, light, wall ? Mount.WALL : Mount.STANDING, reflection, lower, upper);
    }

    enum Mount { STANDING, WALL, CHAIN, HANGING, SCATTER }

    static void add(String name, SoundType sound, int light, Mount mount, @Nullable String reflection,
                    VoxelShape lower, @Nullable VoxelShape upper) {
        var spec = new Spec(mount, reflection, lower, upper);
        var settings = properties().sound(sound).lightLevel(state -> light);
        if (mount == Mount.WALL || mount == Mount.CHAIN || mount == Mount.SCATTER) settings.noCollission();
        var block = BLOCKS.registerBlock(name, spec::create, settings);
        if (mount == Mount.HANGING && upper != null) {
            ITEMS.registerItem(name, p -> new BlockItem(block.get(), p) {
                // Click the underside of the beam or chain. The first free cell is the upper half.
                @Nullable @Override public BlockPlaceContext updatePlacementContext(BlockPlaceContext ctx) {
                    if (ctx.getClickedFace() != Direction.DOWN) return ctx;
                    BlockPos base = ctx.getClickedPos().below();
                    var target = BlockPlaceContext.at(ctx, base, Direction.DOWN);
                    return target.replacingClickedOnBlock() && !ctx.getLevel().isOutsideBuildHeight(base)
                            && ctx.getLevel().getWorldBorder().isWithinBounds(base) ? target : null;
                }
            });
        } else {
            ITEMS.registerSimpleBlockItem(block);
        }
    }

    private record Spec(Mount mount, @Nullable String reflection, VoxelShape lower, @Nullable VoxelShape upper) {
        Piece create(Properties properties) {
            return upper == null ? new Piece(properties, this) : new DoublePiece(properties, this);
        }
    }

    private static Map<Direction,VoxelShape> rotated(VoxelShape north) {
        var result = new EnumMap<Direction,VoxelShape>(Direction.class);
        Direction front = Direction.NORTH;
        for (int i = 0; i < 4; i++) {
            result.put(front, north);
            var next = Shapes.empty();
            for (var b : north.toAabbs()) {
                next = Shapes.or(next, Shapes.box(1-b.maxZ, b.minY, b.minX, 1-b.minZ, b.maxY, b.maxX));
            }
            north = next;
            front = front.getClockWise();
        }
        return result;
    }

    private static class Piece extends HorizontalDirectionalBlock {
        final Spec spec;
        final Map<Direction,VoxelShape> lower;

        Piece(Properties properties, Spec spec) {
            super(properties);
            this.spec = spec;
            lower = rotated(spec.lower);
            registerDefaultState(defaultBlockState().setValue(FACING, Direction.NORTH));
        }

        @Override protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
            return simpleCodec(spec::create);
        }

        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> builder) {
            builder.add(FACING);
        }

        @Override protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
            return lower.get(state.getValue(FACING));
        }

        @Nullable @Override public BlockState getStateForPlacement(BlockPlaceContext ctx) {
            Direction front = spec.mount == Mount.WALL ? ctx.getClickedFace() : ctx.getHorizontalDirection().getOpposite();
            if (!front.getAxis().isHorizontal()) return null;
            return defaultBlockState().setValue(FACING, front);
        }

        @Override protected BlockState mirror(BlockState state, Mirror mirror) {
            if (mirror == Mirror.NONE) return state;
            Direction facing = mirror.mirror(state.getValue(FACING));
            if (spec.reflection == null) return state.setValue(FACING, facing);
            var opposite = BuiltInRegistries.BLOCK.get(id(spec.reflection)).defaultBlockState().setValue(FACING, facing);
            return spec.upper == null ? opposite : opposite.setValue(HALF, state.getValue(HALF));
        }

        @Override protected boolean canSurvive(BlockState state, LevelReader world, BlockPos pos) {
            if (spec.mount == Mount.CHAIN || spec.mount == Mount.HANGING) {
                var support = world.getBlockState(pos.above()).getBlock();
                return (support instanceof Piece p && p.spec.mount == Mount.CHAIN)
                        || canSupportCenter(world, pos.above(), Direction.DOWN);
            }
            if (spec.mount != Mount.WALL) return true;
            Direction front = state.getValue(FACING);
            return canSupportCenter(world, pos.relative(front.getOpposite()), front);
        }

        @Override protected BlockState updateShape(BlockState state, Direction dir, BlockState neighbour,
                                                    LevelAccessor world, BlockPos pos, BlockPos next) {
            boolean check = switch (spec.mount) {
                case WALL -> dir == state.getValue(FACING).getOpposite();
                case HANGING, CHAIN -> dir == Direction.UP;
                default -> false;
            };
            return check && !state.canSurvive(world, pos) ? Blocks.AIR.defaultBlockState() : state;
        }
    }

    /** The upper and lower cells travel together in a structure. Banners fix to the upper bracket. */
    private static final class DoublePiece extends Piece {
        private final Map<Direction,VoxelShape> upper;

        DoublePiece(Properties properties, Spec spec) {
            super(properties, spec);
            upper = rotated(spec.upper);
            registerDefaultState(defaultBlockState().setValue(HALF, LOWER));
        }

        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> builder) {
            super.createBlockStateDefinition(builder);
            builder.add(HALF);
        }

        @Override protected VoxelShape getShape(BlockState state, BlockGetter world, BlockPos pos, CollisionContext ctx) {
            return (state.getValue(HALF) == UPPER ? upper : lower).get(state.getValue(FACING));
        }

        @Nullable @Override public BlockState getStateForPlacement(BlockPlaceContext ctx) {
            var state = super.getStateForPlacement(ctx);
            if (state == null) return null;
            Level level = ctx.getLevel();
            BlockPos above = ctx.getClickedPos().above();
            if (level.isOutsideBuildHeight(above) || !level.getWorldBorder().isWithinBounds(above)
                    || !level.getBlockState(above).canBeReplaced(ctx)
                    || !level.isUnobstructed(state.setValue(HALF, UPPER), above, CollisionContext.empty())) return null;
            return state;
        }

        @Override public void setPlacedBy(Level world, BlockPos pos, BlockState state,
                                          @Nullable LivingEntity owner, ItemStack stack) {
            world.setBlock(pos.above(), state.setValue(HALF, UPPER), Block.UPDATE_ALL);
        }

        @Override protected boolean canSurvive(BlockState state, LevelReader world, BlockPos pos) {
            return super.canSurvive(state, world, state.getValue(HALF) == UPPER ? pos : pos.above());
        }

        @Override protected BlockState updateShape(BlockState state, Direction dir, BlockState neighbour,
                                                    LevelAccessor world, BlockPos pos, BlockPos next) {
            if (dir == (state.getValue(HALF) == LOWER ? Direction.UP : Direction.DOWN)) {
                // Templates are installed bottom-up. When the partner arrives, the chain
                // can still be absent. Only the upper half checks changes to the anchor.
                boolean paired = neighbour.is(this) && neighbour.getValue(HALF) != state.getValue(HALF)
                        && neighbour.getValue(FACING) == state.getValue(FACING);
                return paired ? state : Blocks.AIR.defaultBlockState();
            }
            return super.updateShape(state, dir, neighbour, world, pos, next);
        }
    }
}
