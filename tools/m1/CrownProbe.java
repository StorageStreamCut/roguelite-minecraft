package dev.lastcitadel.gameplay;

import com.mojang.blaze3d.platform.InputConstants;
import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import java.util.*;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

/** Dev copy only. Exercise the installed screens, vanilla movement, attacks and server-owned run. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class CrownProbe {
    private static int step, tick, after, diamonds, level, phases, skills, lastCast, lastAttack;
    private static UUID party, run;
    private static final Set<String> captures = new HashSet<>();
    private static final Minecraft mc = Minecraft.getInstance();

    @SubscribeEvent public static void onTick(ClientTickEvent.Post event) {
        if (!"crown".equals(System.getProperty("lastcitadel.probe")) || step < 0
                || mc.getCurrentServer() == null || !"127.0.0.1:25641".equals(mc.getCurrentServer().ip)
                || mc.level == null || mc.gameMode == null || mc.player == null) return;
        var p = mc.player;
        var v = ClientBridge.current().orElse(null);
        if (++tick < after) return;
        if (tick > 4800 || v != null && v.result() == Result.DEFEAT) {
            LastCitadel.LOG.error("LC_CROWN FAIL step={} pos={} screen={} view={}", step, p.position(), mc.screen, v);
            capture("fail");
            finish();
            return;
        }
        if (v == null) return;
        var r = v.run();
        var me = v.party().players().stream().filter(m -> m.id().equals(p.getUUID())).findFirst().orElse(null);
        boolean home = mc.level.dimension().equals(Level.OVERWORLD) && mc.gameMode.getPlayerMode() == GameType.SURVIVAL;
        if (tick % 120 == 0) LastCitadel.LOG.info("LC_CROWN wait={} pos={} panel={} phase={} hp={} result={} goal={}",
                step,p.blockPosition(),v.panel(),r.phase(),p.getHealth(),v.result(),r.objective());
        switch (step) {
            case 0 -> {
                if (!home || !NONE.equals(v.party().partyId()) || mc.screen != null || !mc.isWindowActive()) return;
                diamonds = p.getInventory().countItem(Items.DIAMOND);
                level = p.experienceLevel;
                if (diamonds!=7 || level!=9) return;
                press(GLFW.GLFW_KEY_G);
            }
            case 1 -> { if (!click("Войти в цитадель")) return; }
            case 2 -> {
                if (v.panel()!=Panel.PARTY || me==null || !p.getInventory().isEmpty() || p.experienceLevel!=0
                        || !click("Выбрать класс")) return;
                party = v.party().partyId();
            }
            case 3 -> { if (v.panel()!=Panel.CLASS || v.options().size()!=4 || !click("Воин")) return; }
            case 4 -> { if (!click("Подтвердить")) return; }
            case 5 -> { if (v.panel()!=Panel.PARTY || me==null || !me.classId().equals(Hero.WARRIOR.key) || !click("Я готов")) return; }
            case 6 -> { if (r.phase()!=Phase.READY || !click("В лобби")) return; }
            case 7 -> { if (!station(true)) return; }
            case 8 -> { if (v.panel()!=Panel.PORTAL || !click("Начать")) return; }
            case 9 -> {
                if (r.phase()!=Phase.ACTIVE_NODE || r.current()!=0 || r.wallet()!=0 || NONE.equals(r.runId())
                        || !r.objective().id().equals(id("clearance")) || r.objective().goal()!=2
                        || me==null || !me.combat().weaponId().equals(id("sword_shield"))) return;
                run = r.runId();
            }
            case 10, 16 -> {
                if (!r.runId().equals(run)) return;
                if (step==10 && r.phase()==Phase.ACTIVE_NODE) { fight(r,me); return; }
                release();
                if (r.phase()!=Phase.ROUTE_SELECTION || r.wallet()!=(step==10 ? 20 : 10)
                        || !r.route().isEmpty() || !station(false)) return;
            }
            case 11, 17 -> {
                if (v.panel()!=Panel.ROUTE || r.route().size()!=3 || r.route().stream().filter(RouteNode::available).count()!=1
                        || !click(step==11 ? "Торговец" : "Финальный босс")) return;
            }
            case 12 -> { if (r.phase()!=Phase.ACTIVE_NODE || r.current()!=1 || !station(false)) return; }
            case 13 -> { if (v.panel()!=Panel.SHOP || r.wallet()!=20 || !click("Боевой топор")) return; }
            case 14 -> { if (r.wallet()!=10 || !me.combat().weaponId().equals(id("battle_axe"))) return; }
            case 15 -> { if (!click("Завершить покупки")) return; }
            case 18 -> {
                if (r.phase()==Phase.ACTIVE_NODE && r.current()==2 && r.runId().equals(run)) {
                    fight(r,me);
                    return;
                }
                release();
                if (v.panel()!=Panel.RESULT || v.result()!=Result.VICTORY || v.message().isEmpty()
                        || !party.equals(v.party().partyId()) || !NONE.equals(r.runId()) || !r.phase().lobby()
                        || r.wallet()!=0 || phases!=7 || skills!=3 || !click("К группе")) return;
                LastCitadel.LOG.info("LC_CROWN victory {}",v.message());
            }
            case 19 -> { if (v.panel()!=Panel.PARTY || !click("В свой мир")) return; }
            case 20 -> {
                if (!home || !NONE.equals(v.party().partyId()) || mc.screen!=null
                        || p.getInventory().countItem(Items.DIAMOND)!=diamonds || p.experienceLevel!=level) return;
                LastCitadel.LOG.info("LC_CROWN PASS party={} run={} diamonds={} xp={} ticks={}",party,run,diamonds,level,tick);
                finish();
                return;
            }
        }
        LastCitadel.LOG.info("LC_CROWN step={} tick={} panel={} pos={} hp={} wallet={} result={}",
                step,tick,v.panel(),p.blockPosition(),p.getHealth(),r.wallet(),v.result());
        step++;
        after=tick+10;
    }

    private static void press(int key) { KeyMapping.click(InputConstants.Type.KEYSYM.getOrCreate(key)); }

    private static void capture(String label) {
        if (captures.add(label)) Screenshot.grab(mc.gameDirectory, "crown-"+label+".png", mc.getMainRenderTarget(), ignored -> {});
    }

    private static boolean click(String name) {
        if (mc.screen==null) return false;
        for (var widget : mc.screen.children()) if (widget instanceof AbstractButton button && button.active
                && button.getMessage().getString().equals(name)) {
            capture("step-"+step);
            return mc.screen.mouseClicked(button.getX()+button.getWidth()/2.,button.getY()+button.getHeight()/2.,0);
        }
        return false;
    }

    private static boolean station(boolean lobby) {
        if (mc.screen!=null) return false;
        var p=mc.player;
        var hit=mc.level.getEntitiesOfClass(Interaction.class,p.getBoundingBox().inflate(40)).stream()
                .filter(e -> !lobby || e.distanceToSqr(20.5,81,4.5)<.1)
                .min(Comparator.comparingDouble(p::distanceToSqr)).orElse(null);
        if (hit==null) return false;
        aim(hit.position().add(0,1,0));
        boolean walk=p.distanceToSqr(hit)>6.25;
        mc.options.keyUp.setDown(walk);
        if (walk || !p.hasLineOfSight(hit)) return false;
        capture("station-"+step);
        mc.gameMode.interact(p,hit,InteractionHand.MAIN_HAND);
        return true;
    }

    private static void aim(Vec3 target) {
        var p=mc.player;
        var d=target.subtract(p.getEyePosition());
        p.setYRot((float)Math.toDegrees(Math.atan2(-d.x,d.z)));
        p.setXRot((float)-Math.toDegrees(Math.atan2(d.y,d.horizontalDistance())));
    }

    // Only the client-visible flat floor is searched. Do not query the server for its plan or move the player directly.
    private static Vec3 waypoint(BlockPos goal) {
        var start=mc.player.blockPosition();
        var queue=new ArrayDeque<BlockPos>();
        var via=new HashMap<BlockPos,BlockPos>();
        queue.add(start);
        via.put(start,start);
        while (!queue.isEmpty() && via.size()<3000) {
            var at=queue.remove();
            if (at.equals(goal)) {
                while (!via.get(at).equals(start)) at=via.get(at);
                return Vec3.atBottomCenterOf(at);
            }
            for (var direction : Direction.Plane.HORIZONTAL) {
                var cell=at.relative(direction);
                if (via.containsKey(cell) || !mc.level.hasChunkAt(cell) || mc.level.isEmptyBlock(cell.below())
                        || !mc.level.getBlockState(cell).getCollisionShape(mc.level,cell).isEmpty()
                        || !mc.level.getBlockState(cell.above()).getCollisionShape(mc.level,cell.above()).isEmpty()) continue;
                via.put(cell,at);
                queue.add(cell);
            }
        }
        return Vec3.atBottomCenterOf(goal);
    }

    private static void fight(RunSnapshot r, Member me) {
        if (mc.screen!=null || me==null) { release(); return; }
        var p=mc.player;
        var stat=me.combat();
        if (stat.firstCooldown()>0) skills|=1;
        if (stat.secondCooldown()>0) skills|=2;
        int phase=r.objective().bossPhase();
        if (phase>0 && (phases & (1<<(phase-1)))==0) {
            LastCitadel.LOG.info("LC_CROWN king phase={} tick={} hp={}",phase,tick,p.getHealth());
            phases|=1<<(phase-1);
            capture("king-"+phase);
        }
        var mob=mc.level.getEntitiesOfClass(Revenant.class,p.getBoundingBox().inflate(75)).stream()
                .filter(Revenant::isAlive).min(Comparator.comparingDouble(p::distanceToSqr)).orElse(null);
        if (mob==null) { release(); return; }
        double dist=p.distanceTo(mob);
        boolean visible=p.hasLineOfSight(mob);
        aim(visible ? mob.position().add(0,1.35,0) : waypoint(mob.blockPosition()).add(0,1.5,0));
        mc.options.keyUp.setDown(!visible || dist>2.25);
        boolean block=visible && mob.windingUp() && (phase!=3 || mob.kind()!=Bestiary.Kind.KING);
        mc.options.keyUse.setDown(block);
        mc.options.keyLeft.setDown(phase==3 && r.objective().ticksLeft()>0);
        if (tick%80==0) LastCitadel.LOG.info("LC_CROWN target={} hp={} pos={} visible={} cd={}/{}",
                mob.kind(),mob.getHealth(),mob.blockPosition(),visible,stat.firstCooldown(),stat.secondCooldown());
        if (!visible) return;
        if (tick-lastCast>14) {
            if (dist<5 && stat.firstCooldown()==0) { press(GLFW.GLFW_KEY_Z); lastCast=tick; }
            else if (dist<6 && stat.secondCooldown()==0) { press(GLFW.GLFW_KEY_X); lastCast=tick; }
        }
        if (!block && !p.isUsingItem() && dist<2.85 && p.getAttackStrengthScale(.5f)>=.98 && tick-lastAttack>=10) {
            capture("combat-"+step);
            mc.gameMode.attack(p,mob);
            p.swing(InteractionHand.MAIN_HAND);
            lastAttack=tick;
        }
    }

    private static void release() {
        mc.options.keyUp.setDown(false);
        mc.options.keyUse.setDown(false);
        mc.options.keyLeft.setDown(false);
    }
    private static void finish() {
        release();
        step=-1;
        mc.stop();
    }
}
