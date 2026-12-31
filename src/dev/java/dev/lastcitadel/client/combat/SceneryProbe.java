package dev.lastcitadel.client.combat;

import com.mojang.blaze3d.platform.Lighting;
import com.mojang.math.Axis;
import dev.lastcitadel.gameplay.Landmark;
import dev.lastcitadel.gameplay.Threat;
import java.util.*;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.api.Contract.*;

/** Dev gallery of the real exported models and ground drawing routines, with no server or arena. */
public final class SceneryProbe extends Screen {
    private final Map<String, ModelPart> models = new LinkedHashMap<>();
    private static final String[] NAMES={"Бронза","Серебро","Золото","Алтарь","Обелиск","Разлом","Портал"};

    public SceneryProbe() {
        super(Component.literal("Проклятое королевство"));
        for (var form : Landmark.Form.values()) models.put(form.model(),RetinueRenderer.mesh(form.model()).bakeRoot());
        models.put("waygate",RetinueRenderer.mesh("waygate").bakeRoot());
    }

    @Override public void render(GuiGraphics g,int mx,int my,float delta) {
        g.fillGradient(0,0,width,height,0xff121324,0xff30263c);
        g.drawCenteredString(font,title,width/2,11,0xffffd795);
        g.flush();
        Lighting.setupForEntityInInventory();
        int i=0;
        var stack=g.pose();
        for (var entry : models.entrySet()) {
            int x = (2*i+1)*width/14;
            var model=entry.getValue();
            if (i<6) LandmarkRenderer.pose(model,Landmark.Form.values()[i],i==3 ? 80 : i==2 ? 1 : 0,15);
            stack.pushPose();
            stack.translate(x,99,150);
            stack.scale(36,36,-36);
            stack.mulPose(Axis.XP.rotationDegrees(13));
            stack.mulPose(Axis.YP.rotationDegrees(-24));
            stack.translate(0,-1.5,0);
            var type=RenderType.entityCutoutNoCull(id("textures/entity/"+entry.getKey()+".png"));
            model.render(stack,g.bufferSource().getBuffer(type),15728880,OverlayTexture.NO_OVERLAY);
            stack.popPose();
            g.flush();
            g.drawCenteredString(font,NAMES[i++],x,115,0xfff6d595);
        }
        Lighting.setupFor3DItems();
        g.fill(17,136,width-17,137,0xff7c5e65);
        var areas=List.of(
                new Threat(Threat.Shape.SWEEP,List.of(Vec3.ZERO,new Vec3(0,0,1)),3.6,.2,0,20),
                new Threat(Threat.Shape.CHARGE,List.of(new Vec3(-3,0,-1.5),new Vec3(3,0,1.5)),1.28,0,0,28),
                new Threat(Threat.Shape.CIRCLES,List.of(Vec3.ZERO),2.9,0,0,30));
        for (i=0;i<areas.size();i++) {
            int x=(2*i+1)*width/6;
            stack.pushPose();
            stack.translate(x,i==0?167:190,110);
            stack.scale(14,14,-14);
            stack.mulPose(Axis.XP.rotationDegrees(-52));
            ThreatRenderer.draw(g.bufferSource().getBuffer(RenderType.debugQuads()),stack.last().pose(),
                    Vec3.ZERO,areas.get(i),.65f);
            stack.popPose();
            g.flush();
            g.drawCenteredString(font,List.of("Клинок короля","Рывок рыцаря","Проклятие").get(i),x,234,0xfff6d595);
        }
    }
}
