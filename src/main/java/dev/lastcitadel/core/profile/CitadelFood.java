package dev.lastcitadel.core.profile;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.food.FoodData;
import net.minecraft.world.food.FoodProperties;

/** Installed on one server player for the lifetime of their return ticket. */
public final class CitadelFood extends FoodData {
    public interface Access {
        void lastcitadel$setFoodData(FoodData food);
    }

    private final FoodData original;

    private CitadelFood(FoodData original) {
        this.original = original;
        // Vanilla sends food level 20 to the sprint check. There is no usable food reserve.
        super.setSaturation(0);
    }

    static void suspend(ServerPlayer player) {
        if (!(player.getFoodData() instanceof CitadelFood))
            ((Access) player).lastcitadel$setFoodData(new CitadelFood(player.getFoodData()));
    }

    static void restore(ServerPlayer player, CompoundTag saved) {
        // Preserve the original instance when possible. After a reload only the ticket survives.
        if (player.getFoodData() instanceof CitadelFood food)
            ((Access) player).lastcitadel$setFoodData(food.original);
        player.getFoodData().readAdditionalSaveData(saved);
    }

    // Neither vanilla's two healing paths in FoodData.tick nor starvation may advance.
    @Override public void tick(Player player) {}
    @Override public void addExhaustion(float amount) {}
    @Override public void eat(int nutrition, float saturationModifier) {}
    @Override public void eat(FoodProperties food) {}
    @Override public void setFoodLevel(int level) {}
    @Override public void setSaturation(float saturation) {}
    @Override public void setExhaustion(float exhaustion) {}
    @Override public void readAdditionalSaveData(CompoundTag tag) {}
}
