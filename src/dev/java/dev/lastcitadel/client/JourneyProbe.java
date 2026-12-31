package dev.lastcitadel.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.core.instance.MinecraftPlatform;
import java.util.Comparator;
import java.util.UUID;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

/** -Pprobe=journey on a fresh client with the default G binding, connected to a short FixtureGameplay run. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class JourneyProbe {
    private static int ticks, step, next, due, diamonds, xp;
    private static String label;
    private static UUID run, party;
    private static int lastEntity = -1;
    private JourneyProbe() {}

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if (!"journey".equals(System.getProperty("lastcitadel.probe")) || step < 0) return;
        var mc = Minecraft.getInstance();
        if (mc.player == null || mc.gameMode == null || mc.level == null) return;
        var p = mc.player;
        var v = ClientBridge.current().orElse(null);
        if (++ticks > 3600) {
            LastCitadel.LOG.error("LC_TEST FAIL journey step={} view={} pos={} screen={}", step, v, p.position(), mc.screen);
            finish(mc);
            return;
        }
        if (v == null || ticks < next) return;
        boolean home = mc.level.dimension().equals(Level.OVERWORLD) && mc.gameMode.getPlayerMode() == GameType.SURVIVAL;
        if (ticks % 200 == 0) LastCitadel.LOG.info("LC_TEST wait step={} pos={} screen={} phase={} result={}",
                step, p.position(), mc.screen, v.run().phase(), v.result());
        switch (step) {
            case 0 -> {
                if (!home || !v.party().partyId().equals(NONE) || mc.screen != null || !mc.isWindowActive()) return;
                diamonds = p.getInventory().countItem(Items.DIAMOND);
                xp = p.experienceLevel;
                KeyMapping.click(InputConstants.Type.KEYSYM.getOrCreate(GLFW.GLFW_KEY_G));
            }
            case 1 -> { if (!click(mc, "Войти в цитадель")) return; }
            case 2 -> {
                if (!mc.level.dimension().equals(MinecraftPlatform.DIMENSION) || v.panel() != Panel.PARTY
                        || v.party().partyId().equals(NONE) || mc.gameMode.getPlayerMode() != GameType.ADVENTURE
                        || !p.getInventory().isEmpty() || p.experienceLevel != 0 || !click(mc, "Выбрать класс")) return;
                party = v.party().partyId();
            }
            case 3 -> { if (v.panel() != Panel.CLASS || !click(mc, "Воин · тест")) return; }
            case 4 -> { if (v.panel() != Panel.PARTY || !click(mc, "Я готов")) return; }
            case 5 -> { if (v.run().phase() != Phase.READY || !click(mc, "В лобби")) return; }
            case 6 -> { if (!interact(mc, true)) return; }
            case 7 -> { if (v.panel() != Panel.PORTAL || !click(mc, "Начать")) return; }
            case 8 -> {
                if (v.run().phase() != Phase.ACTIVE_NODE || v.run().current() != 0 || v.run().wallet() != 0
                        || v.run().runId().equals(NONE) || !interact(mc, false)) return;
                run = v.run().runId();
            }
            case 9 -> { if (v.panel() != Panel.EVENT || !click(mc, "Завершить тестовую задачу")) return; }
            case 10, 15 -> {
                if (v.run().phase() != Phase.ROUTE_SELECTION || !v.run().runId().equals(run)
                        || !v.run().route().isEmpty() || !interact(mc, false)) return;
            }
            case 11, 16 -> {
                if (v.panel() != Panel.ROUTE || v.run().route().size() != 3
                        || v.run().route().stream().filter(RouteNode::available).count() != 1
                        || !click(mc, step == 11 ? "Торговец" : "Финальный босс")) return;
            }
            case 12, 17 -> {
                if (v.run().phase() != Phase.ACTIVE_NODE || v.run().current() != (step == 12 ? 1 : 2)
                        || v.run().wallet() != (step == 12 ? 10 : 5) || !v.run().runId().equals(run)
                        || !interact(mc, false)) return;
            }
            case 13 -> {
                if (v.panel() != Panel.SHOP || !click(mc, "Тестовый предмет")) return;
                if (!click(mc, "Купить") || !click(mc, "Подтвердить"))
                    throw new IllegalStateException("Missing buyer confirmation");
            }
            case 14 -> {
                if (v.run().wallet() != 5 || !v.party().players().getFirst().combat().weaponId().equals(id("test_item"))
                        || !click(mc, "Завершить покупки")) return;
            }
            case 18 -> { if (v.panel() != Panel.EVENT || !click(mc, "Засчитать победу")) return; }
            case 19 -> {
                if (v.panel() != Panel.RESULT || v.result() != Result.VICTORY || v.message().isEmpty()
                        || !v.party().partyId().equals(party) || !v.run().runId().equals(NONE)
                        || !v.run().phase().lobby() || v.run().wallet() != 0 || !click(mc, "К группе")) return;
            }
            case 20 -> { if (v.panel() != Panel.PARTY || !click(mc, "В свой мир")) return; }
            case 21 -> {
                if (!home || !v.party().partyId().equals(NONE) || p.getInventory().countItem(Items.DIAMOND) != diamonds
                        || p.experienceLevel != xp || mc.screen != null) return;
                LastCitadel.LOG.info("LC_TEST PASS journey party={} run={} diamonds={} xp={} ticks={}", party, run, diamonds, xp, ticks);
                finish(mc);
                return;
            }
        }
        LastCitadel.LOG.info("LC_TEST journey step={} node={} panel={} phase={} wallet={} result={} pos={}",
                step, v.run().current(), v.panel(), v.run().phase(), v.run().wallet(), v.result(), p.blockPosition());
        step++;
        label = null;
        next = ticks + 8;
    }

    private static boolean click(Minecraft mc, String name) {
        if (mc.screen == null) return false;
        for (var widget : mc.screen.children()) if (widget instanceof AbstractButton button && button.active
                && button.getMessage().getString().equals(name)) {
            if (!shown(mc, name)) return false;
            return mc.screen.mouseClicked(button.getX() + button.getWidth() / 2.0, button.getY() + button.getHeight() / 2.0, 0);
        }
        return false;
    }

    private static boolean interact(Minecraft mc, boolean lobby) {
        if (mc.screen != null) return false;
        var p = mc.player;
        var entity = mc.level.getEntitiesOfClass(Interaction.class, p.getBoundingBox().inflate(64)).stream()
                .filter(hit -> hit.getId() != lastEntity)
                .filter(hit -> !lobby || hit.distanceToSqr(10.5, 81, 17.5) < 0.1)
                .min(Comparator.comparingDouble(p::distanceToSqr)).orElse(null);
        if (entity == null) return false;
        double dx = entity.getX() - p.getX(), dz = entity.getZ() - p.getZ();
        p.setYRot((float) Math.toDegrees(Math.atan2(-dx, dz)));
        p.setXRot(10);
        boolean walk = p.distanceToSqr(entity) > 2.45 * 2.45;
        mc.options.keyUp.setDown(walk);
        if (walk || !shown(mc, "station")) return false;
        mc.gameMode.interact(p, entity, InteractionHand.MAIN_HAND);
        lastEntity = entity.getId();
        return true;
    }

    private static boolean shown(Minecraft mc, String name) {
        if (!name.equals(label)) {
            label = name;
            due = ticks + 10;
            return false;
        }
        if (ticks < due) return false;
        Screenshot.grab(mc.gameDirectory, "journey-" + step + ".png", mc.getMainRenderTarget(), ignored -> {});
        return true;
    }
    private static void finish(Minecraft mc) {
        mc.options.keyUp.setDown(false);
        step = -1;
        mc.stop();
    }
}
