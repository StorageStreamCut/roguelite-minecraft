package dev.lastcitadel.client.combat;

import dev.lastcitadel.gameplay.VolleyItem;
import java.util.List;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.ShieldItem;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.fml.event.lifecycle.FMLClientSetupEvent;
import static dev.lastcitadel.api.Contract.*;

/** Cosmetic only. The first shot is immediate, so the first pose is the release. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class WeaponPoses {
    private WeaponPoses() {}

    @SubscribeEvent public static void setup(FMLClientSetupEvent event) {
        event.enqueueWork(() -> {
            if (BuiltInRegistries.ITEM.get(id("citadel_shield")) instanceof ShieldItem shield) {
                ItemProperties.register(shield, id("guard"), (stack, level, user, seed) ->
                        user != null && user.getUseItem() == stack && user.isBlocking() ? 1f : 0f);
            }
            for (String name : List.of("short_bow", "swift_bow", "last_order", "arbalest")) {
                if (!(BuiltInRegistries.ITEM.get(id(name)) instanceof VolleyItem weapon)) continue;
                boolean single = name.equals("arbalest");
                int interval = weapon.shotInterval();
                ItemProperties.register(weapon, id("draw"), (stack, level, user, seed) -> {
                    if (user == null || !user.isUsingItem() || user.getUseItem() != stack) return 0f;
                    int elapsed = user.getTicksUsingItem();
                    if (single && elapsed >= interval) return 0f;
                    int phase = Math.floorMod(elapsed, interval);
                    if (phase < Math.max(1, interval / 5)) return .25f;
                    return phase * 3 < interval * 2 ? .5f : 1f;
                });
            }
        });
    }
}
