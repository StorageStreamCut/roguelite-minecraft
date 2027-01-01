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
    private static int ticks, resizeWait;
    private static KeyMapping cast;
    private static com.mojang.blaze3d.platform.InputConstants.Key previous;
    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if (!"hud".equals(System.getProperty("lastcitadel.probe"))) return;
        var mc = Minecraft.getInstance();
        if (mc.getOverlay()!=null || mc.screen==null || mc.player!=null) return;
        ticks++;
        if (ticks>=200) {
            if (ticks==200 || ticks==215)
                mc.setScreen(new dev.lastcitadel.client.combat.EncounterProbe(ticks==215));
            if (ticks==213 || ticks==228)
                Screenshot.grab(mc.gameDirectory,ticks==213 ? "events.png" : "bestiary.png",mc.getMainRenderTarget(),
                        msg -> System.out.println("LC_GALLERY " + msg.getString()));
            if (ticks==230) mc.setScreen(new dev.lastcitadel.client.combat.SpellProbe());
            if (ticks==242) Screenshot.grab(mc.gameDirectory, "fields.png", mc.getMainRenderTarget(),
                    msg -> System.out.println("LC_FIELDS " + msg.getString()));
            if (ticks==245) mc.setScreen(new dev.lastcitadel.client.combat.AuraProbe());
            if (ticks==257) Screenshot.grab(mc.gameDirectory, "elites.png", mc.getMainRenderTarget(),
                    msg -> System.out.println("LC_ELITES " + msg.getString()));
            if (ticks==260) {
                System.out.println("LC_HUD PASS scales=2,4 party=4");
                mc.stop();
            }
            return;
        }
        int frame = ticks % 100;
        int width = ticks < 100 ? 1280 : 1920;
        if (frame==2) {
            org.lwjgl.glfw.GLFW.glfwSetWindowSize(mc.getWindow().getWindow(),width,width*9/16);
            mc.resizeDisplay();
        }
        // The allowed GUI scale is computed from the current framebuffer, which changes asynchronously.
        int scale = width==1280 ? 2 : 4;
        if (frame==6) {
            if (mc.getWindow().getWidth()!=width || mc.getWindow().getHeight()!=width*9/16) {
                if (++resizeWait>200) throw new IllegalStateException("Frame buffer resize timeout");
                ticks--;
                return;
            }
            resizeWait=0;
            mc.options.guiScale().set(scale);
            mc.resizeDisplay();
        }
        if (frame==10) {
            var window=mc.getWindow();
            if (window.getWidth()!=width || window.getHeight()!=width*9/16 || window.getGuiScale()!=scale)
                throw new IllegalStateException("HUD size "+window.getWidth()+"x"+window.getHeight()+" scale "+window.getGuiScale());
            System.out.printf("LC_HUD size=%dx%d scale=%d%n",window.getWidth(),window.getHeight(),scale);
            if (width==1920) {
                cast=java.util.Arrays.stream(mc.options.keyMappings).filter(k -> k.getName().equals("key.lastcitadel.ram"))
                        .findFirst().orElseThrow();
                previous=cast.getKey();
                cast.setKey(com.mojang.blaze3d.platform.InputConstants.Type.KEYSYM.getOrCreate(org.lwjgl.glfw.GLFW.GLFW_KEY_J));
                KeyMapping.resetMapping();
            }
            var id = mc.getUser().getProfileId();
            var self = new Member(id,"CitadelB",id(width==1280 ? "warrior" : "mage"),true,true,Life.ALIVE,
                    new CombatSnapshot(14,20,id(width==1280 ? "sword_shield" : "frost_staff"),143,0,
                            width==1280 ? List.of(id("hardened"),id("bastion")) :
                                    List.of(id("curse"),id("overload_2"),id("mirror_first"),id("wildfire"),
                                            id("stride"),id("might"),id("vitality"),id("focus"))));
            var allies = List.of(self,
                    new Member(UUID.randomUUID(),"ОченьДлинноеИмяИгрока",id("ranger"),true,true,Life.ALIVE,
                            new CombatSnapshot(9,24,id("short_bow"),0,0,List.of())),
                    new Member(UUID.randomUUID(),"Медуница",id("priest"),true,true,Life.SPECTATING_DEAD,CombatSnapshot.EMPTY_COMBAT),
                    new Member(UUID.randomUUID(),"Арктур",id("warrior"),true,false,Life.ALIVE,CombatSnapshot.EMPTY_COMBAT));
            var party = new PartySnapshot(id,id,KINGDOM,Difficulty.NORMAL,allies,List.of());
            ClientBridge.receive(new View(NONE,1,party,RunSnapshot.LOBBY,Panel.CLASS,Result.OK,"", Hero.CATALOG.stream().map(c -> new Option(c.display().id(),c.display().name(),"",c.display().icon(),0,true,NONE)).toList()));
            // This offline atlas runs before login and deliberately has no ClientNetwork transport.
            mc.setScreen(new ClassScreen(ClientBridge.current().orElseThrow()));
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
                boolean expanded=width==1920;
                mc.setScreen(new Screen(Component.literal("HUD")) {
                    public void render(GuiGraphics g,int x,int y,float partial) {
                        g.fill(0,0,width,height,0xff292038);
                        CombatHud.paint(g,view,view.party().players().getFirst(),expanded);
                    }
                });
            }
        }
        if (frame==71 && cast!=null) {
            cast.setKey(previous);
            KeyMapping.resetMapping();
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
        if (ticks==191) mc.setScreen(new dev.lastcitadel.client.combat.SceneryProbe());
        if (ticks==199) Screenshot.grab(mc.gameDirectory,"scenery.png",mc.getMainRenderTarget(),
                msg -> System.out.println("LC_SCENERY " + msg.getString()));
    }
}
