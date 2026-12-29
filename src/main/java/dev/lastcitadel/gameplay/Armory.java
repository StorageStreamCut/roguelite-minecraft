package dev.lastcitadel.gameplay;

import net.minecraft.world.item.*;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import static dev.lastcitadel.api.Contract.MOD_ID;

final class Armory {
    private static Item.Properties weapon() {
        return new Item.Properties().component(net.minecraft.core.component.DataComponents.UNBREAKABLE,
                new net.minecraft.world.item.component.Unbreakable(false));
    }

    static boolean owned(ItemStack stack) {
        return !stack.isEmpty() && ITEMS.getEntries().stream().anyMatch(i -> stack.is(i.get()));
    }

    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD_ID);
    static final DeferredItem<SwordItem> SWORD = ITEMS.register("sword_shield",
            () -> new SwordItem(Tiers.IRON, weapon()
                    .attributes(SwordItem.createAttributes(Tiers.IRON, 3, -2.4f))));
    static final DeferredItem<AxeItem> AXE = ITEMS.register("battle_axe",
            () -> new AxeItem(Tiers.IRON, weapon()
                    .attributes(AxeItem.createAttributes(Tiers.IRON, 7, -3.1f))));
    static final DeferredItem<ShieldItem> SHIELD = ITEMS.register("citadel_shield",
            () -> new ShieldItem(weapon().durability(480)));
}
