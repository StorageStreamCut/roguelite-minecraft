package dev.lastcitadel.gameplay;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.GlazedTerracottaBlock;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import static dev.lastcitadel.api.Contract.MOD_ID;

/** Static blocks in the authored harbour district. No level construction or station logic. */
final class Tidewatch {
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MOD_ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD_ID);

    private Tidewatch() {}

    static void register(IEventBus bus) {
        finishes();
        for (String id : new String[]{"road", "salt", "walk", "guilloche", "seam", "arc"}) {
            cube(id, Properties.ofFullCopy(Blocks.STONE_BRICKS));
        }
        cube("lamp", Properties.ofFullCopy(Blocks.SEA_LANTERN).lightLevel(state -> 14));
        for (int i = 0; i < 6; i++) {
            cube("cloth_" + i, Properties.ofFullCopy(Blocks.BLUE_WOOL));
        }
        for (String id : new String[]{"eclipse", "kingdom"}) {
            ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("tide_" + id, Medallion::new,
                    Properties.ofFullCopy(Blocks.SEA_LANTERN).lightLevel(state -> 12).noLootTable()));
        }
        for (int i = 1; i <= 31; i++) {
            ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("tide_dial_" + i, GlazedTerracottaBlock::new,
                    Properties.ofFullCopy(Blocks.STONE).sound(SoundType.COPPER).noLootTable()));
        }
        // Flush inlays. Rotation follows the paving, including when a structure is turned.
        for (String id : new String[]{"bearing", "trail"}) {
            ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("tide_" + id, GlazedTerracottaBlock::new,
                    Properties.ofFullCopy(Blocks.STONE).sound(SoundType.COPPER)
                            .lightLevel(state -> 10).noLootTable()));
        }
        BLOCKS.register(bus);
        ITEMS.register(bus);
    }

    // Independent materials: a change to the island never retints an inn, prop or vanilla block.
    private static void finishes() {
        for (String id : new String[]{"ash", "line", "dentil", "wind", "moon_joint", "moon_rib",
                "moon_seal", "iris_leaf", "iris_stone", "iris_cut", "loom_tile"}) {
            cube(id, Properties.ofFullCopy(Blocks.STONE_BRICKS));
        }
        for (String id : new String[]{"steel_tile", "steel_band", "steel_crest", "steel_sill"}) {
            cube(id, Properties.ofFullCopy(Blocks.IRON_BLOCK));
        }
        for (String id : new String[]{"iron_oak", "oak_panel", "drawers", "sea_board", "sea_rope"}) {
            cube(id, Properties.ofFullCopy(Blocks.SPRUCE_PLANKS));
        }
        for (String id : new String[]{"moon_velvet", "moon_hem", "garnet", "garnet_hem", "sea_canvas"}) {
            cube(id, Properties.ofFullCopy(Blocks.WHITE_WOOL));
        }
        glass(7, "steel_smoke", "moon_blue", "iris_violet");
        glass(11, "steel_pane", "moon_pane", "iris_pane", "loom_rose", "loom_bay", "loom_plum", "sea_pane");
        glass(14, "square_light", "moon_light", "iris_light", "steel_light", "loom_light");
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("tide_sea_lantern", LanternBlock::new,
                Properties.ofFullCopy(Blocks.LANTERN).noLootTable()));
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("tide_chart", Chart::new,
                Properties.ofFullCopy(Blocks.STONE).noLootTable()));
    }

    private static void glass(int light, String... ids) {
        for (String id : ids) {
            cube(id, Properties.ofFullCopy(Blocks.SEA_LANTERN).lightLevel(state -> light));
        }
    }

    private static void cube(String name, Properties settings) {
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("tide_" + name, Block::new, settings.noLootTable()));
    }

    /** A quarter of the Archive floor, rotated around its centre stone. */
    private static final class Chart extends GlazedTerracottaBlock {
        private static final IntegerProperty PIECE = IntegerProperty.create("piece", 0, 30);

        private Chart(Properties properties) {
            super(properties);
            registerDefaultState(defaultBlockState().setValue(PIECE, 30));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> builder) {
            super.createBlockStateDefinition(builder);
            builder.add(PIECE);
        }
    }

    /** One square of a seven-by-seven panel, editable with the debug stick. */
    private static final class Medallion extends GlazedTerracottaBlock {
        private static final IntegerProperty TILE = IntegerProperty.create("tile", 0, 48);

        private Medallion(Properties properties) {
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
