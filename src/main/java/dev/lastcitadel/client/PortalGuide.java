package dev.lastcitadel.client;

import dev.lastcitadel.StationFocus;
import dev.lastcitadel.TidePortal;
import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.ClientBridge;
import java.util.Comparator;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Interaction;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderGuiEvent;
import net.neoforged.neoforge.client.event.RenderNameTagEvent;
import net.neoforged.neoforge.common.util.TriState;
import static dev.lastcitadel.api.Contract.*;

/** Non-modal approach cue. The gate and all its effects are rendered by B. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class PortalGuide {
    private static BlockPos gate, aperture;
    private static final GateFlow flow = new GateFlow();
    private static long changed;
    private static float from;
    private static boolean visible;

    private PortalGuide() {}

    @SubscribeEvent public static void name(RenderNameTagEvent event) {
        if (event.getEntity() instanceof Interaction hit
                && (StationFocus.MERCHANT.matches(hit) || StationFocus.ROUTE.matches(hit)))
            event.setCanRender(TriState.FALSE);
    }

    static Interaction nearest(Minecraft mc, StationFocus target, double range) {
        if (mc.level == null || mc.player == null) return null;
        var player = mc.player;
        return mc.level.getEntitiesOfClass(Interaction.class, player.getBoundingBox().inflate(range),
                        hit -> target.matches(hit) && player.distanceToSqr(hit) <= range * range
                                && (target == StationFocus.MERCHANT
                                        ? StationFocus.counterVisible(player, hit) : player.hasLineOfSight(hit)))
                .stream().min(Comparator.comparingDouble(player::distanceToSqr)).orElse(null);
    }

    private static boolean lobby(Minecraft mc, View view) {
        return mc.player != null && mc.level != null && view != null && view.run().phase().lobby()
                && mc.level.dimension().location().equals(TidewatchLobby.DIMENSION)
                && view.run().runId().equals(NONE) && !view.party().partyId().equals(NONE);
    }

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        var mc = Minecraft.getInstance();
        var v = ClientBridge.current().orElse(null);
        if (!lobby(mc, v) || mc.player.isSpectator()) {
            gate = aperture = null;
            flow.reset();
            visible = false;
            from = 0;
            return;
        }
        if (aperture == null) {
            var at = TidewatchLobby.portal().at();
            aperture = new BlockPos(at.x(), at.y(), at.z());
        }
        flow.tick(v.run().phase() == Phase.READY);
        if (mc.player.tickCount % 3 == 0) {
            var direction = TidePortal.centre(aperture).subtract(mc.player.getEyePosition()).normalize();
            boolean facing = mc.player.getLookAngle().dot(direction) >= (gate == null ? .67 : .52);
            gate = facing && TidePortal.visible(mc.player, aperture, gate == null ? 7 : 7.6) ? aperture : null;
        }
    }

    /** Local party feedback only. No extra block, particle entity or interaction surface. */
    public static double flowOffset(BlockPos marker, float partialTick) {
        return marker.equals(aperture) ? flow.offset(partialTick) : 0;
    }

    private static float opacity(long now) {
        float target = visible ? 1f : 0f;
        return from + (target - from) * MenuMotion.ease(now - changed, visible ? 235 : 165);
    }

    @SubscribeEvent public static void render(RenderGuiEvent.Post event) {
        var mc = Minecraft.getInstance();
        var v = ClientBridge.current().orElse(null);
        if (!lobby(mc, v) || mc.options.hideGui) return;
        long now = Util.getMillis();
        boolean show = gate != null && mc.screen == null && mc.getOverlay() == null;
        if (show != visible) {
            from = opacity(now);
            changed = now;
            visible = show;
        }
        float alpha = opacity(now);
        if (alpha < .02f) return;
        var g = event.getGuiGraphics();
        var party = v.party();
        boolean ready = v.run().phase() == Phase.READY;
        boolean leader = mc.player.getUUID().equals(party.leaderId());
        try (var ui = new CitadelUi(g, UiViewport.full(g.guiWidth(), g.guiHeight()), alpha)) {
            MenuSurface.backdrop(ui, MenuSurface.Style.PORTAL, 320, alpha);
            int x = 20 - Math.round(12 * (1 - alpha));
            ui.subheading("У портала", x, 79, 156);
            ui.title("Отряд", x, 104, 168);
            int y = 138;
            for (var member : party.players()) {
                boolean connected = member.connected();
                ui.art(CitadelUi.crest(member.classId()), x + 12, y, 23);
                ui.label(member.name(), x + 31, y - 6, 126, ui.theme.paper);
                ui.label(Words.name(member.classId()), x + 31, y + 6, 71, ui.theme.label);
                ui.right(!connected ? "Нет связи" : member.ready() ? "Готов" : "Не готов", x + 160, y + 6, 56,
                        !connected ? UiTheme.DANGER : member.ready() ? UiTheme.SUCCESS : ui.theme.key);
                y += 34;
            }
            int right = 475 + 20 - x;
            ui.section("Мир", right, 85, 140);
            ui.lines(ui.wrap(Words.name(party.worldId()), 145), right, 106, false, ui.theme.paper);
            ui.section("Сложность", right, 147, 140);
            ui.scaled(Words.difficulty(party.difficulty()), right, 168, 145, ui.theme.paper, 1.4f);
            ui.label(ready ? "Все готовы" : "Сбор отряда", right, 218, 145, ready ? UiTheme.SUCCESS : ui.theme.key);
            String prompt = !ready ? ClientNetwork.menuKey() + "   Класс и готовность"
                    : !leader ? "Ждём старта от лидера"
                    : gate == null || !TidePortal.near(mc.player, gate) ? "Подойдите ближе"
                    : !TidePortal.aimed(mc.player, gate, null) ? "Наведите на проём"
                    : "ПКМ по порталу";
            ui.lines(ui.wrap(prompt, 145), right, 237, false, ui.theme.paper);
        }
    }
}
