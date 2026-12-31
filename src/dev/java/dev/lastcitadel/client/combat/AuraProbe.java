package dev.lastcitadel.client.combat;

import com.mojang.blaze3d.platform.Lighting;
import com.mojang.math.Axis;
import dev.lastcitadel.gameplay.Bestiary.Affix;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.network.chat.Component;
import org.joml.Quaternionf;
import static dev.lastcitadel.api.Contract.id;

/** Same body in all three columns to reveal differences in the marks alone. */
public final class AuraProbe extends Screen {
    private static final Affix[] TYPES = {Affix.HASTE, Affix.SIPHON, Affix.REPULSE};
    private static final String[] LABELS = {"Стремительный", "Вампир", "Громовержец"};
    private final ModelPart body = RetinueRenderer.mesh("soldier").bakeRoot();

    public AuraProbe() {
        super(Component.literal("Элитные стражи"));
    }

    @Override public void render(GuiGraphics g, int mx, int my, float delta) {
        g.fillGradient(0,0,width,height,0xff121324,0xff30263c);
        g.drawCenteredString(font,title,width/2,12,0xffffd795);
        g.flush();
        var stack = g.pose();
        Lighting.setupForEntityInInventory();
        for (int i=0; i<TYPES.length; i++) {
            int x = (2*i+1)*width/6;
            stack.pushPose();
            stack.translate(x,184,150);
            stack.scale(65,65,-65);
            stack.pushPose();
            stack.mulPose(Axis.YP.rotationDegrees(-18));
            stack.translate(0,-1.5,0);
            var type = RenderType.entityCutoutNoCull(id("textures/entity/soldier.png"));
            body.render(stack,g.bufferSource().getBuffer(type),15728880,OverlayTexture.NO_OVERLAY);
            stack.popPose();
            g.flush();
            stack.scale(1,-1,-1);
            EliteAura.draw(g.bufferSource().getBuffer(RenderType.debugQuads()),stack,new Quaternionf(),TYPES[i],12);
            stack.popPose();
            g.flush();
            g.drawCenteredString(font,LABELS[i],x,198,0xfff6d595);
            stack.pushPose();
            stack.translate(x,231,150);
            stack.scale(4,-4,4);
            EliteAura.rune(g.bufferSource().getBuffer(RenderType.debugQuads()),stack.last().pose(),TYPES[i]);
            stack.popPose();
            g.flush();
        }
        Lighting.setupFor3DItems();
    }
}
