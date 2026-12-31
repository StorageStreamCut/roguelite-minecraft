package dev.lastcitadel.gameplay;

import com.mojang.blaze3d.platform.Lighting;
import com.mojang.math.Axis;
import java.util.*;
import net.minecraft.client.*;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.model.geom.*;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import static dev.lastcitadel.api.Contract.*;

/** Dev only. Draw actual registered layers with their runtime atlases, independent of server spawn logic. */
@EventBusSubscriber(modid=MOD_ID,value=Dist.CLIENT)
public final class FigureProbe {
    private static int ticks;

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if (!"figures".equals(System.getProperty("lastcitadel.probe"))) return;
        var mc = Minecraft.getInstance();
        if (mc.getOverlay()!=null || mc.screen==null || mc.player!=null) return;
        if (++ticks == 2) {
            mc.options.guiScale().set(2);
            org.lwjgl.glfw.GLFW.glfwSetWindowSize(mc.getWindow().getWindow(),1440,960);
            mc.resizeDisplay();
            mc.setScreen(new Screen(Component.literal("Стража")) {
                final Map<String,ModelPart> models = new LinkedHashMap<>();
                @Override protected void init() {
                    for (var k : Bestiary.Kind.values()) {
                        var key = k.name().toLowerCase(Locale.ROOT);
                        var layer = new ModelLayerLocation(id(key),"main");
                        models.put(key,mc.getEntityModels().bakeLayer(layer));
                        mc.getResourceManager().getResource(id("textures/entity/"+key+".png")).orElseThrow();
                    }
                }
                @Override public void render(GuiGraphics g,int x,int y,float t) {
                    g.fillGradient(0,0,width,height,0xff121225,0xff30263c);
                    g.flush();
                    Lighting.setupForEntityInInventory();
                    int i = 0;
                    for (var entry : models.entrySet()) {
                        int cx = width/10 + i%5 * width/5, cy = 84 + i/5*height/2;
                        var stack = g.pose();
                        stack.pushPose();
                        stack.translate(cx,cy,150);
                        stack.scale(55,55,-55);
                        stack.mulPose(Axis.XP.rotationDegrees(9));
                        stack.mulPose(Axis.YP.rotationDegrees(-24));
                        var texture = id("textures/entity/"+entry.getKey()+".png");
                        entry.getValue().render(stack,g.bufferSource().getBuffer(RenderType.entityCutoutNoCull(texture)),
                                15728880,OverlayTexture.NO_OVERLAY);
                        stack.popPose();
                        g.flush();
                        g.drawCenteredString(font,Bestiary.Kind.values()[i++].title,cx,cy+88,0xecc890);
                    }
                    Lighting.setupFor3DItems();
                }
            });
        }
        if (ticks==35) Screenshot.grab(mc.gameDirectory,"retinue.png",mc.getMainRenderTarget(),
                msg -> System.out.println(msg.getString()));
        if (ticks==45) mc.stop();
    }
}
