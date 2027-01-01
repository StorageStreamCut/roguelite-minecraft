package dev.lastcitadel.gameplay;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.GlazedTerracottaBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import static dev.lastcitadel.api.Contract.MOD_ID;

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
        BLOCKS.register(bus);
        ITEMS.register(bus);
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
