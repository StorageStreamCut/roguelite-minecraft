package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.client.combat.CombatHud;
import dev.lastcitadel.client.classselect.ClassScreen;
import java.util.List;
import java.util.UUID;
import net.minecraft.client.*;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import static dev.lastcitadel.api.Contract.*;

@EventBusSubscriber(modid=MOD_ID,value=Dist.CLIENT)
public final class HudProbe {
    private static int ticks;
    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if (!"hud".equals(System.getProperty("lastcitadel.probe"))) return;
        var mc = Minecraft.getInstance();
        if (mc.getOverlay()!=null || mc.screen==null || mc.player!=null) return;
        ticks++;
        int frame = ticks % 100;
        int width = ticks < 100 ? 1280 : 1920;
        if (frame==2) {
            mc.options.guiScale().set(width==1280 ? 2 : 4);
            org.lwjgl.glfw.GLFW.glfwSetWindowSize(mc.getWindow().getWindow(),width,width*9/16);
            mc.resizeDisplay();
        }
        if (frame==10) {
            var id = UUID.randomUUID();
            var self = new Member(id,"CitadelB",id("warrior"),true,true,Life.ALIVE,
                    new CombatSnapshot(14,20,id("sword_shield"),143,0,List.of(id("hardened"))));
            var party = new PartySnapshot(id,id,KINGDOM,Difficulty.NORMAL,List.of(self),List.of());
            ClientBridge.receive(new View(NONE,1,party,RunSnapshot.LOBBY,Panel.CLASS,Result.OK,"", Hero.CATALOG.stream().map(c -> new Option(c.display().id(),c.display().name(),"",c.display().icon(),0,true,NONE)).toList()));
            if (!(mc.screen instanceof ClassScreen)) throw new IllegalStateException("Class screen missing");
            return;
        }
        if (frame==40 || frame==70) {
            Screenshot.grab(mc.gameDirectory,width+(frame==40 ? "-class.png":"-hud.png"),mc.getMainRenderTarget(),
                    msg -> System.out.println(msg.getString()));
            if (frame==40) {
                var v=ClientBridge.current().orElseThrow();
                var run=new RunSnapshot(v.party().partyId(),Phase.ACTIVE_NODE,0,3,1,24,
                        new ObjectiveSnapshot(id("king"),"Проклятый король",0,0,0,.53f,2),List.of());
                var view=new View(NONE,2,v.party(),run,Panel.NONE,Result.OK,"",List.of());
                mc.setScreen(new Screen(Component.literal("HUD")) {
                    public void render(GuiGraphics g,int x,int y,float partial) {
                        g.fill(0,0,width,height,0xff292038);
                        CombatHud.paint(g,view,view.party().players().getFirst());
                    }
                });
            }
        }
        if (frame == 72) {
            mc.setScreen(new Screen(Component.literal("Оружейная")) {
                public void render(GuiGraphics g, int x, int y, float partial) {
                    g.fill(0,0,width,height,0xff121122);
                    int n = 0;
                    for (var entry : Armory.ITEMS.getEntries()) {
                        var stack = entry.get().getDefaultInstance();
                        var model = mc.getItemRenderer().getModel(stack, null, null, 0);
                        if (model == mc.getModelManager().getMissingModel())
                            throw new IllegalStateException("Missing item model: " + entry.getId());
                        int dx = width/2 - 200 + (n%6)*72, dy = height/2 - 96 + (n/6)*68;
                        g.pose().pushPose();
                        g.pose().translate(dx,dy,0);
                        g.pose().scale(3,3,1);
                        g.renderItem(stack,0,0);
                        g.pose().popPose();
                        n++;
                    }
                }
            });
        }
        if (frame == 90) {
            Screenshot.grab(mc.gameDirectory, width+"-armory.png", mc.getMainRenderTarget(),
                    msg -> System.out.println("Rendered " + Armory.ITEMS.getEntries().size() + " items: " + msg.getString()));
        }
        if (ticks==195) mc.stop();
    }
}
