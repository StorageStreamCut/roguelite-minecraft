package dev.lastcitadel.client.combat;

import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Hero;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.toasts.Toast;
import net.minecraft.client.gui.components.toasts.TutorialToast;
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
    private static final boolean[] held = new boolean[KEYS.length];
    private static final KeyMapping DETAILS = new KeyMapping("key.lastcitadel.details", GLFW.GLFW_KEY_B, "Last Citadel");

    @EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
    public static final class Bindings {
        @SubscribeEvent public static void register(RegisterKeyMappingsEvent event) {
            ClientBridge.onSnapshot(view -> {
                lifeChanges(view);
                dev.lastcitadel.client.classselect.ClassScreen.receive(view);
            });
            for (var key : KEYS) event.register(key);
            event.register(DETAILS);
        }
    }

    public static String abilityKey(int slot) {
        return KEYS[slot].getTranslatedKeyMessage().getString();
    }

    public static int tint(Hero hero) {
        return switch (hero) {
            case WARRIOR -> 0xffffac83;
            case RANGER -> 0xff81e8c0;
            case MAGE -> 0xffccafff;
            case PRIEST -> 0xffffdc82;
        };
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
        if (me==null || me.life()!=Life.ALIVE || mc.screen!=null || mc.isPaused() || !mc.isWindowActive()) {
            // A menu can close during this tick, before the Post event consumes clicks.
            for (var key : KEYS) drain(key);
            return;
        }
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

    // A may restore a spectator in one server tick, without a separate REVIVING snapshot.
    private static UUID observedRun = NONE;
    private static final Map<UUID,Life> lives = new HashMap<>();
    private static final Map<UUID,Integer> revived = new HashMap<>();

    private static void lifeChanges(View view) {
        UUID run = view == null || view.run().phase().lobby() ? NONE : view.run().runId();
        if (!run.equals(observedRun)) {
            observedRun = run;
            lives.clear();
            revived.clear();
        }
        if (NONE.equals(run)) return;
        for (var member : view.party().players()) {
            var previous = lives.put(member.id(),member.life());
            if (member.life() != Life.ALIVE || !member.connected()) revived.remove(member.id());
            else if (previous != null && previous != Life.ALIVE) revived.put(member.id(),60);
        }
    }

    private static boolean returned(View view, Member member) {
        return view.run().runId().equals(observedRun) && member.life() == Life.ALIVE
                && revived.containsKey(member.id());
    }

    private static boolean hiddenTutorial;

    private static boolean inCitadel(Minecraft mc, View view) {
        return view != null && !NONE.equals(view.party().partyId()) && mc.level != null
                && ARENA.equals(mc.level.dimension().location());
    }

    @SubscribeEvent public static void toast(ToastAddEvent event) {
        if (event.getToast() instanceof TutorialToast
                && inCitadel(Minecraft.getInstance(), ClientBridge.current().orElse(null))) {
            event.setCanceled(true);
            hiddenTutorial = true;
        }
    }

    private static void tutorial(Minecraft mc, View view) {
        if (inCitadel(mc,view)) {
            // A movement prompt can have been queued before ENTER. Keep all other toasts.
            var prompt = mc.getToasts().getToast(TutorialToast.class, Toast.NO_TOKEN);
            if (prompt != null) {
                prompt.hide();
                hiddenTutorial = true;
            }
        } else if (hiddenTutorial) {
            // The next vanilla tick resumes the current step without editing options.
            mc.getTutorial().stop();
            hiddenTutorial = false;
        }
    }

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        var mc = Minecraft.getInstance();
        var view = ClientBridge.current().orElse(null);
        tutorial(mc,view);
        if (view == null) lifeChanges(null);
        if (!revived.isEmpty() && mc.screen == null && !mc.isPaused()) {
            revived.replaceAll((id, ticks) -> ticks - 1);
            revived.values().removeIf(ticks -> ticks <= 0);
        }
        var player = self(view);
        drain(DETAILS);
        for (int i = 0; i < KEYS.length; i++) {
            boolean pressed = false;
            while (KEYS[i].consumeClick()) pressed = true;
            boolean repeated = held[i] && KEYS[i].isDown();
            held[i] = KEYS[i].isDown();
            if (pressed && !repeated && player != null && player.life() == Life.ALIVE
                    && view.run().phase() == Phase.ACTIVE_NODE && view.panel() == Panel.NONE
                    && mc.screen == null && !mc.isPaused() && mc.isWindowActive()) {
                // In a duplicate binding prefer the first command in the controls list.
                boolean conflict = false;
                for (int earlier=0; earlier<i; earlier++) if (KEYS[i].same(KEYS[earlier])) conflict = true;
                if (conflict) continue;
                var stats = player.combat();
                if (i==0 && stats.firstCooldown()>0 || i==1 && stats.secondCooldown()>0) continue;
                ClientBridge.send(i < 2 ? Verb.ABILITY : Verb.WEAPON, NONE, EMPTY, i % 2);
            }
        }
    }

    @SubscribeEvent public static void hide(RenderGuiLayerEvent.Pre event) {
        boolean reticle = CROSSHAIR.equals(event.getName());
        if (!reticle && !HIDDEN.contains(event.getName())) return;
        var view = ClientBridge.current().orElse(null);
        var mc = Minecraft.getInstance();
        if (view == null || mc.level == null || mc.player == null) return;
        if (reticle) {
            if (self(view) != null) event.setCanceled(true);
            return;
        }
        if (inCitadel(mc,view) || self(view) != null) event.setCanceled(true);
    }

    @SubscribeEvent public static void draw(RenderGuiEvent.Post event) {
        var mc = Minecraft.getInstance();
        var view = ClientBridge.current().orElse(null);
        var member = self(view);
        if (member == null || mc.screen != null || mc.options.hideGui) return;
        paint(event.getGuiGraphics(),view,member);
        if (member.life() == Life.ALIVE && mc.options.getCameraType().isFirstPerson())
            reticle(event.getGuiGraphics(),mc,member);
    }

    private static void reticle(GuiGraphics g, Minecraft mc, Member me) {
        int x=g.guiWidth()/2, y=g.guiHeight()/2;
        boolean enemy = mc.crosshairPickEntity instanceof dev.lastcitadel.gameplay.Revenant;
        boolean station = mc.crosshairPickEntity instanceof net.minecraft.world.entity.Interaction;
        int color=enemy ? RED : station ? GOLD : TEXT;
        int gap=enemy ? 3 : 4;
        for (int sign : new int[]{-1,1}) {
            int dx=x+sign*gap, dy=y+sign*gap;
            g.fill(dx-2,y-1,dx+3,y+2,0xa5111022);
            g.fill(x-1,dy-2,x+2,dy+3,0xa5111022);
            g.fill(dx-1,y,dx+2,y+1,color);
            g.fill(x,dy-1,x+1,dy+2,color);
        }
        g.fill(x,y,x+1,y+1,color);
        if (station) {
            String key=fit(mc.font,mc.options.keyUse.getTranslatedKeyMessage().getString(),74);
            int half=mc.font.width(key)/2+5;
            g.fill(x-half,y+10,x+half,y+23,INK);
            g.drawCenteredString(mc.font,key,x,y+12,GOLD);
        } else if (mc.player.isUsingItem() && mc.player.getUseItem().getItem()
                instanceof dev.lastcitadel.gameplay.VolleyItem weapon) {
            int interval=weapon.shotInterval();
            int age=mc.player.getTicksUsingItem();
            boolean single=me.combat().weaponId().equals(id("arbalest"));
            float progress=single ? Math.min(1f,(float)age/interval) : (float)(age%interval)/interval;
            g.fill(x-9,y+9,x+9,y+12,INK);
            g.fill(x-8,y+10,x-8+Math.round(16*progress),y+11,single && progress==1 ? GOLD : MINT);
        } else if (Hero.find(me.classId())==Hero.WARRIOR || me.combat().weaponId().equals(id("dagger"))) {
            float strength=mc.player.getAttackStrengthScale(.5f);
            if (strength < 1) {
                g.fill(x-9,y+9,x+9,y+12,INK);
                g.fill(x-8,y+10,x-8+Math.round(16*strength),y+11,GOLD);
            }
        }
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
            boolean back = returned(view,ally);
            g.fill(4,row,width+4,row+13,back ? 0xf017433f : INK);
            if (back) g.fill(4,row,6,row+13,MINT);
            var hero=Hero.find(ally.classId());
            if (hero!=null)
                g.blit(id("textures/gui/"+hero.key.getPath()+".png"),6,row+1,11,11,0,0,32,32,32,32);
            g.drawString(f,fit(f,ally.name(),right-23),20,row+2,TEXT);
            var c=ally.combat();
            if (ally.connected() && ally.life()==Life.ALIVE && c.maxHp()>0) {
                int end=5+Math.round((width-2)*Math.clamp(c.hp()/c.maxHp(),0f,1f));
                g.fill(5,row+11,width+3,row+13,0xff3d2334);
                g.fill(5,row+11,end,row+13,c.hp() < .3f*c.maxHp() ? RED : MINT);
            }
            g.drawString(f,text,right,row+2,!ally.connected() ? MUTED : ally.life()==Life.ALIVE ? MINT : RED);
            row+=14;
        }
        String balance="Этап "+view.run().stage()+"   ◆ "+view.run().wallet();
        g.fill(w-f.width(balance)-14,5,w-4,20,INK);
        g.drawString(f,balance,w-f.width(balance)-9,9,GOLD);
    }

    private static void objective(GuiGraphics g, Font f, View view) {
        int w=g.guiWidth(), width=Math.min(w-12,348);
        var obj=view.run().objective();
        boolean boss=obj.bossPhase()>0;
        String name=switch (view.run().phase()) {
            case ROUTE_SELECTION -> "Выбор маршрута · " + Minecraft.getInstance().options.keyUse.getTranslatedKeyMessage().getString() + " по порталу";
            case TRANSITION, STARTING -> "Переход";
            case NODE_CLEARED -> "Узел пройден";
            default -> obj.title();
        };
        if (name.isBlank()) return;
        String tail="";
        if (obj.goal()>0) tail+="  "+obj.progress()+"/"+obj.goal();
        boolean king=obj.id().equals(id("king"));
        if (king) tail+="  ·  Фаза "+obj.bossPhase();
        if (obj.ticksLeft()>0) tail+="  ·  "+(king ? seconds(obj.ticksLeft()) : ((obj.ticksLeft()+19L)/20)+" с");
        var title=fit(f,name,width-10-f.width(tail))+tail;
        int y=view.party().players().size()>1 ? 49 : 23;
        int x=(w-width)/2;
        boolean siege=obj.id().equals(id("siege")) && obj.goal()>0;
        g.fill(x,y,x+width,y+(boss || siege ? 22 : 14),INK);
        g.drawCenteredString(f,title,w/2,y+3,boss ? RED : GOLD);
        if (boss) bar(g,x+4,y+14,width-8,obj.bossFraction(),0xffcf3c5a);
        if (siege) {
            float fraction=(float)obj.progress()/obj.goal();
            bar(g,x+4,y+14,width-8,fraction,fraction<.35f ? RED : MINT);
        }
    }

    private static String seconds(int ticks) {
        long tenths=(ticks+1L)/2;
        return ticks<=60 ? tenths/10+","+(tenths%10)+" с" : ((ticks+19L)/20)+" с";
    }

    private static void ability(GuiGraphics g, Font f, Hero hero, int i, int ticks, int x, int y, int width) {
        g.blit(id("textures/gui/"+hero.key.getPath()+"_"+(i+1)+".png"),x,y,0,0,16,16,16,16);
        String time=ticks>0 ? seconds(ticks) : "";
        if (ticks>0) {
            int shade=(int)Math.ceil(16*Math.min(1,(double)ticks/hero.baseCooldown(i)));
            g.fill(x,y+16-shade,x+16,y+16,0xac0d0a1e);
        } else g.fill(x,y+16,x+16,y+17,tint(hero));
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

    private static ResourceLocation effectIcon(ResourceLocation effect) {
        if (!MOD_ID.equals(effect.getNamespace())) return null;
        String name = switch (effect.getPath()) {
            case "bastion" -> "warrior_2";
            case "dodge" -> "ranger_2";
            case "weakness", "curse", "sacrifice", "mirror_first", "mirror_second", "tempered",
                    "overload_1", "overload_2", "marked", "hardened", "vitality", "stride", "might",
                    "focus", "bleed", "momentum", "chill", "ram_wave", "ricochet", "wildfire",
                    "consecration", "royal_guard", "execution" -> effect.getPath();
            default -> effect.getPath().startsWith("hunter_") ? "hunter" : null;
        };
        return name == null ? null : id("textures/gui/"+name+".png");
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
            boolean more = !expanded && i==limit-1 && list.size()>limit;
            if (more) label="+"+(list.size()-limit+1)+"  ·  "+key(f,DETAILS,42)+"  Эффекты";
            var icon = more ? null : effectIcon(id);
            int pad = icon == null ? 8 : 20;
            label=fit(f,label,width-pad);
            int color=switch(id.getPath()) {
                case "weakness","curse","sacrifice" -> RED;
                default -> MINT;
            };
            int left = expanded ? right-width : right-f.width(label)-pad;
            g.fill(left,y,right,y+12,INK);
            if (icon != null) g.blit(icon,left+2,y,12,12,0,0,16,16,16,16);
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
        if (returned(view,member) && !expanded) {
            var message=fit(f,Component.translatable("hud.lastcitadel.revived").getString(),w/2-36);
            g.fill(4,y-22,30+f.width(message),y-4,0xf017433f);
            g.blit(id("textures/gui/revival.png"),6,y-21,0,0,16,16,16,16);
            g.drawString(f,message,25,y-17,MINT);
        }
        effects(g,f,c,y-3,expanded);
        int span=Math.min(490,w-8), left=(w-span)/2, a=span*28/100, b=span*44/100;
        g.fillGradient(left,y,left+span,y+45,0xf0201b32,0xf00d0b1c);
        g.fill(left,y,left+span,y+1,LINE);
        g.fill(left,y,left+a,y+1,tint(hero));
        g.fill(left+a-3,y+5,left+a-2,y+41,0xff645475);
        bar(g,left+6,y+6,a-12,c.maxHp()>0 ? c.hp()/c.maxHp() : 0,0xffcd394e);
        g.drawString(f,fit(f,hp(c),a-10),left+6,y+16,TEXT);
        String passive=hero.passive;
        for (var effect : c.effects()) {
            String key=effect.getPath();
            if (key.startsWith("hunter_") || key.startsWith("overload_") || key.equals("hardened"))
                passive=effect(effect);
        }
        g.drawString(f,fit(f,passive,a-10),left+6,y+29,tint(hero));
        ability(g,f,hero,0,c.firstCooldown(),left+a+2,y+5,b-10);
        ability(g,f,hero,1,c.secondCooldown(),left+a+2,y+24,b-10);
        int x=left+a+b, width=span-a-b;
        if (c.weaponId().equals(EMPTY)) return;
        var item=Component.translatable("item.lastcitadel."+c.weaponId().getPath()).getString();
        g.fill(x,y+3,x+1,y+42,0xff645475);
        g.blit(id("textures/item/"+c.weaponId().getPath()+".png"),x+4,y+4,16,16,0,0,16,16,16,16);
        int keySpace=(width-27)/2;
        var actor=Minecraft.getInstance().player;
        for (int slot=0;slot<=1;slot++) {
            boolean known=actor!=null && actor.getUUID().equals(member.id());
            boolean selected=known && actor.getInventory().selected==slot;
            boolean empty=known && actor.getInventory().getItem(slot).isEmpty();
            int start=x+23+slot*keySpace;
            g.fill(start,y+5,start+keySpace-2,y+20,selected ? 0xff6a493c : 0xff2e2942);
            if (selected) g.fill(start,y+19,start+keySpace-2,y+20,GOLD);
            g.drawCenteredString(f,key(f,KEYS[slot+2],keySpace-5),start+keySpace/2-1,y+8,
                    empty ? 0xff85788e : selected ? GOLD : TEXT);
        }
        g.drawString(f,fit(f,item,width-8),x+4,y+28,TEXT);
    }
}
