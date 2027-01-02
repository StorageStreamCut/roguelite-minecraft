package dev.lastcitadel.core.mixin;

import dev.lastcitadel.core.PracticeLock;
import net.minecraft.network.protocol.game.ClientboundSetCarriedItemPacket;
import net.minecraft.network.protocol.game.ServerboundPlayerActionPacket;
import net.minecraft.network.protocol.game.ServerboundSetCarriedItemPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Cancellation must precede vanilla's click and recipe mutations, including multiple packets in one tick. */
@Mixin(ServerGamePacketListenerImpl.class)
abstract class PracticeLockMixin implements PracticeLock {
    @Shadow public ServerPlayer player;
    @Unique private int lastcitadel$slots;

    @Override public void lastcitadel$practiceSlots(int count) {
        lastcitadel$slots = count;
    }

    // The network-thread invocation must still go through vanilla's ensureRunningOnSameThread.
    @Inject(method = {"handleContainerClick", "handlePlaceRecipe", "handlePickItem"}, at = @At("HEAD"), cancellable = true)
    private void lastcitadel$blockTransfer(CallbackInfo ci) {
        if (player.server.isSameThread() && lastcitadel$slots != 0) {
            ci.cancel();
            player.containerMenu.sendAllDataToRemote();
            player.connection.send(new ClientboundSetCarriedItemPacket(player.getInventory().selected));
        }
    }

    @Inject(method = "handlePlayerAction", at = @At("HEAD"), cancellable = true)
    private void lastcitadel$keepHands(ServerboundPlayerActionPacket packet, CallbackInfo ci) {
        switch (packet.getAction()) {
            case DROP_ITEM, DROP_ALL_ITEMS, SWAP_ITEM_WITH_OFFHAND -> lastcitadel$blockTransfer(ci);
            default -> { }
        }
    }

    @Inject(method = "handleSetCarriedItem", at = @At("HEAD"), cancellable = true)
    private void lastcitadel$checkSlot(ServerboundSetCarriedItemPacket packet, CallbackInfo ci) {
        if (player.server.isSameThread() && lastcitadel$slots != 0
                && (packet.getSlot() < 0 || packet.getSlot() >= lastcitadel$slots)) {
            ci.cancel();
            player.connection.send(new ClientboundSetCarriedItemPacket(player.getInventory().selected));
        }
    }
}
