package dev.lastcitadel.client.combat;

import dev.lastcitadel.StationFocus;
import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Hero;
import dev.lastcitadel.gameplay.PracticeTarget;
import dev.lastcitadel.client.ClientNetwork;
import dev.lastcitadel.client.MenuArt;
import dev.lastcitadel.client.UiViewport;
import dev.lastcitadel.client.CitadelUi;
import dev.lastcitadel.client.CitadelScreen;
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

    // Only the owner tracks these hitboxes. This is an input hint, never permission to hit anything.
    private static boolean practicing(Minecraft mc, View view) {
        return mc.player != null && view != null && view.run().phase().lobby() && NONE.equals(view.run().runId())
                && !NONE.equals(view.party().partyId()) && view.panel() == Panel.NONE && mc.level != null
                && TidewatchLobby.DIMENSION.equals(mc.level.dimension().location())
                && !mc.level.getEntitiesOfClass(PracticeTarget.class, mc.player.getBoundingBox().inflate(16)).isEmpty();
    }

    // Consume before Minecraft.handleKeybinds. The server still enforces the equipped slot.
    @SubscribeEvent public static void beforeInput(ClientTickEvent.Pre event) {
        var mc = Minecraft.getInstance();
        var view = ClientBridge.current().orElse(null);
        var me = self(view);
        boolean practice = practicing(mc, view);
        if ((!practice && (me == null || me.life() != Life.ALIVE)) || mc.screen != null || mc.isPaused() || !mc.isWindowActive()) {
            // A menu can close during this tick, before the Post event consumes clicks.
            for (var key : KEYS) drain(key);
            return;
        }
        if (!practice) for (var slot : mc.options.keyHotbarSlots) drain(slot);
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
        boolean combat = player != null && player.life() == Life.ALIVE && view.run().phase() == Phase.ACTIVE_NODE
                && (view.panel() == Panel.NONE || view.panel() == Panel.SHOP);
        boolean practice = practicing(mc, view);
        drain(DETAILS);
        for (int i = 0; i < KEYS.length; i++) {
            boolean pressed = false;
            while (KEYS[i].consumeClick()) pressed = true;
            boolean repeated = held[i] && KEYS[i].isDown();
            held[i] = KEYS[i].isDown();
            if (pressed && !repeated && (combat || practice)
                    && mc.screen == null && !mc.isPaused() && mc.isWindowActive()) {
                // In a duplicate binding prefer the first command in the controls list.
                boolean conflict = false;
                for (int earlier=0; earlier<i; earlier++) if (KEYS[i].same(KEYS[earlier])) conflict = true;
                if (conflict) continue;
                if (combat) {
                    var stats = player.combat();
                    if (i==0 && stats.firstCooldown()>0 || i==1 && stats.secondCooldown()>0) continue;
                }
                ClientBridge.send(i < 2 ? Verb.ABILITY : Verb.WEAPON, NONE, EMPTY, i % 2);
            }
        }
    }

    @SubscribeEvent public static void hide(RenderGuiLayerEvent.Pre event) {
        boolean reticle = CROSSHAIR.equals(event.getName());
        boolean camera = CAMERA_OVERLAYS.equals(event.getName());
        if (!reticle && !camera && !HIDDEN.contains(event.getName())) return;
        var view = ClientBridge.current().orElse(null);
        var mc = Minecraft.getInstance();
        if (view == null || mc.level == null || mc.player == null) return;
        // In a run the vanilla vignette darkens the corners behind the HUD.
        // Leave the normal camera and crosshair alone outside Citadel gameplay.
        if (camera || reticle) {
            if (self(view) != null || reticle && mc.screen instanceof CitadelScreen) event.setCanceled(true);
            return;
        }
        if (inCitadel(mc,view) || self(view) != null) event.setCanceled(true);
    }

    @SubscribeEvent public static void draw(RenderGuiEvent.Post event) {
        var mc = Minecraft.getInstance();
        var view = ClientBridge.current().orElse(null);
        var member = self(view);
        if (member == null) return;
        if (mc.screen != null || mc.options.hideGui) return;
        var g = event.getGuiGraphics();
        try (var ui = new CitadelUi(g, UiViewport.hud(g.guiWidth(), g.guiHeight()))) {
            paint(ui, view, member, DETAILS.isDown());
            if (member.life() == Life.ALIVE && mc.options.getCameraType().isFirstPerson())
                reticle(ui, mc, member);
        }
    }

    private static void reticle(CitadelUi ui, Minecraft mc, Member me) {
        int x = ui.width / 2, y = ui.height / 2;
        boolean enemy = mc.crosshairPickEntity instanceof dev.lastcitadel.gameplay.Revenant;
        boolean station = mc.crosshairPickEntity instanceof net.minecraft.world.entity.Interaction hit
                && !StationFocus.MERCHANT.matches(hit) && !StationFocus.ROUTE.matches(hit);
        int color = enemy ? UiTheme.DANGER : station ? ui.theme.key : ui.theme.paper;
        ui.g.fill(x - 1, y - 1, x + 1, y + 1, color);
        if (station) {
            ui.center(mc.options.keyUse.getTranslatedKeyMessage().getString(), x, y + 13, 144, ui.theme.key);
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
        int x = ui.width / 2, y = ui.height / 2 + 8;
        ui.g.fill(x - 8, y, x - 8 + Math.round(16 * progress), y + 1, color);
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
        try (var ui = new CitadelUi(g, UiViewport.hud(g.guiWidth(), g.guiHeight()))) {
            paint(ui, view, member, expanded);
        }
    }

    private static void paint(CitadelUi ui, View view, Member member, boolean expanded) {
        var hero = Hero.find(member.classId());
        if (hero == null) return;
        int cx = ui.width / 2, bottom = ui.height;
        roster(ui, view, member, hero);
        mission(ui, view, member);
        if (member.life() != Life.ALIVE) {
            ui.center(member.life() == Life.REVIVING ? "Возрождение" : "Вы погибли · Наблюдение",
                    cx, bottom - 38, 324, ui.theme.highlight);
            if (member.life() != Life.REVIVING)
                ui.center("Возврат через носителя души или торговца", cx, bottom - 23, 320, ui.theme.paper);
            return;
        }
        if (returned(view, member)) ui.center("Вы вернулись в бой", cx, bottom - 70, 256, UiTheme.SUCCESS);
        else ClientNetwork.rewardNotice(ui);
        equipment(ui, member);
        ability(ui, hero, 0, member.combat().firstCooldown(), cx - 22);
        ability(ui, hero, 1, member.combat().secondCooldown(), cx + 22);
        effects(ui, member.combat(), expanded);
    }

    /** Only the filled fraction is painted. The empty part stays fully transparent. */
    private static void bar(CitadelUi ui, int x, int y, int width, int height, float health, boolean ally) {
        if (health <= 0) return;
        int length = Math.clamp(Math.round(width * health), 1, width);
        int color = ally ? ui.theme.allyLight : ui.theme.healthLight;
        ui.g.fill(x, y, x + length, y + height, color);
    }

    private static String hp(CombatSnapshot c) {
        return (int)Math.ceil(c.hp()) + "/" + (int)Math.ceil(c.maxHp());
    }

    private static boolean passive(ResourceLocation effect) {
        String id = effect.getPath();
        return id.startsWith("hunter_") || id.startsWith("overload_") || id.equals("hardened");
    }

    private static void playerStatus(CitadelUi ui, Member me, Hero hero, int right) {
        // A spectator can retain the last live snapshot until the server restores the hero.
        // Never show frozen HP, passives or status effects as if the player were still fighting.
        if (me.life() != Life.ALIVE) {
            ui.label(me.name(), 37, 15, right - 37, ui.theme.paper);
            boolean returning = me.life() == Life.REVIVING;
            ui.label(returning ? "Возрождение" : "Наблюдение", 37, 28, right - 37,
                    returning ? ui.theme.key : UiTheme.DANGER);
            return;
        }
        var c = me.combat();
        String hp = hp(c);
        ui.label(me.name(), 37, 15, right - 41 - ui.measure(hp), ui.theme.paper);
        ui.right(hp, right, 15, 66, ui.theme.highlight);
        bar(ui, 37, 22, 103, 3, c.maxHp() == 0 ? 0 : c.hp() / c.maxHp(), false);

        ui.art(MenuArt.skill(hero, 2), 41, 33, 10);
        String passiveText = hero.passive;
        int effects = 0;
        for (var e : c.effects()) {
            if (passive(e)) passiveText = effect(e);
            else if (++effects <= 2) statusIcon(ui, e, 128 + (effects - 1) * 11, 33);
        }
        ui.label(passiveText, 49, 33, effects > 0 ? 73 : 91, ui.theme.paper);
        if (effects > 2) ui.label("+" + (effects - 2), 146, 33, 24, ui.theme.key);
    }

    private static void roster(CitadelUi ui, View view, Member me, Hero hero) {
        int right = 140;
        ui.art(crest(me.classId()), 21, 21, 23);
        playerStatus(ui, me, hero, right);

        int y = 52;
        for (var ally : view.party().players()) {
            if (ally.id().equals(me.id())) continue;
            boolean alive = ally.connected() && ally.life() == Life.ALIVE;
            String state = !ally.connected() ? "Нет связи" : switch (ally.life()) {
                case SPECTATING_DEAD -> "Наблюдает";
                case REVIVING -> "Возрождение";
                case ALIVE -> returned(view, ally) ? "Вернулся" : hp(ally.combat());
            };
            ui.art(crest(ally.classId()), 20, y + 2, 14);
            boolean wrap = ui.measure(ally.name()) + ui.measure(state) > right - 35;
            ui.label(ally.name(), 31, y, wrap ? right - 31 : right - 35 - ui.measure(state), ui.theme.paper);
            int color = alive ? returned(view, ally) ? UiTheme.SUCCESS : ui.theme.paper : UiTheme.DANGER;
            if (wrap && !alive) ui.label(state, 31, y + 10, right - 31, color);
            else ui.right(state, right, wrap ? y + 10 : y, 79, color);
            if (alive && ally.combat().maxHp() > 0)
                bar(ui, 31, wrap ? y + 9 : y + 6, wrap ? right - 35 - ui.measure(state) : 81,
                        2, ally.combat().hp() / ally.combat().maxHp(), true);
            y += wrap ? 24 : 19;
        }
    }

    private static void mission(CitadelUi ui, View view, Member me) {
        var run = view.run();
        var o = run.objective();
        String money = String.valueOf(run.wallet());
        int right = ui.width - 14, coin = right - ui.measure(money) - 9;
        ui.right("Этап " + run.stage(), coin - 11, 16, 86, ui.theme.paper);
        ui.art(Art.COIN, coin, 16, 11);
        ui.right(money, right, 16, 64, ui.theme.paper);
        var mc = Minecraft.getInstance();
        String timer = o.ticksLeft() >= 1200 ? CitadelUi.clock(Math.ceilDiv(o.ticksLeft(), 20))
                : o.ticksLeft() > 0 ? seconds(o.ticksLeft()) : "";
        if (run.phase() == Phase.ROUTE_SELECTION) {
            ui.right("Выбор маршрута", right, 31, 170, ui.theme.paper);
            String key = me.life() != Life.ALIVE ? ClientNetwork.menuKey()
                    : mc.options.keyUse.getTranslatedKeyMessage().getString() + " по порталу";
            ui.right(key, right, 43, 178, ui.theme.paper);
        } else if (run.phase() == Phase.NODE_CLEARED || !view.message().isEmpty()) {
            String message = view.message().isBlank() ? "Отряд выбирает награды" : ClientNetwork.menuKey() + " · " + view.message();
            ui.right(message, right, 31, 236, ui.theme.highlight);
        } else if (o.bossPhase() > 0) {
            String[] cue = o.title().split(" · ", 2);
            boolean king = o.id().equals(id("king"));
            int cx = ui.width / 2;
            ui.center(cue[0], cx, 13, 240, ui.theme.paper);
            bar(ui, cx - 81, 21, 162, 3, o.bossFraction(), false);
            String status = "Фаза " + o.bossPhase() + (cue.length > 1 ? " · " + cue[1] : "");
            ui.center(status + (timer.isBlank() ? "" : "   " + timer), cx, 32, 262, ui.theme.highlight);
            ui.right(king ? "Одолейте короля" : "Одолейте рыцаря", right, 31, 144, ui.theme.paper);
        } else if (!o.title().isBlank()) {
            var title = ui.wrap(o.title(), 196);
            ui.rightLines(title, right, 31, ui.theme.paper);
            int y = 33 + 11 * title.size();
            String counts = o.goal() > 0 ? o.progress() + " / " + o.goal() : "";
            ui.right(counts + (counts.isBlank() || timer.isBlank() ? "" : "  ·  ") + timer, right, y, 154, ui.theme.paper);
            if (o.id().equals(id("siege")) && o.goal() > 0)
                bar(ui, right - 90, y + 7, 90, 2, o.progress() / (float)o.goal(), true);
        }
    }

    private static void equipment(CitadelUi ui, Member me) {
        var actor = Minecraft.getInstance().player;
        boolean known = actor != null && actor.getUUID().equals(me.id());
        var active = me.combat().weaponId();
        if (active.equals(EMPTY)) return;
        String name = Component.translatableWithFallback("item.lastcitadel." + active.getPath(), active.getPath()).getString();
        ui.label(name, 14, ui.height - 54, 194, ui.theme.paper);
        for (int slot = 0; slot < 2; slot++) {
            int x = 28 + slot * 34, y = ui.height - 33;
            var weapon = known ? BuiltInRegistries.ITEM.getKey(actor.getInventory().getItem(slot).getItem())
                    : slot == 0 ? active : EMPTY;
            if (EMPTY.equals(weapon) || !MOD_ID.equals(weapon.getNamespace())) continue;
            boolean selected = active.equals(weapon) && (!known || actor.getInventory().selected == slot);
            int size = selected ? 24 : 18;
            var art = MenuArt.icon(weapon);
            if (art != null) ui.art(art, x, y, size);
            else ui.image(id("textures/item/" + weapon.getPath() + ".png"), x - size / 2, y - size / 2, size, size);
            ui.center(abilityKey(slot + 2), x, ui.height - 13, 33, selected ? ui.theme.key : ui.theme.paper);
        }
    }

    private static String seconds(int ticks) {
        long tenths = (ticks + 1L) / 2;
        return tenths / 10 + (tenths % 10 == 0 ? "" : "," + tenths % 10) + " с";
    }

    private static void ability(CitadelUi ui, Hero hero, int slot, int ticks, int x) {
        // 15/640 is approximately half of the old 74/1600 icon. Keep the timer off its silhouette.
        ui.art(MenuArt.skill(hero, slot), x, ui.height - 30, 15);
        if (ticks > 0) ui.center(seconds(ticks), x, ui.height - 46, 43, ui.theme.highlight);
        ui.center(abilityKey(slot), x, ui.height - 13, 43, ui.theme.key);
    }

    private static void statusIcon(CitadelUi ui, ResourceLocation effect, int x, int y) {
        var symbol = MenuArt.icon(effect);
        ui.art(symbol == null ? Art.STAR : symbol, x, y, 10);
    }

    private static void effects(CitadelUi ui, CombatSnapshot c, boolean expanded) {
        var list = c.effects();
        String key = DETAILS.getTranslatedKeyMessage().getString();
        int right = ui.width - 14;
        ui.right(key + " · Эффекты", right, ui.height - 13, 142, ui.theme.paper);
        if (!expanded) return;
        int rows = Math.min(16, Math.max(1, list.size()));
        int top = ui.height - 19 - rows * 13;
        if (list.isEmpty()) ui.right("Нет активных эффектов", right, top, 156, ui.theme.paper);
        for (int i = 0; i < list.size(); i++) {
            var id = list.get(i);
            int x = right - 117 - i / rows * 128, y = top + (i % rows) * 13;
            int color = switch (id.getPath()) {
                case "weakness", "curse", "sacrifice" -> UiTheme.DANGER;
                default -> UiTheme.SUCCESS;
            };
            statusIcon(ui, id, x, y);
            ui.label(effect(id), x + 9, y, 108, color);
        }
    }
}
