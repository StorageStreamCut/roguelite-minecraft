package dev.lastcitadel.gameplay;

import com.mojang.serialization.MapCodec;
import java.util.EnumMap;
import java.util.Map;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import static dev.lastcitadel.api.Contract.MOD_ID;
import static net.minecraft.world.level.block.Block.box;
import static net.minecraft.world.level.block.state.properties.DoubleBlockHalf.LOWER;
import static net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER;

/** Static, structure-safe scenery. The builder gets BlockItems, never entities or loot. */
final class CitadelProps {
    private CitadelProps() {}

    private enum Mount { FLOOR, TABLE, CORNER, WALL, CEILING, SURFACE }

    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MOD_ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD_ID);
    private static final EnumProperty<DoubleBlockHalf> HALF = BlockStateProperties.DOUBLE_BLOCK_HALF;
    private static final BooleanProperty ON_TABLE = BooleanProperty.create("on_table");

    static void register(IEventBus bus) {
        // North-facing outline and collision, in model units. Upper cells have a local origin.
        add("trestle_table", Mount.TABLE, 0, Shapes.or(box(0,12,.5,16,14,15.5),
                box(1.5,0,1.5,4.5,12,14.5), box(11.5,0,1.5,14.5,12,14.5), box(1,4,7,15,5.5,9)));
        add("round_table", Mount.TABLE, 0, Shapes.or(box(1,12,1,15,14,15),
                box(5,3,5,11,12,11), box(2,0,2,14,3,14)));
        add("gothic_chair", Mount.FLOOR, 0, Shapes.or(box(2,0,2,14,9.5,13.5),
                box(2.5,9.5,11.5,13.5,16,13.5)), box(2.5,0,11.5,13.5,5.5,13.5));
        add("bar_stool", Mount.FLOOR, 0, box(2,0,3,14,11.5,13));
        add("bar_counter", Mount.FLOOR, 0, Shapes.or(box(0,0,1,16,14,14.5),box(0,14,0,16,16,16)));
        add("bar_corner", Mount.CORNER, 0, Shapes.or(box(0,0,1,15,14,16),box(0,14,0,16,16,16)));
        add("ale_tankards", Mount.SURFACE, 0, Shapes.or(box(2,0,4,7.5,5.5,8.5),box(8.5,0,7,14,5.5,11.5)));
        add("supper_setting", Mount.SURFACE, 0, Shapes.or(box(1,0,2,15,.5,14),
                box(3,.5,3,11.5,3.2,11),box(5.5,.5,11,11,2,13.5)));
        add("wine_service", Mount.SURFACE, 0, Shapes.or(box(.5,0,2,15.5,1.5,14),
                box(6,1.5,7,13,8.5,13),box(3,1.5,3,12,4.5,7)));
        add("candle_dish", Mount.SURFACE, 11, Shapes.or(box(3,0,3,15,2,13),box(5,2,5,11,11,11)));
        add("inn_oaths", Mount.SURFACE, 0, Shapes.or(box(.4,0,.4,15.6,1.3,15.6),
                box(1,1.3,2,15,6.6,7), box(1,1.3,9,15,8,14)));
        add("crown_chandelier", Mount.CEILING, 15, Shapes.or(box(0,3,0,16,8,16),
                box(4,8,4,12,16,12)), Shapes.or(box(3,0,3,13,9,13),box(5,9,5,11,16,11)));
        add("cross_chandelier", Mount.CEILING, 13, Shapes.or(box(1,2,5,15,12,11),
                box(5,2,1,11,12,15),box(6,0,6,10,16,10)));
        add("wall_lantern", Mount.WALL, 14, Shapes.or(box(5,1,3,11,11,8.5),
                box(7,10,4,9,15,15),box(6,5,14.5,10,16,16)));
        for (String id : new String[]{"tavern_sign", "armory_sign"}) {
            add(id, Mount.WALL, 0, Shapes.or(box(6.5,1,.5,9.5,12,13),
                    box(7,12,.5,9,15.5,15),box(6.5,7,14.5,9.5,16,16)));
        }
        add("sword_rack", Mount.FLOOR, 0, box(.5,0,3,15.5,16,13.5),
                Shapes.or(box(.5,0,5,15.5,4,10),box(2,4,5,14,10,7)));
        add("polearm_rack", Mount.FLOOR, 0, box(.5,0,2,15.5,16,13.5),
                Shapes.or(box(.5,0,4,15.5,5,10),box(2,5,5,6,14.5,7),box(8,5,5,16,12,7)));
        // B-R01 static displays. The four C-R04 bind trees have no controller or animation data.
        for (String id : new String[]{"warrior", "mage", "ranger", "priest"}) {
            add("tide_" + id, Mount.FLOOR, 0, box(2,0,2,14,16,14),
                    Shapes.or(box(1,0,1.5,15,9,14.5),box(3,9,3,13,16,13)));
        }
        add("tide_quintain", Mount.FLOOR, 0, Shapes.or(box(1,0,1,15,3,15),box(5,3,5,11,16,11)),
                Shapes.or(box(0,0,4,16,7,12),box(4,7,4,12,15,12)));
        add("tide_buckler", Mount.FLOOR, 0, Shapes.or(box(1,0,2,15,3,15),box(5,3,5,11,16,11)),
                box(1,0,3,15,13,12));
        add("tide_dress", Mount.FLOOR, 0, box(2,0,2,14,16,14),
                Shapes.or(box(.5,0,4,15.5,9,12),box(5,9,5,11,14,11)));
        add("tide_orrery", Mount.FLOOR, 10, Shapes.or(box(0,0,0,16,3,16),box(2,3,2,14,16,14)),
                box(0,0,0,16,14,16));
        for (int i = 0; i < 6; i++) {
            add("tide_call_" + i, Mount.WALL, 0, box(.6,0,13.4,15.25,15.9,16));
        }
        for (String id : new String[]{"yard", "board", "arms", "tailor", "guard", "relics", "inn", "pier",
                "portals", "square", "pier_turn", "arms_turn"}) {
            add("tide_way_" + id, Mount.WALL, 8, box(-15,1,13,31,15,16));
        }
        BLOCKS.register(bus);
        ITEMS.register(bus);
    }

    private static void add(String id, Mount mount, int light, VoxelShape outline) {
        add(id, mount, light, outline, null);
    }

    private static void add(String id, Mount mount, int light, VoxelShape outline, @Nullable VoxelShape upper) {
        var spec = new Design(mount, outline, upper);
        var properties = Properties.of().strength(1.5F).noOcclusion().noLootTable().pushReaction(PushReaction.BLOCK)
                .sound(light > 0 ? SoundType.LANTERN : SoundType.WOOD)
                .lightLevel(state -> upper != null && state.getValue(HALF) == UPPER ? 0 : light);
        if (mount == Mount.WALL || mount == Mount.CEILING || mount == Mount.SURFACE) properties.noCollission();
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock(id, spec::create, properties));
    }

    private record Design(Mount mount, VoxelShape base, @Nullable VoxelShape upper) {
        Prop create(Properties properties) {
            if (upper != null) return new Pair(properties, this);
            if (mount == Mount.SURFACE) return new Tableware(properties, this);
            return new Prop(properties, this);
        }
    }

    private static Map<Direction,VoxelShape> rotations(VoxelShape shape) {
        var shapes = new EnumMap<Direction,VoxelShape>(Direction.class);
        Direction front = Direction.NORTH;
        for (int i = 0; i < 4; i++) {
            shapes.put(front, shape);
            VoxelShape next = Shapes.empty();
            for (var b : shape.toAabbs()) {
                next = Shapes.or(next, Shapes.box(1-b.maxZ, b.minY, b.minX, 1-b.minZ, b.maxY, b.maxX));
            }
            shape = next;
            front = front.getClockWise();
        }
        return shapes;
    }

    private static class Prop extends HorizontalDirectionalBlock {
        final Design design;
        final Map<Direction,VoxelShape> shapes;

        Prop(Properties properties, Design design) {
            super(properties);
            this.design = design;
            shapes = rotations(design.base);
            registerDefaultState(defaultBlockState().setValue(FACING, Direction.NORTH));
        }

        @Override protected MapCodec<? extends HorizontalDirectionalBlock> codec() {
            return simpleCodec(design::create);
        }

        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> builder) {
            builder.add(FACING);
        }

        @Override protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
            return shapes.get(state.getValue(FACING));
        }

        @Override public BlockState getStateForPlacement(BlockPlaceContext ctx) {
            Direction face = ctx.getClickedFace();
            Direction front = design.mount == Mount.WALL && face.getAxis().isHorizontal()
                    ? face : ctx.getHorizontalDirection().getOpposite();
            return defaultBlockState().setValue(FACING, front);
        }

        @Override protected BlockState mirror(BlockState state, Mirror mirror) {
            var facing = mirror.mirror(state.getValue(FACING));
            // The outside corner exposes the front and its clockwise neighbour.
            if (design.mount == Mount.CORNER && mirror != Mirror.NONE) facing = facing.getCounterClockWise();
            return state.setValue(FACING, facing);
        }

        Direction support(BlockState state) {
            return switch (design.mount) {
                case CEILING -> Direction.UP;
                case WALL -> state.getValue(FACING).getOpposite();
                default -> Direction.DOWN;
            };
        }

        @Override protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
            Direction dir = support(state);
            return canSupportCenter(level, pos.relative(dir), dir.getOpposite());
        }

        @Override protected BlockState updateShape(BlockState state, Direction dir, BlockState neighbour,
                                                    LevelAccessor level, BlockPos pos, BlockPos next) {
            return dir == support(state) && !state.canSurvive(level, pos) ? Blocks.AIR.defaultBlockState() : state;
        }
    }

    /** Adjust the bottom by 2/16 only on the two lower dining tables. */
    private static final class Tableware extends Prop {
        private final Map<Direction,VoxelShape> low;

        Tableware(Properties properties, Design design) {
            super(properties, design);
            low = rotations(design.base.move(0, -2.0/16, 0));
            registerDefaultState(defaultBlockState().setValue(ON_TABLE, false));
        }

        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> builder) {
            super.createBlockStateDefinition(builder);
            builder.add(ON_TABLE);
        }

        @Override protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
            return (state.getValue(ON_TABLE) ? low : shapes).get(state.getValue(FACING));
        }

        private boolean onTable(BlockState below) {
            return below.getBlock() instanceof Prop prop && prop.design.mount == Mount.TABLE;
        }

        @Override public BlockState getStateForPlacement(BlockPlaceContext ctx) {
            return super.getStateForPlacement(ctx).setValue(ON_TABLE,
                    onTable(ctx.getLevel().getBlockState(ctx.getClickedPos().below())));
        }

        @Override protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
            return onTable(level.getBlockState(pos.below())) || super.canSurvive(state, level, pos);
        }

        @Override protected BlockState updateShape(BlockState state, Direction dir, BlockState neighbour,
                                                    LevelAccessor level, BlockPos pos, BlockPos next) {
            var result = super.updateShape(state, dir, neighbour, level, pos, next);
            return dir == Direction.DOWN && result.is(this) ? result.setValue(ON_TABLE, onTable(neighbour)) : result;
        }
    }


    /** The anchor is the upper cell for a hanging crown and the lower cell for furniture. */
    private static final class Pair extends Prop {
        private final Map<Direction,VoxelShape> top;
        private final DoubleBlockHalf anchor;

        Pair(Properties properties, Design design) {
            super(properties, design);
            top = rotations(design.upper);
            anchor = design.mount == Mount.CEILING ? UPPER : LOWER;
            registerDefaultState(defaultBlockState().setValue(HALF, anchor));
        }

        @Override protected void createBlockStateDefinition(StateDefinition.Builder<Block,BlockState> builder) {
            super.createBlockStateDefinition(builder);
            builder.add(HALF);
        }

        @Override protected VoxelShape getShape(BlockState state, BlockGetter level, BlockPos pos, CollisionContext ctx) {
            return (state.getValue(HALF) == UPPER ? top : shapes).get(state.getValue(FACING));
        }

        private Direction other(BlockState state) {
            return state.getValue(HALF) == LOWER ? Direction.UP : Direction.DOWN;
        }

        private boolean paired(BlockState state, BlockState neighbour) {
            return neighbour.is(this) && state.getValue(HALF) != neighbour.getValue(HALF)
                    && state.getValue(FACING) == neighbour.getValue(FACING);
        }

        @Nullable @Override public BlockState getStateForPlacement(BlockPlaceContext ctx) {
            BlockState state = super.getStateForPlacement(ctx);
            Level level = ctx.getLevel();
            BlockPos next = ctx.getClickedPos().relative(other(state));
            if (level.isOutsideBuildHeight(next) || !level.getWorldBorder().isWithinBounds(next)
                    || !level.getBlockState(next).canBeReplaced(ctx)
                    || !level.isUnobstructed(state.cycle(HALF), next, CollisionContext.empty())) return null;
            return state;
        }

        @Override public void setPlacedBy(Level level, BlockPos pos, BlockState state,
                                          @Nullable LivingEntity placer, ItemStack stack) {
            level.setBlock(pos.relative(other(state)), state.cycle(HALF), Block.UPDATE_ALL);
        }

        @Override protected boolean canSurvive(BlockState state, LevelReader level, BlockPos pos) {
            return state.getValue(HALF) == anchor ? super.canSurvive(state, level, pos)
                    : paired(state, level.getBlockState(pos.relative(other(state))));
        }

        @Override protected BlockState updateShape(BlockState state, Direction dir, BlockState neighbour,
                                                    LevelAccessor level, BlockPos pos, BlockPos next) {
            if (dir == other(state) && !paired(state, neighbour)) return Blocks.AIR.defaultBlockState();
            return super.updateShape(state, dir, neighbour, level, pos, next);
        }
    }
}
