package dev.lastcitadel.client.combat;

import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Hero;
import java.util.Set;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.*;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static net.neoforged.neoforge.client.gui.VanillaGuiLayers.*;

@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class CombatHud {
    private static final Set<ResourceLocation> HIDDEN = Set.of(HOTBAR, EXPERIENCE_BAR, EXPERIENCE_LEVEL,
            PLAYER_HEALTH, ARMOR_LEVEL, FOOD_LEVEL, VEHICLE_HEALTH, AIR_LEVEL, SELECTED_ITEM_NAME,
            EFFECTS, BOSS_OVERLAY, JUMP_METER, SPECTATOR_TOOLTIP);
    private static final KeyMapping[] KEYS = {
            new KeyMapping("key.lastcitadel.ram", GLFW.GLFW_KEY_Z, "Last Citadel"),
            new KeyMapping("key.lastcitadel.bastion", GLFW.GLFW_KEY_X, "Last Citadel"),
            new KeyMapping("key.lastcitadel.sword", GLFW.GLFW_KEY_R, "Last Citadel"),
            new KeyMapping("key.lastcitadel.axe", GLFW.GLFW_KEY_V, "Last Citadel")
    };

    @EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
    public static final class Bindings {
        @SubscribeEvent public static void register(RegisterKeyMappingsEvent event) {
            ClientBridge.onSnapshot(dev.lastcitadel.client.classselect.ClassScreen::receive);
            for (var key : KEYS) event.register(key);
        }
    }

    private static Member self(View v) {
        var player = Minecraft.getInstance().player;
        if (v == null || player == null || v.run().phase().lobby() || NONE.equals(v.run().runId())) return null;
        for (var m : v.party().players()) if (player.getUUID().equals(m.id())) return m;
        return null;
    }

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        var view = ClientBridge.current().orElse(null);
        var player = self(view);
        for (int i = 0; i < KEYS.length; i++) {
            boolean pressed = false;
            while (KEYS[i].consumeClick()) pressed = true;
            if (pressed && player != null && player.life() == Life.ALIVE && view.run().phase() == Phase.ACTIVE_NODE
                    && Minecraft.getInstance().screen == null && Minecraft.getInstance().isWindowActive()) {
                ClientBridge.send(i < 2 ? Verb.ABILITY : Verb.WEAPON, NONE, EMPTY, i % 2);
            }
        }
    }

    @SubscribeEvent public static void hide(RenderGuiLayerEvent.Pre event) {
        if (HIDDEN.contains(event.getName()) && self(ClientBridge.current().orElse(null)) != null)
            event.setCanceled(true);
    }

    private static void bar(GuiGraphics g, int x, int y, int width, float fraction) {
        g.fill(x, y, x + width, y + 6, 0xffac8455);
        g.fill(x+1, y+1, x+width-1, y+5, 0xff311828);
        g.fill(x+1, y+1, x+1+Math.round((width-2)*fraction), y+5, 0xffd64653);
    }

    @SubscribeEvent public static void draw(RenderGuiEvent.Post event) {
        var mc = Minecraft.getInstance();
        var view = ClientBridge.current().orElse(null);
        var member = self(view);
        if (member == null || mc.screen != null || mc.options.hideGui) return;
        paint(event.getGuiGraphics(),view,member);
    }

    public static void paint(GuiGraphics g, View view, Member member) {
        var mc = Minecraft.getInstance();
        var font = mc.font;
        var stats = member.combat();
        var hero = Hero.find(member.classId());
        if (hero == null) return;
        var objective = view.run().objective();
        int w = g.guiWidth(), y = g.guiHeight()-40;
        int gold = 0xfff1cb8e;
        g.fill(0,y,w,y+40,0xe4110e21);
        g.fill(0,y,w,y+1,0xff956c45);
        int width = Math.min(130, w/3);
        bar(g, 6, y+5, width, stats.maxHp() == 0 ? 0 : stats.hp()/stats.maxHp());
        g.drawString(font, (int)Math.ceil(stats.hp()) + " / " + (int) stats.maxHp(), 6,y+14,gold);
        String status = switch (member.life()) {
            case SPECTATING_DEAD -> "Наблюдение";
            case REVIVING -> "Возрождение";
            case ALIVE -> stats.weaponId().equals(id("sword_shield")) ? "Меч и щит" : stats.weaponId().equals(id("battle_axe")) ? "Боевой топор" : net.minecraft.network.chat.Component.translatable("item.lastcitadel." + stats.weaponId().getPath()).getString();
        };
        g.drawString(font, font.plainSubstrByWidth(status,width),6,y+26,gold);
        for (int i=0; i<2; i++) {
            int ticks = i == 0 ? stats.firstCooldown() : stats.secondCooldown();
            String label = KEYS[i].getTranslatedKeyMessage().getString() + "  " + (i==0 ? hero.first : hero.second);
            if (ticks > 0) label += "  " + ((ticks+19)/20) + " с";
            g.drawString(font, label,width+16,y+5+i*11,ticks > 0 ? 0xffafa5b6 : gold);
        }
        String buffs = (stats.effects().contains(id("hardened")) ? "Закалённый " : "")
                + (stats.effects().contains(id("bastion")) ? "Бастион" : "");
        g.drawString(font, buffs,width+16,y+27,0xff94ebd6);
        if (w >= 350) {
            g.drawString(font,KEYS[2].getTranslatedKeyMessage().getString()+"  I",w-72,y+7,gold);
            g.drawString(font,KEYS[3].getTranslatedKeyMessage().getString()+"  II",w-72,y+21,gold);
        }
        String coins = "◆ " + view.run().wallet();
        g.drawString(font, coins,w-font.width(coins)-6,6,gold);
        int row = 6;
        for (var ally : view.party().players()) {
            if (ally.id().equals(member.id())) continue;
            String hp = ally.life() == Life.ALIVE ? "" + (int)Math.ceil(ally.combat().hp()) : "†";
            g.drawString(font,font.plainSubstrByWidth(ally.name(),w/5)+" "+hp,5,row,gold);
            row += 11;
        }
        String title = objective.title();
        if (objective.goal()>0) title += "  "+objective.progress()+"/"+objective.goal();
        if (objective.ticksLeft()>0) title += "  ·  " + (objective.ticksLeft()+19)/20 + " с";
        if (objective.bossPhase()>0) {
            title += " · Фаза "+objective.bossPhase();
            bar(g,w/3,53,w/3,objective.bossFraction());
        }
        g.drawCenteredString(font,font.plainSubstrByWidth(title,w-12),w/2,41,gold);
    }
}
