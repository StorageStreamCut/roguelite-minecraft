package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.toasts.SystemToast;
import net.minecraft.client.gui.components.toasts.Toast;
import net.minecraft.client.gui.components.toasts.TutorialToast;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.Level;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.ToastAddEvent;
import net.neoforged.neoforge.common.NeoForge;
import static dev.lastcitadel.api.Contract.*;

/** Dev only. Dispatch test events without queuing a notification on the user's screen. */
@EventBusSubscriber(modid=MOD_ID,value=Dist.CLIENT)
public final class HudBoundaryProbe {
    private static boolean home, arena, combat, returned;

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        var mc = Minecraft.getInstance();
        if (!System.getProperty("lastcitadel.probe","").startsWith("crown") || mc.level==null
                || mc.getCurrentServer()==null || !"127.0.0.1:25641".equals(mc.getCurrentServer().ip)) return;
        var view = ClientBridge.current().orElse(null);
        if (view==null) return;
        if (mc.level.dimension()==Level.OVERWORLD && NONE.equals(view.party().partyId())) {
            if (!home) {
                check("home",false);
                home=true;
            } else if (arena && combat && !returned) {
                check("return",false);
                returned=true;
                LastCitadel.LOG.info("LC_HUD_BOUNDARY PASS home lobby combat return");
            }
        } else if (id("arena").equals(mc.level.dimension().location()) && !NONE.equals(view.party().partyId())) {
            if (!arena && view.run().phase().lobby()) {
                check("lobby",true);
                arena=true;
            }
            if (!combat && view.run().phase()==Phase.ACTIVE_NODE) {
                check("combat",true);
                if (mc.getToasts().getToast(TutorialToast.class,Toast.NO_TOKEN)!=null)
                    throw new IllegalStateException("Tutorial prompt over combat");
                combat=true;
            }
        }
    }

    private static void check(String step, boolean blocked) {
        var title = Component.literal("HUD test");
        var tutorial = new TutorialToast(TutorialToast.Icons.MOUSE,title,null,true);
        var system = new SystemToast(new SystemToast.SystemToastId(),title,null);
        if (NeoForge.EVENT_BUS.post(new ToastAddEvent(tutorial)).isCanceled()!=blocked
                || NeoForge.EVENT_BUS.post(new ToastAddEvent(system)).isCanceled())
            throw new IllegalStateException("Unexpected toast filter in " + step);
        LastCitadel.LOG.info("LC_HUD_BOUNDARY {} tutorialBlocked={} systemAllowed=true",step,blocked);
    }
}
