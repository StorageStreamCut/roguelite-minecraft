package dev.lastcitadel.client.combat;

import com.mojang.blaze3d.platform.Lighting;
import com.mojang.math.Axis;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import static dev.lastcitadel.api.Contract.id;

/** Asset review pages only. Uses the same geometries, textures and station poses as the world. */
public final class EncounterProbe extends Screen {
    private static final String[] EVENTS = {"evt_01","evt_02","evt_03","evt_04","evt_05",
            "evt_08","evt_10","evt_11","evt_12","market"};
    private static final String[] CAPTIONS = {"Алтарь жертвы","Контракт","Кузница","Зеркало души","Испытание",
            "Трапеза","Обмен душами","Благословения","Приманка","Торговец"};
    private static final String[] MOBS = {"soldier","archer","shield","magus","executor",
            "plague","soul","mimic","knight","king"};
    private static final String[] TITLES = {"Солдат","Лучник","Щитоносец","Маг","Палач",
            "Чумной жрец","Носитель души","Мимик","Чёрный рыцарь","Король"};
    private record Entry(String name,String title,ModelPart mesh) {}
    private final List<Entry> figures = new ArrayList<>();
    private final boolean bestiary;

    public EncounterProbe(boolean bestiary) {
        super(Component.literal(bestiary ? "Проклятое королевство  ·  Бестиарий" : "События и торговец"));
        this.bestiary=bestiary;
        for (int i=0;i<EVENTS.length;i++) {
            String name=bestiary ? MOBS[i] : EncounterDecor.model(EVENTS[i]);
            var mesh=RetinueRenderer.mesh(name).bakeRoot();
            if (!bestiary) EncounterDecor.pose(mesh,name,23);
            if ("mimic".equals(name)) mesh.getChild("head").xRot=-.65f;
            figures.add(new Entry(name,bestiary ? TITLES[i] : CAPTIONS[i],mesh));
        }
    }

    @Override public void render(GuiGraphics g,int mx,int my,float delta) {
        g.fillGradient(0,0,width,height,0xff121324,0xff30263c);
        g.drawCenteredString(font,title,width/2,10,0xffffd795);
        g.fill(17,142,width-17,143,0xff7c5e65);
        g.flush();
        Lighting.setupForEntityInInventory();
        var stack=g.pose();
        for (int i=0;i<figures.size();i++) {
            var entry=figures.get(i);
            int x=(2*(i%5)+1)*width/10, y=107+116*(i/5);
            int size=bestiary ? 33 : entry.name.equals("merchant") ? 37 : 48;
            stack.pushPose();
            stack.translate(x,y,150);
            stack.scale(size,size,-size);
            stack.mulPose(Axis.XP.rotationDegrees(bestiary ? 6 : 13));
            stack.mulPose(Axis.YP.rotationDegrees(-24));
            stack.translate(0,-1.5,0);
            var type=RenderType.entityCutoutNoCull(id("textures/entity/"+entry.name+".png"));
            entry.mesh.render(stack,g.bufferSource().getBuffer(type),15728880,OverlayTexture.NO_OVERLAY);
            stack.popPose();
            g.flush();
            g.drawCenteredString(font,entry.title,x,y+14,0xfff6d595);
        }
        Lighting.setupFor3DItems();
    }
}
