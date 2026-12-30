package dev.lastcitadel.client.combat;

import com.mojang.math.Axis;
import dev.lastcitadel.gameplay.SpellMark.Kind;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.network.chat.Component;
import net.minecraft.world.phys.Vec3;

/** Same normalized size to compare the four motifs and early/late timing. */
public final class SpellProbe extends Screen {
    public SpellProbe() { super(Component.literal("Зоны заклинаний")); }

    @Override public void render(GuiGraphics g, int mx, int my, float delta) {
        g.fillGradient(0,0,width,height,0xff121324,0xff30263c);
        g.drawCenteredString(font, title, width/2, 10, 0xffffd795);
        for (int row = 0; row < 2; row++) {
            int y = 81 + row*112;
            g.drawCenteredString(font, row == 0 ? "Начало" : "Перед завершением", width/2, y-50, 0xffc7bee0);
            for (var kind : Kind.values()) {
                int x = (2*kind.ordinal()+1)*width/8;
                var stack = g.pose();
                g.flush();
                stack.pushPose();
                stack.translate(x,y,110);
                stack.scale(13,13,-13);
                stack.mulPose(Axis.XP.rotationDegrees(-52));
                SpellRenderer.draw(g.bufferSource().getBuffer(RenderType.debugQuads()),stack.last().pose(),
                        Vec3.ZERO,kind,3.5f,row == 0 ? .15f : .82f);
                stack.popPose();
                g.flush();
                String label = switch (kind) {
                    case SANCTUARY -> "Освящение";
                    case METEOR -> "Метеор";
                    case FIRE -> "Огонь";
                    case RIFT -> "Раскол";
                };
                g.drawCenteredString(font,label,x,y+41,0xfff6d595);
            }
        }
    }
}
