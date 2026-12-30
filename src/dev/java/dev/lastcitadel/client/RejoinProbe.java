package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import java.util.List;
import java.util.UUID;
import java.util.stream.IntStream;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.ConnectScreen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.multiplayer.ServerData;
import net.minecraft.client.multiplayer.resolver.ServerAddress;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.ItemStack;
import static dev.lastcitadel.api.Contract.*;

/** Two real logouts in the same market. Citadel2 goes first, then Citadel1 gives up leadership. */
final class RejoinProbe {
    private final Minecraft mc;
    private final ProbeControls input;
    private ServerData server;
    private TitleScreen title;
    private List<ItemStack> kit;
    private boolean sawAway, sawReturn, checked;
    private int pause, earliest;
    private UUID party, retry;

    RejoinProbe(Minecraft mc, ProbeControls input) {
        this.mc = mc;
        this.input = input;
    }

    boolean reconnecting() {
        if (server == null) return false;
        if (mc.screen != title || mc.player != null) {
            server = null;
            return false;
        }
        if (--pause > 0) return true;
        ConnectScreen.startConnecting(title, mc, ServerAddress.parseString(server.ip), server, false, null);
        server = null;
        return true;
    }

    boolean ready(View view, Member me, int tick, boolean buyer, int balance) {
        var roster = view.party().players();
        if (roster.size() != 2 || view.run().wallet() != balance || view.run().current() != 1) return false;
        if (party == null) party = view.party().partyId();
        if (!party.equals(view.party().partyId())) return false;
        var peer = roster.get(buyer ? 0 : 1);
        boolean leader = view.party().leaderId().equals(me.id());
        if (!peer.connected()) {
            if (!leader || !me.connected()) return false;
            if (!sawAway) LastCitadel.LOG.info("LC_TEST offline={} leader={} wallet={}", peer.name(), me.name(), balance);
            sawAway = true;
            return false;
        }
        if (sawAway && !sawReturn) {
            sawReturn = true;
            earliest = tick + 120;
        }
        if (kit == null) {
            if (view.panel() != Panel.SHOP || leader == buyer || !buyer && !sawReturn) return false;
            if (earliest == 0) earliest = tick + 60;
            if (tick < earliest || mc.getCurrentServer() == null || !"127.0.0.1:25641".equals(mc.getCurrentServer().ip)) return false;
            var inv = mc.player.getInventory();
            if (!me.combat().weaponId().equals(id(buyer ? "battle_axe" : "sword_shield"))
                    || !BuiltInRegistries.ITEM.getKey(mc.player.getMainHandItem().getItem()).equals(me.combat().weaponId())) return false;
            kit = IntStream.range(0, inv.getContainerSize()).mapToObj(i -> inv.getItem(i).copy()).toList();
            server = mc.getCurrentServer();
            title = new TitleScreen();
            pause = 50;
            LastCitadel.LOG.info("LC_TEST leaving={} leader={} run={} wallet={}", me.name(), leader, view.run().runId(), balance);
            input.stop();
            mc.level.disconnect();
            mc.disconnect();
            mc.setScreen(title);
            return false;
        }
        if (view.panel() != Panel.SHOP) {
            if (view.panel() == Panel.NONE && input.interact("Торговец")) input.stop();
            return false;
        }
        var inv = mc.player.getInventory();
        if (kit.size() != inv.getContainerSize() || !mc.player.containerMenu.getCarried().isEmpty()
                || IntStream.range(0, kit.size()).anyMatch(i -> !ItemStack.matches(kit.get(i), inv.getItem(i)))) return false;
        if (!checked && buyer) {
            if (retry == null) {
                var buy = view.intent(Verb.BUY, NONE, id("battle_axe"), 0);
                retry = buy.requestId();
                LastCitadel.LOG.info("LC_TEST buy retry request={}", retry);
                ClientNetwork.send(buy);
                return false;
            }
            if (!input.rejected(retry, Result.NOT_FOUND)) return false;
            LastCitadel.LOG.info("LC_TEST buy retry rejected player={} result={} wallet={}", me.name(), Result.NOT_FOUND, balance);
        }
        if (!checked) LastCitadel.LOG.info("LC_TEST rejoined={} kit={} run={} wallet={}",
                me.name(), me.combat().weaponId(), view.run().runId(), balance);
        checked = true;
        return sawReturn && leader == buyer && tick >= earliest;
    }
}
