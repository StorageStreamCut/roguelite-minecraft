package dev.lastcitadel.client.classselect;

import com.mojang.math.Axis;
import dev.lastcitadel.client.CitadelUi;
import dev.lastcitadel.gameplay.Hero;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import static dev.lastcitadel.api.Contract.id;

/** Read-only views of the registered items. The current resource pack supplies the baked models. */
public final class WeaponPreview {
    private WeaponPreview() {}

    public static void kit(CitadelUi ui, Hero hero, int x, int y, int size) {
        kit(ui, hero, x, y, size, 0);
    }

    public static void kit(CitadelUi ui, Hero hero, int x, int y, int size, float angle) {
        switch (hero) {
            case WARRIOR -> equipment(ui, id("sword_shield"), x, y, size, angle);
            case RANGER -> pair(ui, id("short_bow"), id("dagger"), x, y, size, angle);
            case MAGE -> equipment(ui, id("staff"), x, y, size, angle);
            case PRIEST -> equipment(ui, id("wand"), x, y, size, angle);
        }
    }

    public static void equipment(CitadelUi ui, ResourceLocation item, int x, int y, int size, float angle) {
        if (item.equals(id("sword_shield"))) pair(ui, item, id("citadel_shield"), x, y, size, angle);
        else model(ui, item, x, y, size, angle - 26);
    }

    private static void pair(CitadelUi ui, ResourceLocation first, ResourceLocation second,
                             int x, int y, int size, float angle) {
        model(ui, first, x - size / 3, y, size, angle - 26);
        model(ui, second, x + size / 3, y + size / 8, size * 3 / 4, angle + 27);
    }

    private static void model(CitadelUi ui, ResourceLocation item, int x, int y, int size, float yaw) {
        var stack = new ItemStack(BuiltInRegistries.ITEM.get(item));
        if (stack.isEmpty()) return;
        var mc = Minecraft.getInstance();
        var pose = ui.g.pose();
        pose.pushPose();
        try {
            pose.translate(x, y, 150);
            pose.scale(size, -size, size);
            pose.mulPose(Axis.YP.rotationDegrees(yaw));
            pose.mulPose(Axis.XP.rotationDegrees(12));
            mc.getItemRenderer().renderStatic(stack, ItemDisplayContext.GUI, LightTexture.FULL_BRIGHT,
                    OverlayTexture.NO_OVERLAY, pose, ui.g.bufferSource(), mc.level, 0);
            ui.g.flush();
        } finally {
            pose.popPose();
        }
    }
}
