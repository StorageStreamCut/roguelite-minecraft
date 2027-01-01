package dev.lastcitadel.gameplay;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.GlazedTerracottaBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import static dev.lastcitadel.api.Contract.MOD_ID;
import static dev.lastcitadel.gameplay.CitadelArchitecture.Mount.SCATTER;
import static dev.lastcitadel.gameplay.CitadelArchitecture.Mount.STANDING;
import static net.minecraft.world.level.block.Block.box;
import static net.minecraft.world.phys.shapes.Shapes.or;

/** Materials unique to the ruined streets. All ruins and props remain ordinary persistent blocks. */
final class KnellMaterials {
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MOD_ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD_ID);

    private KnellMaterials() {}

    static void register(IEventBus bus) {
        blocks(Blocks.TUFF_BRICKS, 0, "sett", "stone", "pale", "soot", "coping", "plaster",
                "vermilion", "moss", "mud", "drain", "rosette");
        blocks(Blocks.DARK_OAK_PLANKS, 0, "oak", "stud", "herringbone", "shutter", "shingles");
        blocks(Blocks.RED_WOOL, 0, "madder", "indigo", "canvas", "damask", "brocade");
        blocks(Blocks.BRICKS, 0, "kiln");
        blocks(Blocks.WAXED_WEATHERED_CUT_COPPER, 0, "verdigris");
        blocks(Blocks.STONE_BRICKS, 7, "ruby", "azure", "ice");
        blocks(Blocks.STONE_BRICKS, 0, "blind");
        blocks(Blocks.STONE_BRICKS, 5, "crack");
        blocks(Blocks.STONE_BRICKS, 8, "window");
        blocks(Blocks.STONE_BRICKS, 9, "hearth");
        blocks(Blocks.STONE_BRICKS, 12, "rift", "waylight");
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("knell_iris", Panel::new,
                Properties.ofFullCopy(Blocks.STONE_BRICKS).lightLevel(state -> 9).noLootTable()));
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("knell_dial", Panel::new,
                Properties.ofFullCopy(Blocks.CUT_COPPER).sound(SoundType.COPPER).noLootTable()));
        weathered();
        BLOCKS.register(bus);
        ITEMS.register(bus);
    }

    // Separate IDs keep the other three templates and the approved lobby visually intact.
    private static void weathered() {
        blocks(Blocks.TUFF_BRICKS, 0, "ruin_sett", "ruin_shale", "ruin_pale", "ruin_soot", "ruin_silt",
                "ruin_slick", "ruin_rot", "ruin_course", "ruin_render", "ruin_ochre", "ruin_kiln",
                "ruin_scar", "ruin_pox", "ruin_slate", "ruin_lead");
        blocks(Blocks.CUT_COPPER, 0, "ruin_rust", "ruin_drain");
        blocks(Blocks.DARK_OAK_PLANKS, 0, "ruin_coal", "ruin_lath", "ruin_shutter", "ruin_plank");
        blocks(Blocks.BROWN_WOOL, 0, "ruin_rose", "ruin_woad", "ruin_flax");
        blocks(Blocks.STONE_BRICKS, 4, "ruin_blight");
        blocks(Blocks.STONE_BRICKS, 9, "ruin_embers");
        // Decorative fragments and trailing threads never impede combat or pathfinding.
        fragment("rubble", SoundType.STONE, 0, box(0,0,0,16,6,16));
        fragment("spall", SoundType.STONE, 0, box(0,0,1,16,3,15));
        fragment("sticks", SoundType.WOOD, 0, box(0,0,0,16,4,16));
        fragment("thorns", SoundType.GRASS, 0, box(1,0,1,15,12,15));
        fragment("roots", SoundType.ROOTS, 0, box(1,0,9,15,16,16));
        fragment("rust_chain", SoundType.CHAIN, 0, box(5,0,5,11,16,11));
        fragment("brand", SoundType.WOOD, 14, box(4,0,4,12,14,12));
        fragment("red", SoundType.WOOL, 0, box(0,0,4,16,16,12));
        fragment("blue", SoundType.WOOL, 0, box(0,0,4,16,16,12));
        fragment("linen", SoundType.WOOL, 0, box(0,0,4,16,16,12));
        fragment("web", SoundType.WOOL, 0, box(0,0,5,16,16,11));
        CitadelArchitecture.add("knell_ruin_rafter", SoundType.WOOD, 0, STANDING, null,
                or(box(0,0,4,6,7,12), box(5,4,4,11,12,12), box(10,9,4,16,16,12)), null);
        CitadelArchitecture.add("knell_ruin_spar", SoundType.WOOD, 0, STANDING, null,
                box(0,0,4,16,8,12), null);
    }

    private static void fragment(String id, SoundType sound, int light, VoxelShape outline) {
        CitadelArchitecture.add("knell_ruin_" + id, sound, light, SCATTER, null, outline, null);
    }

    private static void blocks(Block source, int light, String... ids) {
        for (String id : ids) {
            ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("knell_" + id, Block::new,
                    Properties.ofFullCopy(source).lightLevel(state -> light).noLootTable()));
        }
    }

    /** A single inlaid square. Rotation is the same as the standard glazed terracotta facing. */
    private static final class Panel extends GlazedTerracottaBlock {
        private static final IntegerProperty TILE = IntegerProperty.create("tile", 0, 48);

        private Panel(Properties properties) {
            super(properties);
            registerDefaultState(defaultBlockState().setValue(TILE, 24));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            super.createBlockStateDefinition(builder);
            builder.add(TILE);
        }
    }
}
