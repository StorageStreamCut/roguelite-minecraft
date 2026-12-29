package dev.lastcitadel.client.classselect;

import dev.lastcitadel.api.ClientBridge;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import static dev.lastcitadel.api.Contract.*;

public final class WarriorScreen extends Screen {
    private WarriorScreen() { super(Component.literal("Воин")); }

    public static void receive(View view) {
        var mc = Minecraft.getInstance();
        if (view.panel() == Panel.CLASS && view.run().phase().lobby()) {
            if (!(mc.screen instanceof WarriorScreen)) mc.setScreen(new WarriorScreen());
        } else if (mc.screen instanceof WarriorScreen) mc.setScreen(null);
    }

    @Override protected void init() {
        addRenderableWidget(Button.builder(Component.literal("Выбрать воина"),
                button -> ClientBridge.send(Verb.SELECT_CLASS,NONE,id("warrior"),0))
                .bounds(width/2-80,height/2+48,160,20).build());
    }

    @Override public void render(GuiGraphics g, int x, int y, float delta) {
        super.render(g,x,y,delta);
        int cx=width/2, cy=height/2;
        g.fill(cx-149,cy-78,cx+149,cy+43,0xffb88751);
        g.fill(cx-148,cy-77,cx+148,cy+42,0xff131026);
        g.drawCenteredString(font,"Воин  ·  Меч и щит",cx,cy-64,0xfff4cd88);
        g.drawCenteredString(font,"Таран  ·  рывок и отбрасывание  ·  12 с",cx,cy-40,0xfff6e7cb);
        g.drawCenteredString(font,"Бастион  ·  защита и провокация  ·  25 с",cx,cy-23,0xfff6e7cb);
        g.drawCenteredString(font,"Закалённый",cx,cy-1,0xfff4cd88);
        g.drawCenteredString(font,"После блока следующий удар сильнее",cx,cy+14,0xfff6e7cb);
    }
    @Override public void onClose() {
        ClientBridge.send(Verb.CLOSE,NONE,EMPTY,0);
        super.onClose();
    }
    @Override public boolean isPauseScreen() { return false; }
}
