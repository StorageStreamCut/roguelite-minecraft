package dev.lastcitadel.gameplay;

import dev.lastcitadel.LastCitadel;
import java.util.List;
import java.util.UUID;
import net.minecraft.client.Minecraft;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.gameplay.CrownProbe.*;

/** Real short route with distinct clients. Each process can only click its own controls. */
final class CompanyProbe {
    private static final List<String> NAMES = List.of("LCBlade", "LCBow", "LCStaff", "LCWand");
    private static final List<Hero> ROLES = List.of(Hero.WARRIOR, Hero.RANGER, Hero.MAGE, Hero.PRIEST);
    private final Minecraft mc = Minecraft.getInstance();
    private final int size, slot;
    private UUID party, run;
    private int next = 120, diamonds, xp, lastInvite, end, bought, readyAt, lifeAt;
    private boolean entered, confirmed, won, cleared, shop, selected;
    private String award;
    private Life life;

    static CompanyProbe create(String mode) {
        if (!mode.matches("crown-party-[234]")) return null;
        int n = mode.charAt(mode.length()-1) - '0';
        int i = NAMES.indexOf(Minecraft.getInstance().getUser().getName());
        return i >= 0 && i < n ? new CompanyProbe(n, i) : null;
    }

    private CompanyProbe(int size, int slot) { this.size = size; this.slot = slot; }
    Hero role() { return ROLES.get(slot); }

    void tick(View v, int now) {
        if (now < next || v == null) return;
        var p = mc.player;
        var group = v.party();
        var r = v.run();
        var me = group.players().stream().filter(m -> m.id().equals(p.getUUID())).findFirst().orElse(null);
        if (now % 160 == 0) LastCitadel.LOG.info("LC_PARTY {} tick={} panel={} phase={} result={} count={} node={} money={} hp={} pos={}",
                role(), now, v.panel(), r.phase(), v.result(), group.players().size(), r.current(), r.wallet(), p.getHealth(), p.blockPosition());
        if (now > 9000) {
            LastCitadel.LOG.error("LC_PARTY FAIL timeout {} {}",role(),v);
            capture("party-timeout");
            finish();
            return;
        }
        if (!entered) {
            if (mc.level.dimension() != Level.OVERWORLD || !group.partyId().equals(NONE) || !mc.isWindowActive()) return;
            if (mc.screen == null) {
                diamonds = p.getInventory().countItem(Items.DIAMOND);
                xp = p.experienceLevel;
                press(GLFW.GLFW_KEY_G);
            } else if (click("Войти в цитадель")) entered = true;
            next = now + 12;
            return;
        }
        if (v.panel() == Panel.RESULT) {
            release();
            if (end == 0) {
                end = now;
                award = v.message();
                won = v.result() == Result.VICTORY && !award.isEmpty() && r.wallet() == 0
                        && r.runId().equals(NONE) && group.partyId().equals(party);
            }
            if (now - end < 30) return;
            capture("party-result");
            if (click("К группе")) next = now + 12;
            return;
        }
        if (end > 0) {
            if (v.panel() == Panel.PARTY && click("В свой мир")) next = now + 40;
            if (mc.level.dimension() != Level.OVERWORLD || !group.partyId().equals(NONE) || mc.screen != null) return;
            boolean restored = mc.gameMode.getPlayerMode() == GameType.SURVIVAL && p.experienceLevel == xp
                    && p.getInventory().countItem(Items.DIAMOND) == diamonds;
            boolean ok = won && confirmed && restored && cleared && shop && skills() == 3 && phases() == 7;
            LastCitadel.LOG.info("LC_PARTY {} role={} party={} run={} size={} restored={} won={} award={} clear={} shop={} skills={} phases={} tick={}",
                    ok ? "PASS" : "FAIL", role(), party, run, size, restored, won, award, cleared, shop, skills(), phases(), now);
            finish();
            return;
        }
        if (r.phase().lobby()) {
            if (me != null && !group.partyId().equals(NONE)) assemble(v, me, now);
            return;
        }
        if (me == null || !confirmed || group.players().size() != size || !group.partyId().equals(party)) return;
        if (r.runId().equals(NONE)) return;
        if (run == null) {
            run = r.runId();
            LastCitadel.LOG.info("LC_PARTY start {} party={} run={} size={}", role(), party, run, size);
        }
        if (!run.equals(r.runId())) {
            LastCitadel.LOG.error("LC_PARTY FAIL changed identity");
            finish();
            return;
        }
        if (life != me.life()) {
            life = me.life();
            LastCitadel.LOG.info("LC_PARTY {} life={} tick={}",role(),life,now);
            lifeAt = now;
        }
        if (now - lifeAt >= 8) capture("party-" + life);
        if (me.life() != Life.ALIVE) { release(); return; }
        boolean leader = group.leaderId().equals(p.getUUID());
        if (r.phase() == Phase.ACTIVE_NODE && (r.current() == 0 || r.current() == 2)) {
            if (r.current() == 0 && (!r.objective().id().equals(id("clearance")) || r.objective().goal() != 2)) return;
            fight(r, me);
            if (skills() == 3) capture("party-combat");
            return;
        }
        release();
        if (r.phase() == Phase.ROUTE_SELECTION) {
            if (r.current() == 0) cleared = r.wallet() == 20;
            if (!leader) return;
            if (v.panel() == Panel.ROUTE) {
                if (r.route().stream().filter(RouteNode::available).count() != 1) return;
                capture("party-route-" + r.current());
                if (click(r.current() == 0 ? "Торговец" : "Финальный босс")) next = now + 12;
            } else if (station(false)) next = now + 12;
            return;
        }
        if (r.phase() != Phase.ACTIVE_NODE || r.current() != 1) return;
        if (r.wallet() == 20 - Gear.AXE.offer().cost() && group.players().stream()
                .anyMatch(m -> m.name().equals(NAMES.get(0)) && m.combat().weaponId().equals(Gear.AXE.display.id()))) {
            if (!shop) {
                shop = true;
                bought = now;
                LastCitadel.LOG.info("LC_PARTY {} shared balance={} after one axe", role(), r.wallet());
            }
            if (now - bought >= 8) capture("party-axe");
        }
        if (!leader) return;
        if (v.panel() == Panel.SHOP) {
            if (!shop && r.wallet() == 20 && click(Gear.AXE.display.name())) next = now + 12;
            if (shop && now - bought >= 50 && click("Завершить покупки")) next = now + 12;
        } else if (station(false)) next = now + 12;
    }

    private void assemble(View v, Member me, int now) {
        var group = v.party();
        var players = group.players();
        if (players.size() < size) {
            if (slot != 0 && players.size() > 1) return;
            if (v.panel() == Panel.PARTY) {
                if (click("Игроки") || click("Есть приглашение")) next = now + 12;
            } else if (v.panel() == Panel.DIRECTORY) {
                if (slot == 0) {
                    if (now - lastInvite >= 60 && click("Пригласить · " + NAMES.get(players.size()))) {
                        lastInvite = now;
                        next = now + 12;
                    }
                } else if (click("Принять · " + NAMES.get(0))) next = now + 12;
            }
            return;
        }
        if (players.size() != size || !players.getFirst().name().equals(NAMES.get(0))) return;
        if (v.panel() == Panel.DIRECTORY) {
            if (click("К группе")) next = now + 12;
            return;
        }
        // Confirm in seat order. Waiting for the previous ACK avoids concurrent stale revisions.
        for (int i = 0; i < slot; i++) if (!players.get(i).ready()) return;
        if (!me.ready()) {
            if (v.panel() == Panel.CLASS) {
                if (!selected && click(role().title)) {
                    selected = true;
                    next = now + 12;
                } else if (selected && click("Подтвердить")) next = now + 12;
            } else if (v.panel() == Panel.PARTY) {
                if (me.classId().equals(role().key)) {
                    if (click("Я готов")) next = now + 12;
                } else if (click("Выбрать класс") || click("Сменить класс")) {
                    selected = false;
                    next = now + 12;
                }
            }
            return;
        }
        if (v.run().phase() != Phase.READY) return;
        for (int i = 0; i < size; i++) {
            var m = players.get(i);
            if (!m.name().equals(NAMES.get(i)) || !m.classId().equals(ROLES.get(i).key) || !m.ready()) return;
        }
        party = group.partyId();
        confirmed = true;
        // The snapshot is delivered before the next rendered frame. Give the HUD and
        // class cards time to paint the acknowledged state before taking evidence.
        if (readyAt == 0) readyAt = now;
        if (now - readyAt < 10) return;
        if (v.panel() == Panel.PARTY) {
            capture("party-ready");
            if (click("В лобби")) next = now + 12;
        } else if (slot == 0 && v.panel() == Panel.PORTAL) {
            if (click("Начать")) next = now + 12;
        } else if (slot == 0 && station(true)) next = now + 12;
    }
}
