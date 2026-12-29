package dev.lastcitadel.fixture;

import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.core.instance.MinecraftPlatform;
import java.util.UUID;
import net.minecraft.client.Minecraft;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import static dev.lastcitadel.api.Contract.*;

/** Loopback smoke using the shipping payloads. Stage the initial inventory from the server console. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class LobbyProbe {
    private static int ticks;
    private static int step;
    private static int next;
    private static UUID party;
    private LobbyProbe() {}

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if (!"return".equals(System.getProperty("lastcitadel.probe")) || step < 0) return;
        var mc = Minecraft.getInstance();
        if (mc.player == null || mc.gameMode == null || mc.level == null) return;
        var p = mc.player;
        var v = ClientBridge.current().orElse(null);
        if (++ticks > 2400) {
            LastCitadel.LOG.error("LC_TEST FAIL return step={} view={} dimension={}", step, v, mc.level.dimension());
            step = -1;
            mc.stop();
            return;
        }
        if (v == null || ticks < next) return;
        boolean original = mc.level.dimension().equals(Level.OVERWORLD)
                && mc.gameMode.getPlayerMode() == GameType.SURVIVAL
                && p.getInventory().countItem(Items.DIAMOND) == 7 && p.experienceLevel == 9;
        switch (step) {
            case 0 -> {
                if (!original || !v.party().partyId().equals(NONE)) return;
                ClientBridge.send(Verb.ENTER, NONE, EMPTY, 0);
            }
            case 1 -> {
                if (v.panel() != Panel.PARTY || v.party().partyId().equals(NONE)
                        || !mc.level.dimension().equals(MinecraftPlatform.DIMENSION)
                        || mc.gameMode.getPlayerMode() != GameType.ADVENTURE || !p.getInventory().isEmpty()
                        || p.experienceLevel != 0) return;
                party = v.party().partyId();
                ClientBridge.send(Verb.ENTER, NONE, EMPTY, 0);
            }
            case 2 -> {
                if (v.result() != Result.WRONG_PHASE || !v.party().partyId().equals(party)) return;
                ClientBridge.send(Verb.EXIT, NONE, EMPTY, 0);
            }
            case 3 -> {
                if (!original || !v.party().partyId().equals(NONE) || v.result() != Result.OK) return;
                LastCitadel.LOG.info("LC_TEST PASS return player={} party={} diamonds=7 xp=9 mode=survival", p.getUUID(), party);
                step = -1;
                mc.stop();
                return;
            }
        }
        LastCitadel.LOG.info("LC_TEST return step={} panel={} phase={} result={}", step, v.panel(), v.run().phase(), v.result());
        step++;
        next = ticks + 20;
    }
}
