package dev.lastcitadel.gameplay;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.GlazedTerracottaBlock;
import net.minecraft.world.level.block.IronBarsBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.material.MapColor;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.registries.DeferredRegister;

import static dev.lastcitadel.api.Contract.MOD_ID;

/** Building materials for the Copper Star. Each is local to the inn, with no vanilla overrides. */
final class InnMaterials {
    private static final DeferredRegister.Blocks BLOCKS = DeferredRegister.createBlocks(MOD_ID);
    private static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD_ID);

    private InnMaterials() {}

    static void register(IEventBus bus) {
        masonry("ashlar", MapColor.STONE);
        masonry("slate", MapColor.COLOR_BLUE);
        masonry("patina", MapColor.COLOR_CYAN);
        cube("flagstone", stone(MapColor.COLOR_LIGHT_GRAY));
        cube("tidemark", stone(MapColor.COLOR_CYAN));
        cube("clinker", stone(MapColor.TERRACOTTA_RED));
        cube("limewash", stone(MapColor.SAND));
        cube("brace", wood());
        cube("wainscot", wood());
        cube("boards", wood());
        cube("strap", wood());
        cube("carving", wood());
        cube("cask", wood());
        cube("cupboard", wood());
        cube("lens", stone(MapColor.COLOR_ORANGE).sound(SoundType.GLASS).lightLevel(state -> 11));
        cube("leaded", stone(MapColor.COLOR_BLUE).sound(SoundType.GLASS).lightLevel(state -> 7));
        cube("kiln", stone(MapColor.COLOR_CYAN).sound(SoundType.DECORATED_POT));
        cube("vine", wood());
        cube("embers", stone(MapColor.COLOR_ORANGE).sound(SoundType.COPPER).lightLevel(state -> 13));
        leaves("russet", MapColor.TERRACOTTA_ORANGE);
        leaves("honey", MapColor.COLOR_YELLOW);
        cube("star", stone(MapColor.GOLD).sound(SoundType.COPPER));
        cube("hearthrug", Properties.of().mapColor(MapColor.COLOR_RED).sound(SoundType.WOOL).strength(1F));
        cube("selvedge", Properties.of().mapColor(MapColor.COLOR_RED).sound(SoundType.WOOL).strength(1F));
        // Full blocks with rotatable upper faces keep the weave flush with the surrounding boards.
        for (char part = 'a'; part <= 'g'; part++) {
            ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("inn_compass_" + part,
                    GlazedTerracottaBlock::new, Properties.ofFullCopy(Blocks.RED_WOOL).noLootTable()));
        }
        for (int tile = 1; tile <= 10; tile++) {
            cube("homeward_" + tile, stone(MapColor.COLOR_BLUE).sound(SoundType.DECORATED_POT));
        }
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("inn_fret", IronBarsBlock::new,
                Properties.ofFullCopy(Blocks.IRON_BARS).sound(SoundType.COPPER).noLootTable()));
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("inn_beam", RotatedPillarBlock::new, wood().noLootTable()));
        BLOCKS.register(bus);
        ITEMS.register(bus);
    }

    private static Properties wood() {
        return Properties.of().mapColor(MapColor.COLOR_BROWN).sound(SoundType.WOOD).strength(2F);
    }

    private static Properties stone(MapColor color) {
        return Properties.of().mapColor(color).sound(SoundType.STONE).strength(2F, 6F);
    }

    private static void cube(String name, Properties settings) {
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("inn_" + name, Block::new, settings.noLootTable()));
    }

    private static void leaves(String name, MapColor color) {
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock("inn_" + name, LeavesBlock::new,
                Properties.ofFullCopy(Blocks.AZALEA_LEAVES).mapColor(color).noLootTable()));
    }

    private static void masonry(String name, MapColor color) {
        String id = "inn_" + name;
        var block = BLOCKS.registerBlock(id, Block::new, stone(color).noLootTable());
        ITEMS.registerSimpleBlockItem(block);
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock(id + "_slab", SlabBlock::new, stone(color).noLootTable()));
        ITEMS.registerSimpleBlockItem(BLOCKS.registerBlock(id + "_stairs",
                p -> new StairBlock(block.get().defaultBlockState(), p), stone(color).noLootTable()));
    }
}
