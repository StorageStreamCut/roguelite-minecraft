package dev.lastcitadel.core.mixin;

import com.llamalad7.mixinextras.injector.v2.WrapWithCondition;
import dev.lastcitadel.core.profile.CitadelFood;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodData;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

@Mixin(Player.class)
abstract class PlayerFoodMixin implements CitadelFood.Access {
    @Shadow protected FoodData foodData;

    @Override public void lastcitadel$setFoodData(FoodData food) {
        foodData = food;
    }

    // Peaceful also heals in Player.aiStep, independently of FoodData.tick.
    // Only guard that call. Rest, skills, events and other explicit heals still work.
    @WrapWithCondition(method = "aiStep", at = @At(value = "INVOKE",
            target = "Lnet/minecraft/world/entity/player/Player;heal(F)V"))
    private boolean lastcitadel$allowPeacefulHeal(Player player, float amount) {
        return !(foodData instanceof CitadelFood);
    }
}
