package dev.lastcitadel.gameplay;

import net.minecraft.network.protocol.game.ClientboundSetCarriedItemPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** Owned slots only. These weapons have no rolled components or durability. */
record Loadout(Item primary, Item secondary, Item shield, int selected) {
    Loadout {
        if (primary == null || selected < 0 || selected > 1 || selected == 1 && secondary == null)
            throw new IllegalArgumentException("Invalid combat loadout");
    }

    Item weapon() { return selected == 0 ? primary : secondary; }

    Loadout select(int slot) {
        return new Loadout(primary, secondary, shield, slot);
    }

    private boolean matches(ItemStack stack, Item item) {
        return item == null ? stack.isEmpty() : stack.is(item) && stack.getCount() == 1;
    }

    boolean intact(ServerPlayer actor) {
        var inv = actor.getInventory();
        return matches(inv.getItem(0), primary) && matches(inv.getItem(1), secondary)
                && matches(actor.getOffhandItem(), shield);
    }

    boolean restore(ServerPlayer actor) {
        var inv = actor.getInventory();
        // Reject unrelated items and moved copies before writing any slot.
        if (!inv.getItem(0).isEmpty() && !matches(inv.getItem(0), primary)
                || !inv.getItem(1).isEmpty() && !matches(inv.getItem(1), secondary)
                || !actor.getOffhandItem().isEmpty() && !matches(actor.getOffhandItem(), shield)) return false;
        for (int i = 2; i < inv.getContainerSize() - 1; i++)
            if (Armory.owned(inv.getItem(i))) return false;
        if (Armory.owned(actor.containerMenu.getCarried())) return false;
        if (inv.getItem(0).isEmpty()) inv.setItem(0, new ItemStack(primary));
        if (secondary != null && inv.getItem(1).isEmpty()) inv.setItem(1, new ItemStack(secondary));
        if (shield != null && actor.getOffhandItem().isEmpty())
            actor.setItemInHand(InteractionHand.OFF_HAND, new ItemStack(shield));
        sync(actor);
        return true;
    }

    void sync(ServerPlayer actor) {
        actor.stopUsingItem();
        actor.getInventory().selected = selected;
        actor.connection.send(new ClientboundSetCarriedItemPacket(selected));
        actor.inventoryMenu.broadcastChanges();
    }
}
