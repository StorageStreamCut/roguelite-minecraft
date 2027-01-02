package dev.lastcitadel.core;

import dev.lastcitadel.gameplay.PracticeRange.Kit;
import net.minecraft.network.protocol.game.ClientboundSetCarriedItemPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** A single connection's loan. The ordinary-world PlayerReturn ticket is never used as scratch space. */
final class PracticeInventory {
    private final ServerPlayer player;
    private final ServerGamePacketListenerImpl connection;
    private final Inventory saved;
    private final Kit kit;

    PracticeInventory(ServerPlayer player, Kit kit) {
        this.player = player;
        this.connection = player.connection;
        this.kit = kit;
        var inventory = player.getInventory();
        saved = new Inventory(player);
        for (int i = 0; i < inventory.getContainerSize(); i++) saved.setItem(i, inventory.getItem(i).copy());
        saved.selected = inventory.selected;
    }

    private static ItemStack stack(Item item) { return item == null ? ItemStack.EMPTY : new ItemStack(item); }

    void issue() {
        player.stopUsingItem();
        ((PracticeLock) connection).lastcitadel$practiceSlots(kit.secondary() == null ? 1 : 2);
        var inventory = player.getInventory();
        inventory.clearContent();
        inventory.setItem(0, stack(kit.primary()));
        inventory.setItem(1, stack(kit.secondary()));
        inventory.setItem(Inventory.SLOT_OFFHAND, stack(kit.offhand()));
        inventory.selected = 0;
        sync();
    }

    private boolean slot(int index) { return index == 0 || index == 1 && kit.secondary() != null; }

    boolean select(int index) {
        if (!slot(index)) return false;
        player.stopUsingItem();
        player.getInventory().selected = index;
        sync();
        return true;
    }

    boolean intact() {
        var inventory = player.getInventory();
        if (connection != player.connection || !slot(inventory.selected)) return false;
        for (int i = 0; i < inventory.getContainerSize(); i++) {
            var expected = switch (i) {
                case 0 -> kit.primary();
                case 1 -> kit.secondary();
                case Inventory.SLOT_OFFHAND -> kit.offhand();
                default -> null;
            };
            var actual = inventory.getItem(i);
            if (expected == null ? !actual.isEmpty() : !actual.is(expected) || actual.getCount() != 1
                    || !actual.getComponentsPatch().isEmpty()) return false;
        }
        return true;
    }

    void restore() {
        ((PracticeLock) connection).lastcitadel$practiceSlots(0);
        player.stopUsingItem();
        player.inventoryMenu.setCarried(ItemStack.EMPTY);
        player.inventoryMenu.clearCraftingContent();
        player.getInventory().replaceWith(saved);
        sync();
    }

    private void sync() {
        player.getInventory().setChanged();
        if (connection != player.connection || !connection.isAcceptingMessages()) return;
        connection.send(new ClientboundSetCarriedItemPacket(player.getInventory().selected));
        player.inventoryMenu.sendAllDataToRemote();
        if (player.containerMenu != player.inventoryMenu) player.containerMenu.sendAllDataToRemote();
    }
}
