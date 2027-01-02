package dev.lastcitadel.client.combat.tavern;

import com.mojang.blaze3d.platform.InputConstants;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.tavern.DialogueBook;
import dev.lastcitadel.gameplay.tavern.Patron;
import dev.lastcitadel.gameplay.tavern.Role;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.world.phys.EntityHitResult;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.InputEvent;
import static dev.lastcitadel.api.Contract.*;

/** One local hint for the actual vanilla pick. Nothing remains in the world when the eye moves. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class PatronFocus {
    private static boolean held;
    private PatronFocus() {}

    public static void draw(Minecraft mc, GuiGraphics g) {
        if (mc.player == null || mc.getCameraEntity() != mc.player || mc.getOverlay() != null
                || !(mc.hitResult instanceof EntityHitResult hit) || !(hit.getEntity() instanceof Patron p)
                || !p.availableTo(mc.player) || !mc.player.getEyePosition().closerThan(hit.getLocation(), 3)) return;
        var view = ClientBridge.current().orElse(null);
        if (view == null || !view.run().phase().lobby() || !NONE.equals(view.run().runId())
                || NONE.equals(view.party().partyId())) return;
        var use = mc.options.keyUse;
        if (use.isUnbound()) return;
        String key = use.getKey().equals(InputConstants.Type.MOUSE.getOrCreate(1))
                ? "ПКМ" : use.getTranslatedKeyMessage().getString();
        String name = DialogueBook.name(p.role());
        int cx = g.guiWidth() / 2, y = g.guiHeight() / 2 + 19;
        int left = cx - (mc.font.width(name) + 10 + mc.font.width(key)) / 2;
        boolean framed = p.role() != Role.HOLT;
        if (framed) g.fill(left - 5, y - 3, 2 * cx - left + 5, y + 11, 0xb51b130e);
        g.drawString(mc.font, name, left, y, 0xfff9ecd4, framed);
        int x = left + mc.font.width(name);
        g.fill(x + 4, y + 3, x + 6, y + 5, 0xffc88246);
        g.drawString(mc.font, key, x + 10, y, 0xffffc37a, framed);
    }

    @SubscribeEvent public static void release(ClientTickEvent.Pre event) {
        if (!Minecraft.getInstance().options.keyUse.isDown()) held = false;
    }

    @SubscribeEvent public static void use(InputEvent.InteractionKeyMappingTriggered event) {
        var mc = Minecraft.getInstance();
        if (!event.isUseItem() || !(mc.hitResult instanceof EntityHitResult hit)
                || !(hit.getEntity() instanceof Patron)) return;
        if (held) {
            event.setSwingHand(false);
            event.setCanceled(true);
        }
        held = mc.options.keyUse.isDown();
    }
}
