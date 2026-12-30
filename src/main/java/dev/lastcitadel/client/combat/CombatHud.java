package dev.lastcitadel.client.combat;

import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Hero;
import java.util.Set;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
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
    private static final int GOLD = 0xfff6d595, TEXT = 0xfff5efff, MINT = 0xff85e3cd, RED = 0xffff8887;
    private static final int INK = 0xe5111022, MUTED = 0xffb7accc, LINE = 0xffa77d50;
    private static final ResourceLocation ARENA=id("arena");
    private static final Set<ResourceLocation> HIDDEN = Set.of(HOTBAR, EXPERIENCE_BAR, EXPERIENCE_LEVEL,
            PLAYER_HEALTH, ARMOR_LEVEL, FOOD_LEVEL, VEHICLE_HEALTH, AIR_LEVEL, SELECTED_ITEM_NAME,
            EFFECTS, BOSS_OVERLAY, JUMP_METER, SPECTATOR_TOOLTIP);
    private static final KeyMapping[] KEYS = {
            new KeyMapping("key.lastcitadel.ram", GLFW.GLFW_KEY_Z, "Last Citadel"),
            new KeyMapping("key.lastcitadel.bastion", GLFW.GLFW_KEY_X, "Last Citadel"),
            new KeyMapping("key.lastcitadel.sword", GLFW.GLFW_KEY_R, "Last Citadel"),
            new KeyMapping("key.lastcitadel.axe", GLFW.GLFW_KEY_V, "Last Citadel")
    };
    private static final KeyMapping DETAILS = new KeyMapping("key.lastcitadel.details", GLFW.GLFW_KEY_B, "Last Citadel");

    @EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
    public static final class Bindings {
        @SubscribeEvent public static void register(RegisterKeyMappingsEvent event) {
            ClientBridge.onSnapshot(dev.lastcitadel.client.classselect.ClassScreen::receive);
            for (var key : KEYS) event.register(key);
            event.register(DETAILS);
        }
    }

    private static Member self(View v) {
        var player = Minecraft.getInstance().player;
        if (v == null || player == null || v.run().phase().lobby() || NONE.equals(v.run().runId())) return null;
        for (var m : v.party().players()) if (player.getUUID().equals(m.id())) return m;
        return null;
    }

    // Consume before Minecraft.handleKeybinds. The server still enforces the equipped slot.
    @SubscribeEvent public static void beforeInput(ClientTickEvent.Pre event) {
        var mc = Minecraft.getInstance();
        var me = self(ClientBridge.current().orElse(null));
        if (me==null || me.life()!=Life.ALIVE || mc.screen!=null) return;
        for (var slot : mc.options.keyHotbarSlots) drain(slot);
        drain(mc.options.keySwapOffhand);
        drain(mc.options.keyDrop);
        drain(mc.options.keyInventory);
        drain(mc.options.keyPickItem);
    }

    private static void drain(KeyMapping key) {
        while (key.consumeClick()) { /* A queued click must not leak into survival. */ }
    }

    @SubscribeEvent public static void scroll(InputEvent.MouseScrollingEvent event) {
        var mc = Minecraft.getInstance();
        var me = self(ClientBridge.current().orElse(null));
        if (me != null && me.life() == Life.ALIVE && mc.screen == null) event.setCanceled(true);
    }

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        var mc = Minecraft.getInstance();
        var view = ClientBridge.current().orElse(null);
        var player = self(view);
        drain(DETAILS);
        for (int i = 0; i < KEYS.length; i++) {
            boolean pressed = false;
            while (KEYS[i].consumeClick()) pressed = true;
            if (pressed && player != null && player.life() == Life.ALIVE && view.run().phase() == Phase.ACTIVE_NODE
                    && view.panel() == Panel.NONE && mc.screen == null && mc.isWindowActive()) {
                var stats = player.combat();
                if (i==0 && stats.firstCooldown()>0 || i==1 && stats.secondCooldown()>0) continue;
                ClientBridge.send(i < 2 ? Verb.ABILITY : Verb.WEAPON, NONE, EMPTY, i % 2);
            }
        }
    }

    @SubscribeEvent public static void hide(RenderGuiLayerEvent.Pre event) {
        if (!HIDDEN.contains(event.getName())) return;
        var view = ClientBridge.current().orElse(null);
        var mc = Minecraft.getInstance();
        if (view == null || mc.level == null || mc.player == null) return;
        boolean inParty = !NONE.equals(view.party().partyId()) && ARENA.equals(mc.level.dimension().location());
        if (inParty || self(view) != null) event.setCanceled(true);
    }

    @SubscribeEvent public static void draw(RenderGuiEvent.Post event) {
        var mc = Minecraft.getInstance();
        var view = ClientBridge.current().orElse(null);
        var member = self(view);
        if (member == null || mc.screen != null || mc.options.hideGui) return;
        paint(event.getGuiGraphics(),view,member);
    }

    private static String fit(Font font, String text, int width) {
        return font.width(text)<=width ? text : font.plainSubstrByWidth(text,Math.max(0,width-font.width("…")))+"…";
    }

    private static String key(Font font, KeyMapping mapping, int width) {
        return fit(font, mapping.getTranslatedKeyMessage().getString(),width);
    }

    private static void bar(GuiGraphics g, int x, int y, int width, float fraction, int color) {
        int end = x+1+Math.round((width-2)*Math.clamp(fraction,0f,1f));
        g.fill(x,y,x+width,y+6,LINE);
        g.fill(x+1,y+1,x+width-1,y+5,0xff311828);
        if (end>x+1) {
            g.fill(x+1,y+1,end,y+5,color);
            g.fill(x+1,y+1,end,y+2,0x55ffffff);
        }
    }

    private static String hp(CombatSnapshot c) {
        return (int)Math.ceil(c.hp())+" / "+(int)Math.ceil(c.maxHp());
    }

    private static String state(Member m) {
        if (!m.connected()) return "Нет связи";
        return switch (m.life()) {
            case SPECTATING_DEAD -> "Наблюдает";
            case REVIVING -> "Возрождение";
            case ALIVE -> hp(m.combat());
        };
    }

    private static void party(GuiGraphics g, Font f, View view, Member me) {
        int w=g.guiWidth(), row=5, width=Math.min(172,w/2+8);
        for (var ally : view.party().players()) {
            if (ally.id().equals(me.id())) continue;
            var text=state(ally);
            int right=width-f.width(text);
            g.fill(4,row,width+4,row+13,INK);
            g.drawString(f,fit(f,ally.name(),right-12),8,row+2,TEXT);
            g.drawString(f,text,right,row+2,!ally.connected() ? MUTED : ally.life()==Life.ALIVE ? MINT : RED);
            row+=14;
        }
        String balance="◆ "+view.run().wallet();
        g.fill(w-f.width(balance)-14,5,w-4,20,INK);
        g.drawString(f,balance,w-f.width(balance)-9,9,GOLD);
    }

    private static void objective(GuiGraphics g, Font f, View view) {
        int w=g.guiWidth(), width=Math.min(w-12,348);
        var obj=view.run().objective();
        boolean boss=obj.bossPhase()>0;
        String name=switch (view.run().phase()) {
            case ROUTE_SELECTION -> "Выбор маршрута · ПКМ по порталу";
            case TRANSITION, STARTING -> "Переход";
            case NODE_CLEARED -> "Узел пройден";
            default -> obj.title();
        };
        if (name.isBlank()) return;
        String tail="";
        if (obj.goal()>0) tail+="  "+obj.progress()+"/"+obj.goal();
        if (boss) tail+="  ·  Фаза "+obj.bossPhase();
        if (obj.ticksLeft()>0) tail+="  ·  "+((obj.ticksLeft()+19L)/20)+" с";
        var title=fit(f,name,width-10-f.width(tail))+tail;
        int y=view.party().players().size()>1 ? 49 : 23;
        int x=(w-width)/2;
        g.fill(x,y,x+width,y+(boss ? 22 : 14),INK);
        g.drawCenteredString(f,title,w/2,y+3,boss ? RED : GOLD);
        if (boss) bar(g,x+4,y+14,width-8,obj.bossFraction(),0xffcf3c5a);
    }

    private static void ability(GuiGraphics g, Font f, Hero hero, int i, int ticks, int x, int y, int width) {
        g.blit(id("textures/gui/"+hero.key.getPath()+"_"+(i+1)+".png"),x,y,0,0,16,16,16,16);
        String time=ticks>0 ? ((ticks+19L)/20)+" с" : "";
        String bind=key(f,KEYS[i],Math.min(37,width/4));
        int left=x+21+f.width(bind);
        g.drawString(f,bind,x+18,y+4,GOLD);
        g.drawString(f,fit(f,i==0 ? hero.first : hero.second,x+width-left-f.width(time)-3),left,y+4,ticks>0 ? MUTED : TEXT);
        g.drawString(f,time,x+width-f.width(time),y+4,MINT);
    }

    private static String effect(ResourceLocation id) {
        if (id.getPath().startsWith("hunter_"))
            return Component.translatable("effect.lastcitadel.hunter", id.getPath().substring(7)).getString();
        return Component.translatableWithFallback("effect."+id.getNamespace()+"."+id.getPath(),id.getPath()).getString();
    }

    private static void effects(GuiGraphics g, Font f, CombatSnapshot c, int bottom, boolean expanded) {
        var list=c.effects();
        if (list.isEmpty()) return;
        int w=g.guiWidth();
        // Keep the 32-entry wire limit clear of the group and objective at 320 x 240.
        int rows=Math.max(1,(bottom-72)/13);
        int cols=expanded ? Math.max(Math.ceilDiv(list.size(),rows),Math.clamp(w/140,2,4)) : 1;
        int width=expanded ? Math.min(154,(w-10)/cols) : Math.min(154,w/2);
        int limit=expanded ? list.size() : Math.min(3,list.size());
        for (int i=0;i<limit;i++) {
            int right=w-5-(i%cols)*width, y=bottom-13*(i/cols+1);
            var id=list.get(i);
            String label=effect(id);
            if (!expanded && i==limit-1 && list.size()>limit) label="+"+(list.size()-limit+1)+"  ·  "+key(f,DETAILS,42)+"  Эффекты";
            label=fit(f,label,width-8);
            int color=switch(id.getPath()) {
                case "weakness","curse","sacrifice" -> RED;
                default -> MINT;
            };
            g.fill(expanded ? right-width : right-f.width(label)-8,y,right,y+12,INK);
            g.drawString(f,label,right-f.width(label)-4,y+2,color);
        }
    }

    public static void paint(GuiGraphics g, View view, Member member) {
        paint(g,view,member,DETAILS.isDown());
    }

    public static void paint(GuiGraphics g, View view, Member member, boolean expanded) {
        var f=Minecraft.getInstance().font;
        var hero=Hero.find(member.classId());
        if (hero==null) return;
        var c=member.combat();
        int w=g.guiWidth(), y=g.guiHeight()-48;
        party(g,f,view,member);
        objective(g,f,view);
        if (member.life()!=Life.ALIVE) {
            String status=member.life()==Life.REVIVING ? "Возрождение" : "Вы погибли · Наблюдение";
            g.fill(0,y,w,y+48,INK);
            g.drawCenteredString(f,status,w/2,y+9,GOLD);
            if (member.life()!=Life.REVIVING)
                g.drawCenteredString(f,"Возврат через носителя души или торговца",w/2,y+25,TEXT);
            return;
        }
        effects(g,f,c,y-3,expanded);
        int span=Math.min(490,w-8), left=(w-span)/2, a=span*28/100, b=span*44/100;
        g.fill(left,y,left+span,y+45,INK);
        g.fill(left,y,left+span,y+1,LINE);
        bar(g,left+6,y+6,a-12,c.maxHp()>0 ? c.hp()/c.maxHp() : 0,0xffcd394e);
        g.drawString(f,fit(f,hp(c),a-10),left+6,y+16,TEXT);
        g.drawString(f,fit(f,hero.passive,a-10),left+6,y+29,MINT);
        ability(g,f,hero,0,c.firstCooldown(),left+a+2,y+5,b-10);
        ability(g,f,hero,1,c.secondCooldown(),left+a+2,y+24,b-10);
        int x=left+a+b, width=span-a-b;
        if (c.weaponId().equals(EMPTY)) return;
        var item=Component.translatable("item.lastcitadel."+c.weaponId().getPath()).getString();
        g.fill(x,y+3,x+1,y+42,0xff645475);
        g.blit(id("textures/item/"+c.weaponId().getPath()+".png"),x+4,y+4,16,16,0,0,16,16,16,16);
        String bindings=key(f,KEYS[2],(width-11)/2)+" / "+key(f,KEYS[3],(width-11)/2);
        g.drawString(f,fit(f,bindings,width-26),x+24,y+9,GOLD);
        g.drawString(f,fit(f,item,width-8),x+4,y+28,TEXT);
    }
}
