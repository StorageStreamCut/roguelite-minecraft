package dev.lastcitadel.gameplay;

import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.*;
import net.minecraft.world.level.Level;

/** Holding use is vanilla input. The logical server handles the use lifecycle and all hits. */
public final class VolleyItem extends Item {
    final String key;
    final UseAnim pose;

    VolleyItem(String key, UseAnim pose) {
        super(new Properties().stacksTo(1));
        this.key = key;
        this.pose = pose;
    }

    public int shotInterval() { return Balance.SHOTS.get(key).interval(); }

    @Override public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        var stack = player.getItemInHand(hand);
        if (hand != InteractionHand.MAIN_HAND) return InteractionResultHolder.fail(stack);
        player.startUsingItem(hand);
        return InteractionResultHolder.consume(stack);
    }

    @Override public int getUseDuration(ItemStack stack, LivingEntity user) { return 72000; }
    @Override public UseAnim getUseAnimation(ItemStack stack) { return pose; }
}
