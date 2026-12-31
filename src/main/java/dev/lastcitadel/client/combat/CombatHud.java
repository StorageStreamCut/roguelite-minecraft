package dev.lastcitadel.client.combat;

import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Hero;
import dev.lastcitadel.client.ClientNetwork;
import dev.lastcitadel.client.MenuArt;
import dev.lastcitadel.client.UiViewport;
import dev.lastcitadel.client.V3;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.core.registries.BuiltInRegistries;
import static dev.lastcitadel.client.V3.*;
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
    private static final int TEXT = IVORY, MINT = GREEN;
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
            ClientBridge.onSnapshot(CombatHud::lifeChanges);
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

    public static void paint(GuiGraphics g, View view, Member member) {
        paint(g, view, member, DETAILS.isDown());
    }

    public static void paint(GuiGraphics g, View view, Member member, boolean expanded) {
        var hero = Hero.find(member.classId());
        if (hero == null) return;
        try (var ui = new V3(g, UiViewport.fit(g.guiWidth(), g.guiHeight()))) {
            ui.background(VEIL);
            roster(ui, view, member, hero);
            mission(ui, view, member);
            if (member.life() != Life.ALIVE) {
                ui.heading(member.life() == Life.REVIVING ? "Возрождение" : "Вы погибли · Наблюдение",
                        800, 789, 41, 840, PALE);
                if (member.life() != Life.REVIVING)
                    ui.center("Возврат через носителя души или торговца", 800, 845, 22, 810, IVORY);
                return;
            }
            if (returned(view, member))
                ui.center("Вы вернулись в бой", 800, 690, 23, 581, GREEN);
            else ClientNetwork.rewardNotice(ui);
            equipment(ui, member);
            ability(ui, hero, 0, member.combat().firstCooldown(), 746);
            ability(ui, hero, 1, member.combat().secondCooldown(), 854);
            effects(ui, member.combat(), expanded);
        }
    }

    private static void bar(V3 ui, int x, int y, int width, int height, float health) {
        int end = Math.round((width - 4) * Math.clamp(health, 0f, 1f));
        ui.g.fill(x - 1, y - 1, x + width + 1, y + height + 1, 0xff241811);
        ui.border(x, y, width, height, 0xff977e52);
        ui.g.fill(x + 2, y + 2, x + width - 2, y + height - 2, 0xff272021);
        if (end > 0) ui.g.fillGradient(x + 2, y + 2, x + 2 + end, y + height - 2, 0xffe66548, 0xff830f0c);
        ui.diamond(x + width, y + height / 2, height / 2 + 1, GOLD);
        ui.diamond(x + width, y + height / 2, height / 2 - 2, 0xff543e26);
    }

    private static String hp(CombatSnapshot c) {
        return (int)Math.ceil(c.hp()) + " / " + (int)Math.ceil(c.maxHp());
    }

    private static void roster(V3 ui, View view, Member me, Hero hero) {
        var c = me.combat();
        ui.art(crest(me.classId()), 68, 64, 77);
        ui.title(me.name(), 113, 44, 32, 164, IVORY);
        ui.right(hp(c), 352, 48, 18, 83, PALE);
        bar(ui, 113, 63, 238, 13, c.maxHp() == 0 ? 0 : c.hp() / c.maxHp());
        var passive = switch (hero) {
            case WARRIOR -> Art.HARD;
            case RANGER -> Art.HUNT;
            case MAGE -> Art.CHARGE;
            case PRIEST -> Art.GRACE;
        };
        ui.art(passive, 124, 92, 24);
        String passiveText = hero.passive;
        for (var e : c.effects()) {
            String id = e.getPath();
            if (id.startsWith("hunter_") || id.startsWith("overload_") || id.equals("hardened")) passiveText = effect(e);
        }
        ui.label(passiveText, 142, 92, 16, 133, PALE);
        for (int i = 0; i < Math.min(c.effects().size(), 3); i++) {
            if (i == 2 && c.effects().size() > 3) ui.label("+" + (c.effects().size() - 2), 340, 92, 16, 42, GOLD);
            else statusIcon(ui, c.effects().get(i), 292 + i * 27, 92, 24);
        }

        int y = 132;
        for (var ally : view.party().players()) {
            if (ally.id().equals(me.id())) continue;
            boolean alive = ally.connected() && ally.life() == Life.ALIVE;
            String state = !ally.connected() ? "Нет связи" : switch (ally.life()) {
                case SPECTATING_DEAD -> "Наблюдает";
                case REVIVING -> "Возрождение";
                case ALIVE -> returned(view, ally) ? "Вернулся" : hp(ally.combat());
            };
            ui.art(crest(ally.classId()), 65, y + 4, 42);
            ui.title(ally.name(), 96, y - 4, 24, 117, IVORY);
            ui.right(state, 300, y - 2, 16, 85, alive ? returned(view, ally) ? GREEN : PALE : RED);
            if (alive && ally.combat().maxHp() > 0)
                bar(ui, 96, y + 12, 204, 9, ally.combat().hp() / ally.combat().maxHp());
            else ui.rule(91, y + 13, 209);
            y += 52;
        }
    }

    private static void mission(V3 ui, View view, Member me) {
        var run = view.run();
        var o = run.objective();
        ui.right("Этап " + run.stage(), 1446, 48, 19, 212, IVORY);
        ui.art(Art.COIN, 1491, 46, 34);
        ui.title(String.valueOf(run.wallet()), 1519, 47, 31, 74, PALE);
        ui.rule(1296, 72, 274);
        var mc = Minecraft.getInstance();
        String timer = o.ticksLeft() >= 1200 ? V3.clock(Math.ceilDiv(o.ticksLeft(), 20))
                : o.ticksLeft() > 0 ? seconds(o.ticksLeft()) : "";
        if (run.phase() == Phase.ROUTE_SELECTION) {
            ui.heading("Выбор маршрута", 1432, 101, 28, 265, PALE);
            String key = me.life() != Life.ALIVE ? ClientNetwork.menuKey()
                    : mc.options.keyUse.getTranslatedKeyMessage().getString() + " по порталу";
            ui.right(key, 1553, 137, 19, 334, IVORY);
        } else if (run.phase() == Phase.NODE_CLEARED || !view.message().isEmpty()) {
            ui.right(view.message().isBlank() ? "Отряд выбирает награды" : ClientNetwork.menuKey() + "  ·  " + view.message(),
                    1554, 112, 20, 461, PALE);
        } else if (o.bossPhase() > 0) {
            String[] cue = o.title().split(" · ", 2);
            boolean king = o.id().equals(id("king"));
            ui.heading(cue[0], 800, 40, 35, 598, IVORY);
            bar(ui, 566, 67, 468, 14, o.bossFraction());
            ui.diamond(566, 74, 8, GOLD);
            String status = "Фаза " + o.bossPhase() + (cue.length > 1 ? "   ·   " + cue[1] : "");
            ui.center(status + (timer.isBlank() ? "" : "    " + timer), 800, 101, 19, 575, PALE);
            ui.heading(king ? "Одолейте короля" : "Одолейте рыцаря", 1433, 100, 28, 272, IVORY);
        } else if (!o.title().isBlank()) {
            ui.heading(o.title(), 1372, 102, 29, 370, IVORY);
            String counts = o.goal() > 0 ? o.progress() + " / " + o.goal() : "";
            ui.right(counts + (counts.isBlank() || timer.isBlank() ? "" : "     ·     ") + timer, 1552, 138, 19, 345, PALE);
            if (o.id().equals(id("siege")) && o.goal() > 0)
                bar(ui, 1302, 160, 247, 10, o.progress() / (float)o.goal());
        }
    }

    private static void equipment(V3 ui, Member me) {
        var actor = Minecraft.getInstance().player;
        boolean known = actor != null && actor.getUUID().equals(me.id());
        var active = me.combat().weaponId();
        if (active.equals(EMPTY)) return;
        String name = Component.translatableWithFallback("item.lastcitadel." + active.getPath(), active.getPath()).getString();
        ui.heading(name, 141, 736, 26, 265, IVORY);
        for (int slot = 0; slot < 2; slot++) {
            int x = 86 + slot * 90;
            var weapon = known ? BuiltInRegistries.ITEM.getKey(actor.getInventory().getItem(slot).getItem())
                    : slot == 0 ? active : EMPTY;
            boolean selected = active.equals(weapon) && (!known || actor.getInventory().selected == slot);
            int size = selected ? 78 : 57;
            if (selected) {
                ui.art(Art.GLOW, x, 808, 132);
                ui.rule(x - 53, 848, 106);
            }
            var art = MenuArt.icon(weapon);
            if (art != null) ui.art(art, x, 803, size);
            else if (MOD_ID.equals(weapon.getNamespace()) && !weapon.equals(EMPTY)) {
                ui.image(id("textures/item/" + weapon.getPath() + ".png"), x - size / 2, 803 - size / 2, size, size);
            } else ui.diamond(x, 806, 6, LINE);
            ui.center(abilityKey(slot + 2), x, 869, 18, 77, selected ? PALE : DIM);
        }
    }

    private static String seconds(int ticks) {
        long tenths = (ticks + 1L) / 2;
        return tenths / 10 + (tenths % 10 == 0 ? "" : "," + tenths % 10) + " с";
    }

    private static void ability(V3 ui, Hero hero, int slot, int ticks, int x) {
        var skill = switch (hero) {
            case WARRIOR -> slot == 0 ? Art.RAM : Art.BASTION;
            case RANGER -> slot == 0 ? Art.ARROWS : Art.DASH;
            case MAGE -> slot == 0 ? Art.METEOR : Art.ICE;
            case PRIEST -> slot == 0 ? Art.SMITE : Art.SANCTIFY;
        };
        if (ticks == 0) ui.art(Art.GLOW, x, 802, 132);
        ui.medal(skill, ticks == 0 ? Art.BRASS : Art.PATINA, x, 802, 76);
        if (ticks > 0) {
            float remaining = Math.min(1f, (float)ticks / hero.baseCooldown(slot));
            arc(ui, x, 802, 0, 37, remaining, 0xbd03090f);
            arc(ui, x, 802, 37, 41, 1f - remaining, 0xffcee2e8);
            ui.center(seconds(ticks), x, 802, 22, 66, IVORY);
        }
        ui.center(abilityKey(slot), x, 865, 19, 97, PALE);
    }

    // One batch per sector. Remaining ticks are from the server, no local ability timer.
    private static void arc(V3 ui, int x, int y, int inner, int outer, float fraction, int color) {
        if (fraction <= 0) return;
        int n = (int)Math.ceil(64 * fraction);
        var matrix = ui.g.pose().last().pose();
        var b = ui.g.bufferSource().getBuffer(RenderType.gui());
        float dx = 0, dy = -1;
        for (int i = 1; i <= n; i++) {
            double theta = 2 * Math.PI * fraction * i / n;
            float nextX = (float)Math.sin(theta), nextY = -(float)Math.cos(theta);
            b.addVertex(matrix, x + dx * inner, y + dy * inner, 0).setColor(color);
            b.addVertex(matrix, x + nextX * inner, y + nextY * inner, 0).setColor(color);
            b.addVertex(matrix, x + nextX * outer, y + nextY * outer, 0).setColor(color);
            b.addVertex(matrix, x + dx * outer, y + dy * outer, 0).setColor(color);
            dx = nextX;
            dy = nextY;
        }
        ui.g.flush();
    }

    private static void statusIcon(V3 ui, ResourceLocation effect, int x, int y, int size) {
        var symbol = MenuArt.icon(effect);
        if (symbol != null) ui.art(symbol, x, y, size);
        else if (effectIcon(effect) != null)
            ui.image(effectIcon(effect), x - size / 2, y - size / 2, size, size);
        else ui.diamond(x, y, 6, GOLD);
    }

    private static void effects(V3 ui, CombatSnapshot c, boolean expanded) {
        var list = c.effects();
        String key = DETAILS.getTranslatedKeyMessage().getString();
        ui.right(key + "     Эффекты", 1555, 858, 18, 266, IVORY);
        if (!expanded) return;
        int rows = Math.min(16, Math.max(1, list.size()));
        int top = 807 - rows * 34;
        ui.g.fill(list.size() > 16 ? 912 : 1221, top - 8, 1566, 818, 0xe50a0e10);
        if (list.isEmpty()) ui.right("Нет активных эффектов", 1540, top + 16, 19, 310, MUTED);
        for (int i = 0; i < list.size(); i++) {
            var id = list.get(i);
            int x = 1260 - i / rows * 313, y = top + (i % rows) * 34 + 16;
            int color = switch (id.getPath()) {
                case "weakness", "curse", "sacrifice" -> RED;
                default -> GREEN;
            };
            statusIcon(ui, id, x, y, 28);
            ui.label(effect(id), x + 26, y, 18, 261, color);
        }
    }
}
