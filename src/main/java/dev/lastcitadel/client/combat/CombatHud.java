package dev.lastcitadel.client.combat;

import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Hero;
import dev.lastcitadel.client.ClientNetwork;
import dev.lastcitadel.client.MenuArt;
import dev.lastcitadel.client.UiViewport;
import dev.lastcitadel.client.CitadelUi;
import dev.lastcitadel.client.UiTheme;
import net.minecraft.core.registries.BuiltInRegistries;
import static dev.lastcitadel.client.CitadelUi.*;
import java.util.HashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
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
                && (ARENA.equals(mc.level.dimension().location())
                || TidewatchLobby.DIMENSION.equals(mc.level.dimension().location()));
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
        if (member.life() == Life.ALIVE && mc.options.getCameraType().isFirstPerson()) {
            var g = event.getGuiGraphics();
            try (var ui = new CitadelUi(g, UiViewport.fit(g.guiWidth(), g.guiHeight()))) {
                reticle(ui, mc, member);
            }
        }
    }

    private static void reticle(CitadelUi ui, Minecraft mc, Member me) {
        boolean enemy = mc.crosshairPickEntity instanceof dev.lastcitadel.gameplay.Revenant;
        boolean station = mc.crosshairPickEntity instanceof net.minecraft.world.entity.Interaction;
        int color = enemy ? UiTheme.DANGER : station ? ui.theme.key : ui.theme.paper;
        int radius = enemy || station ? 3 : 2;
        ui.g.fill(800 - radius, 450 - radius, 800 + radius, 450 + radius, color);
        if (station) {
            String key = mc.options.keyUse.getTranslatedKeyMessage().getString();
            ui.shade(800, 480, Math.min(163, ui.labelWidth(key, 17) + 35), 25, .6f);
            ui.center(key, 800, 480, 17, 162, ui.theme.key);
        } else if (mc.player.isUsingItem() && mc.player.getUseItem().getItem()
                instanceof dev.lastcitadel.gameplay.VolleyItem weapon) {
            int interval = weapon.shotInterval();
            int age = mc.player.getTicksUsingItem();
            boolean single = me.combat().weaponId().equals(id("arbalest"));
            float progress = single ? Math.min(1f, (float)age / interval) : (float)(age % interval) / interval;
            charge(ui, progress, single && progress == 1 ? ui.theme.key : UiTheme.SUCCESS);
        } else if (Hero.find(me.classId()) == Hero.WARRIOR || me.combat().weaponId().equals(id("dagger"))) {
            float strength = mc.player.getAttackStrengthScale(.5f);
            if (strength < 1) charge(ui, strength, ui.theme.key);
        }
    }

    private static void charge(CitadelUi ui, float progress, int color) {
        ui.g.fill(777, 469, 823, 472, 0x77233244);
        ui.g.fill(777, 469, 777 + Math.round(46 * progress), 472, color);
    }

    private static String effect(ResourceLocation id) {
        if (id.getPath().startsWith("hunter_"))
            return Component.translatable("effect.lastcitadel.hunter", id.getPath().substring(7)).getString();
        return Component.translatableWithFallback("effect."+id.getNamespace()+"."+id.getPath(),id.getPath()).getString();
    }

    public static void paint(GuiGraphics g, View view, Member member) {
        paint(g, view, member, DETAILS.isDown());
    }

    public static void paint(GuiGraphics g, View view, Member member, boolean expanded) {
        var hero = Hero.find(member.classId());
        if (hero == null) return;
        try (var ui = new CitadelUi(g, UiViewport.fit(g.guiWidth(), g.guiHeight()))) {
            roster(ui, view, member, hero);
            mission(ui, view, member);
            if (member.life() != Life.ALIVE) {
                ui.shade(800, 811, 477, 103, .65f);
                ui.heading(member.life() == Life.REVIVING ? "Возрождение" : "Вы погибли · Наблюдение",
                        800, 789, 41, 840, ui.theme.highlight);
                if (member.life() != Life.REVIVING)
                    ui.center("Возврат через носителя души или торговца", 800, 845, 22, 810, ui.theme.paper);
                return;
            }
            if (returned(view, member)) {
                ui.shade(800, 690, 236, 43, .58f);
                ui.center("Вы вернулись в бой", 800, 690, 23, 581, UiTheme.SUCCESS);
            } else ClientNetwork.rewardNotice(ui);
            equipment(ui, member);
            ability(ui, hero, 0, member.combat().firstCooldown(), 744);
            ability(ui, hero, 1, member.combat().secondCooldown(), 856);
            effects(ui, member.combat(), expanded);
        }
    }

    private static void bar(CitadelUi ui, int x, int y, int width, int height, float health, boolean ally) {
        int length = Math.round(width * Math.clamp(health, 0f, 1f));
        ui.g.fill(x, y, x + width, y + height, 0x72667489);
        if (length == 0) return;
        var t = ui.theme;
        if (ally) ui.g.fillGradient(x, y, x + length, y + height, t.allyLight, t.ally);
        else {
            ui.g.fillGradient(x, y, x + length, y + height / 2, t.healthLight, t.health);
            ui.g.fillGradient(x, y + height / 2, x + length, y + height, t.health, t.healthDark);
        }
    }

    private static String hp(CombatSnapshot c) {
        return (int)Math.ceil(c.hp()) + " / " + (int)Math.ceil(c.maxHp());
    }

    private static boolean passive(ResourceLocation effect) {
        String id = effect.getPath();
        return id.startsWith("hunter_") || id.startsWith("overload_") || id.equals("hardened");
    }

    private static void roster(CitadelUi ui, View view, Member me, Hero hero) {
        var c = me.combat();
        // Keep the unoccupied space below a solo player completely clear.
        ui.shade(205, 65, 318, 106, .63f);
        ui.art(crest(me.classId()), 71, 66, 68);
        ui.title(me.name(), 123, 51, 32, 169, ui.theme.paper);
        ui.right(hp(c), 386, 53, 18, 88, ui.theme.paper);
        bar(ui, 123, 75, 263, 9, c.maxHp() == 0 ? 0 : c.hp() / c.maxHp(), false);

        ui.art(MenuArt.skill(hero, 2), 134, 103, 23);
        String passiveText = hero.passive;
        int effects = 0;
        for (var e : c.effects()) {
            if (passive(e)) passiveText = effect(e);
            else if (++effects <= 2) statusIcon(ui, e, 320 + (effects - 1) * 27, 103, 23);
        }
        ui.label(passiveText, 153, 103, 17, 151, ui.theme.label);
        if (effects > 2) ui.label("+" + (effects - 2), 363, 103, 16, 36, ui.theme.key);

        int y = 154;
        for (var ally : view.party().players()) {
            if (ally.id().equals(me.id())) continue;
            boolean alive = ally.connected() && ally.life() == Life.ALIVE;
            String state = !ally.connected() ? "Нет связи" : switch (ally.life()) {
                case SPECTATING_DEAD -> "Наблюдает";
                case REVIVING -> "Возрождение";
                case ALIVE -> returned(view, ally) ? "Вернулся" : hp(ally.combat());
            };
            ui.shade(164, y + 7, 235, 63, .58f);
            ui.art(crest(ally.classId()), 66, y + 7, 40);
            int length = Math.min(102, ui.labelWidth(state, 16));
            ui.title(ally.name(), 98, y - 2, 26, 176 - length, ui.theme.paper);
            ui.right(state, 282, y, 16, 102, alive ? returned(view, ally) ? UiTheme.SUCCESS : ui.theme.paper : UiTheme.DANGER);
            if (alive && ally.combat().maxHp() > 0)
                bar(ui, 98, y + 16, 184, 6, ally.combat().hp() / ally.combat().maxHp(), true);
            y += 56;
        }
    }

    private static void mission(CitadelUi ui, View view, Member me) {
        var run = view.run();
        var o = run.objective();
        String money = String.valueOf(run.wallet());
        int coin = 1530 - Math.min(163, ui.titleWidth(money, 29));
        ui.shade(1421, 84, 337, 124, .62f);
        ui.right("Этап " + run.stage(), coin - 42, 54, 18, 147, ui.theme.label);
        ui.art(Art.COIN, coin, 53, 27);
        ui.rightTitle(money, 1553, 52, 29, 163, ui.theme.paper);
        var mc = Minecraft.getInstance();
        String timer = o.ticksLeft() >= 1200 ? CitadelUi.clock(Math.ceilDiv(o.ticksLeft(), 20))
                : o.ticksLeft() > 0 ? seconds(o.ticksLeft()) : "";
        if (run.phase() == Phase.ROUTE_SELECTION) {
            ui.rightTitle("Выбор маршрута", 1553, 99, 29, 349, ui.theme.paper);
            String key = me.life() != Life.ALIVE ? ClientNetwork.menuKey()
                    : mc.options.keyUse.getTranslatedKeyMessage().getString() + " по порталу";
            ui.right(key, 1553, 137, 19, 334, ui.theme.paper);
        } else if (run.phase() == Phase.NODE_CLEARED || !view.message().isEmpty()) {
            ui.right(view.message().isBlank() ? "Отряд выбирает награды" : ClientNetwork.menuKey() + "  ·  " + view.message(),
                    1554, 112, 20, 461, ui.theme.highlight);
        } else if (o.bossPhase() > 0) {
            String[] cue = o.title().split(" · ", 2);
            boolean king = o.id().equals(id("king"));
            ui.shade(800, 67, 392, 98, .62f);
            ui.heading(cue[0], 800, 38, 35, 598, ui.theme.paper);
            bar(ui, 566, 65, 468, 9, o.bossFraction(), false);
            String status = "Фаза " + o.bossPhase() + (cue.length > 1 ? "   ·   " + cue[1] : "");
            ui.center(status + (timer.isBlank() ? "" : "    " + timer), 800, 101, 19, 575, ui.theme.highlight);
            ui.rightTitle(king ? "Одолейте короля" : "Одолейте рыцаря", 1553, 99, 29, 340, ui.theme.paper);
        } else if (!o.title().isBlank()) {
            ui.rightTitle(o.title(), 1553, 97, 29, 390, ui.theme.paper);
            String counts = o.goal() > 0 ? o.progress() + " / " + o.goal() : "";
            ui.right(counts + (counts.isBlank() || timer.isBlank() ? "" : "     ·     ") + timer, 1553, 133, 18, 345, ui.theme.label);
            if (o.id().equals(id("siege")) && o.goal() > 0)
                bar(ui, 1306, 156, 247, 6, o.progress() / (float)o.goal(), true);
        }
    }

    private static void equipment(CitadelUi ui, Member me) {
        var actor = Minecraft.getInstance().player;
        boolean known = actor != null && actor.getUUID().equals(me.id());
        var active = me.combat().weaponId();
        if (active.equals(EMPTY)) return;
        String name = Component.translatableWithFallback("item.lastcitadel." + active.getPath(), active.getPath()).getString();
        ui.shade(142, 801, 223, 141, .61f);
        ui.title(name, 52, 739, 27, 269, ui.theme.paper);
        for (int slot = 0; slot < 2; slot++) {
            int x = 91 + slot * 90;
            var weapon = known ? BuiltInRegistries.ITEM.getKey(actor.getInventory().getItem(slot).getItem())
                    : slot == 0 ? active : EMPTY;
            if (EMPTY.equals(weapon) || !MOD_ID.equals(weapon.getNamespace())) continue;
            boolean selected = active.equals(weapon) && (!known || actor.getInventory().selected == slot);
            int size = selected ? 73 : 55;
            var art = MenuArt.icon(weapon);
            if (art != null) ui.art(art, x, 801, size, selected ? 1f : .57f);
            else ui.image(id("textures/item/" + weapon.getPath() + ".png"),
                    x - size / 2, 801 - size / 2, size, size);
            ui.center(abilityKey(slot + 2), x, 856, 18, 79, selected ? ui.theme.key : ui.theme.subtle);
        }
    }

    private static String seconds(int ticks) {
        long tenths = (ticks + 1L) / 2;
        return tenths / 10 + (tenths % 10 == 0 ? "" : "," + tenths % 10) + " с";
    }

    private static void ability(CitadelUi ui, Hero hero, int slot, int ticks, int x) {
        // Use the server's ticks directly, including any class-specific cooldown reduction.
        ui.shade(x, 819, 99, 114, .57f);
        ui.art(MenuArt.skill(hero, slot), x, 801, 74, ticks > 0 ? .27f : 1f);
        if (ticks > 0) ui.center(seconds(ticks), x, 801, 24, 92, ui.theme.highlight);
        ui.center(abilityKey(slot), x, 856, 18, 103, ui.theme.key);
    }

    private static void statusIcon(CitadelUi ui, ResourceLocation effect, int x, int y, int size) {
        var symbol = MenuArt.icon(effect);
        ui.art(symbol == null ? Art.STAR : symbol, x, y, size);
    }

    private static void effects(CitadelUi ui, CombatSnapshot c, boolean expanded) {
        var list = c.effects();
        String key = DETAILS.getTranslatedKeyMessage().getString();
        ui.shade(1494, 852, 170, 53, .58f);
        ui.right(key, 1539 - ui.labelWidth("Эффекты", 18), 853, 18, 134, ui.theme.key);
        ui.right("Эффекты", 1555, 853, 18, 157, ui.theme.label);
        if (!expanded) return;
        int rows = Math.min(16, Math.max(1, list.size()));
        int top = 807 - rows * 34;
        // The extra contrast only appears while the details binding is held.
        ui.g.fill(list.size() > 16 ? 912 : 1221, top - 8, 1566, 818, ui.theme.base & 0xceffffff);
        if (list.isEmpty()) ui.right("Нет активных эффектов", 1540, top + 16, 19, 310, ui.theme.label);
        for (int i = 0; i < list.size(); i++) {
            var id = list.get(i);
            int x = 1260 - i / rows * 313, y = top + (i % rows) * 34 + 16;
            int color = switch (id.getPath()) {
                case "weakness", "curse", "sacrifice" -> UiTheme.DANGER;
                default -> UiTheme.SUCCESS;
            };
            statusIcon(ui, id, x, y, 28);
            ui.label(effect(id), x + 26, y, 18, 261, color);
        }
    }
}
