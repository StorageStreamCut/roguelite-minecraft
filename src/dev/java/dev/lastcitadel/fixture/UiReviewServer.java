package dev.lastcitadel.fixture;

import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ServerBridge;
import java.util.UUID;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import static dev.lastcitadel.api.Contract.*;

/**
 * Local art review only. Use with a fresh 127.0.0.1:25641 dev world, -Pfixture=false and ui-review or ui-event.
 * Start with 36 test coins and fast-forward encounters. The server still deals the real offers,
 * generates the route and validates every click. End without unlocking a victory reward.
 */
@EventBusSubscriber(modid = MOD_ID)
public final class UiReviewServer {
    private static UUID run = NONE;
    private static int node = -1, age;

    @SubscribeEvent public static void tick(ServerTickEvent.Post event) {
        var probe = System.getProperty("lastcitadel.probe", "");
        if (!probe.equals("ui-review") && !probe.equals("ui-event")) return;
        var server = event.getServer();
        if (!"127.0.0.1".equals(server.getLocalIp()) || server.getPort() != 25641) return;
        var player = server.getPlayerList().getPlayerByName("CitadelA");
        if (player == null) return;
        var ctx = ServerBridge.current(player).orElse(null);
        if (ctx == null || !ctx.active() || !ctx.leaderId().equals(player.getUUID())) return;
        if (!ctx.runId().equals(run) || node != ctx.nodeId()) {
            run = ctx.runId();
            node = ctx.nodeId();
            age = 0;
            if (ctx.stage() == 1) ctx.wallet().credit(run, 36);
            LastCitadel.LOG.info("LC_UI stage={} type={} run={} wallet={}", ctx.stage(), ctx.type(), run, ctx.wallet().balance());
        }
        age++;
        // The real handler, not this timer, must close the event after the player's decision.
        if (ctx.type() == NodeType.EVENT || ctx.type() == NodeType.MERCHANT || ctx.type().chest()) return;
        if (ctx.type() == NodeType.FINAL_BOSS) {
            if (age >= 210) ctx.fail("Конец съёмки A-R02");
        } else if (age >= (ctx.stage() == 1 ? 190 : 60)) ctx.complete();
    }

    private UiReviewServer() {}
}
