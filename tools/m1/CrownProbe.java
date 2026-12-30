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
    private static final String MODE=System.getProperty("lastcitadel.probe","");
    private static final CompanyProbe COMPANY = CompanyProbe.create(MODE);
    private static final Hero HERO=switch (MODE) {
        case "crown" -> Hero.WARRIOR;
        case "crown-ranger", "crown-vow" -> Hero.RANGER;
        case "crown-mage" -> Hero.MAGE;
        case "crown-priest" -> Hero.PRIEST;
        default -> COMPANY == null ? null : COMPANY.role();
    };
    private static final boolean VOW = MODE.equals("crown-vow");
    private enum Visit { LEAVE, WALK, SELECT, VERIFY, RETURN, DONE }
    private static Visit board = Visit.LEAVE, tailor = Visit.LEAVE;
    private static Gear purchase;
    private static int step, tick, after, diamonds, level, phases, skills, lastCast, lastAttack;
    private static int kingShot, resultAt, switchAt, pauseAt, homeAt;
    private static boolean failed;
    private static UUID party, run;
    private static final Set<String> captures = new HashSet<>();
    private static final Minecraft mc = Minecraft.getInstance();
    static int skills() { return skills; }
    static int phases() { return phases; }

    @SubscribeEvent public static void onTick(ClientTickEvent.Post event) {
        if (HERO==null || step < 0
                || mc.getCurrentServer() == null || !"127.0.0.1:25641".equals(mc.getCurrentServer().ip)
                || mc.level == null || mc.gameMode == null || mc.player == null) return;
        var p = mc.player;
        var v = ClientBridge.current().orElse(null);
        if (++tick==1) {
            purchase=switch (HERO) {
                case WARRIOR -> Gear.AXE;
                case RANGER -> Gear.SWIFT;
                case MAGE -> Gear.FROST;
                case PRIEST -> Gear.HOLY;
            };
            after=135;
        }
        if (COMPANY != null) {
            COMPANY.tick(v, tick);
            return;
        }
        if (tick < after) return;
        if (tick > 4800) {
            LastCitadel.LOG.error("LC_CROWN FAIL step={} pos={} screen={} view={}", step, p.position(), mc.screen, v);
            capture("fail");
            finish();
            return;
        }
        if (v == null) return;
        if (v.panel()==Panel.RESULT && (v.result()==Result.DEFEAT || v.result()==Result.VICTORY)) {
            release();
            if (resultAt==0) resultAt=tick;
            if (tick-resultAt<10) return;
            if (v.result()==Result.DEFEAT && step<19) {
                if (!click("К группе")) return;
                LastCitadel.LOG.error("LC_CROWN FAIL defeated role={} step={} phases={} skills={}",HERO,step,phases,skills);
                failed=true;
                step=19;
                after=tick+10;
                return;
            }
        }
        var r = v.run();
        var me = v.party().players().stream().filter(m -> m.id().equals(p.getUUID())).findFirst().orElse(null);
        boolean home = mc.level.dimension().equals(Level.OVERWORLD) && mc.gameMode.getPlayerMode() == GameType.SURVIVAL;
        if (tick % 120 == 0) LastCitadel.LOG.info("LC_CROWN wait={} pos={} panel={} phase={} hp={} result={} goal={}",
                step,p.blockPosition(),v.panel(),r.phase(),p.getHealth(),v.result(),r.objective());
        if (VOW && step == 2 && board != Visit.DONE) {
            board = visit(board, v, true);
            return;
        }
        if (VOW && step == 19 && !failed && tailor != Visit.DONE) {
            tailor = visit(tailor, v, false);
            return;
        }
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
            case 3 -> { if (v.panel()!=Panel.CLASS || v.options().size()!=4 || !click(HERO.title)) return; }
            case 4 -> { if (!click("Подтвердить")) return; }
            case 5 -> { if (v.panel()!=Panel.PARTY || me==null || !me.classId().equals(HERO.key) || !click("Я готов")) return; }
            case 6 -> { if (r.phase()!=Phase.READY || !click("В лобби")) return; }
            case 7 -> { if (!station(true)) return; }
            case 8 -> { if (v.panel()!=Panel.PORTAL || !click("Начать")) return; }
            case 9 -> {
                if (r.phase()!=Phase.ACTIVE_NODE || r.current()!=0 || r.wallet()!=0 || NONE.equals(r.runId())
                        || !r.objective().id().equals(id("clearance")) || r.objective().goal()!=2
                        || me==null) return;
                if (pauseAt==0) {
                    if (mc.screen!=null) return;
                    mc.setScreen(new net.minecraft.client.gui.screens.PauseScreen(true));
                    press(GLFW.GLFW_KEY_Z);
                    press(GLFW.GLFW_KEY_X);
                    pauseAt=tick;
                    return;
                }
                if (pauseAt>0) {
                    if (tick-pauseAt<8) return;
                    if (!(mc.screen instanceof net.minecraft.client.gui.screens.PauseScreen)) return;
                    mc.screen.onClose();
                    pauseAt=-1;
                    press(GLFW.GLFW_KEY_E);
                    press(GLFW.GLFW_KEY_7);
                    after=tick+8;
                    return;
                }
                if (mc.screen!=null || me.combat().firstCooldown()!=0 || me.combat().secondCooldown()!=0
                        || switchAt==0 && p.getInventory().selected!=0) return;
                if (HERO==Hero.RANGER && switchAt==0 && me.combat().weaponId().equals(id("short_bow"))) {
                    press(GLFW.GLFW_KEY_V);
                    switchAt=tick;
                    return;
                }
                if (HERO==Hero.RANGER && switchAt>0) {
                    if (tick-switchAt<7 || !me.combat().weaponId().equals(id("dagger"))) return;
                    capture("dagger");
                    press(GLFW.GLFW_KEY_R);
                    switchAt=-1;
                    return;
                }
                if (!me.combat().weaponId().equals(HERO.definition.starter().getFirst())) return;
                run = r.runId();
            }
            case 10, 16 -> {
                if (!r.runId().equals(run)) return;
                if (step==10 && r.phase()==Phase.ACTIVE_NODE) { fight(r,me); return; }
                release();
                if (r.phase()!=Phase.ROUTE_SELECTION || r.wallet()!=(step==10 ? 20 : 20-purchase.offer().cost())
                        || !r.route().isEmpty() || !station(false)) return;
            }
            case 11, 17 -> {
                if (v.panel()!=Panel.ROUTE || r.route().size()!=3 || r.route().stream().filter(RouteNode::available).count()!=1
                        || !click(step==11 ? "Торговец" : "Финальный босс")) return;
            }
            case 12 -> { if (r.phase()!=Phase.ACTIVE_NODE || r.current()!=1 || !station(false)) return; }
            case 13 -> { if (v.panel()!=Panel.SHOP || r.wallet()!=20 || !click(purchase.display.name())) return; }
            case 14 -> { if (r.wallet()!=20-purchase.offer().cost() || !me.combat().weaponId().equals(purchase.display.id())) return; }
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
                if (homeAt==0) homeAt=tick;
                if (tick-homeAt<24) return;
                capture("home");
                LastCitadel.LOG.info("LC_CROWN {} role={} party={} run={} diamonds={} xp={} ticks={} skills={} phases={}",
                        failed ? "restored" : "PASS",HERO,party,run,diamonds,level,tick,skills,phases);
                finish();
                return;
            }
        }
        LastCitadel.LOG.info("LC_CROWN step={} tick={} panel={} pos={} hp={} wallet={} result={}",
                step,tick,v.panel(),p.blockPosition(),p.getHealth(),r.wallet(),v.result());
        step++;
        after=tick+10;
    }

    static void press(int key) { KeyMapping.click(InputConstants.Type.KEYSYM.getOrCreate(key)); }

    static void capture(String label) {
        if (captures.add(label)) Screenshot.grab(mc.gameDirectory, "crown-"+label+".png", mc.getMainRenderTarget(), ignored -> {});
    }

    static boolean click(String name) {
        if (mc.screen==null) return false;
        for (var widget : mc.screen.children()) if (widget instanceof AbstractButton button && button.active
                && button.getMessage().getString().equals(name)) {
            capture("step-"+step);
            return mc.screen.mouseClicked(button.getX()+button.getWidth()/2.,button.getY()+button.getHeight()/2.,0);
        }
        return false;
    }

    /** Optional fresh-profile check. Read the actual server choices, then click their rendered buttons. */
    private static Visit visit(Visit state, View view, boolean beforeRun) {
        Panel panel = beforeRun ? Panel.CHALLENGES : Panel.TAILOR;
        var key = beforeRun ? id("no_deaths") : Regalia.DAWN.id();
        var option = view.options().stream().filter(o -> o.id().equals(key)).findFirst().orElse(null);
        var clear = view.options().stream().filter(o -> o.id().equals(EMPTY)).findFirst().orElse(null);
        switch (state) {
            case LEAVE -> {
                if (view.panel() != Panel.PARTY || !click("В лобби")) return state;
            }
            case WALK -> {
                if (mc.screen != null || view.panel() != Panel.NONE) return state;
                String label = beforeRun ? "[Доска испытаний]" : "[Портной]";
                var p = mc.player;
                var text = mc.level.getEntitiesOfClass(net.minecraft.world.entity.Display.TextDisplay.class,
                        p.getBoundingBox().inflate(48)).stream().filter(t -> t.textRenderState() != null
                        && label.equals(t.textRenderState().text().getString())).findFirst().orElse(null);
                if (text == null) return state;
                var hit = mc.level.getEntitiesOfClass(Interaction.class, text.getBoundingBox().inflate(.4,2,.4))
                        .stream().min(Comparator.comparingDouble(text::distanceToSqr)).orElse(null);
                if (hit == null) return state;
                boolean walk = p.distanceToSqr(hit) > 5.76 || !p.hasLineOfSight(hit);
                aim((walk ? waypoint(hit.blockPosition()) : hit.position()).add(0,1.25,0));
                mc.options.keyUp.setDown(walk);
                if (walk) return state;
                mc.gameMode.interact(p, hit, InteractionHand.MAIN_HAND);
            }
            case SELECT -> {
                if (view.panel() != panel || option == null || !option.enabled() || clear == null
                        || clear.enabled() || !click(option.name())) return state;
            }
            case VERIFY -> {
                if (view.panel() != panel || view.result() != Result.OK || option == null || option.enabled()
                        || clear == null || !clear.enabled()) return state;
                capture("selected-" + panel);
                if (!click("Закрыть")) return state;
            }
            case RETURN -> {
                if (view.panel() != Panel.NONE || mc.screen != null) return state;
                press(GLFW.GLFW_KEY_G);
            }
            case DONE -> { return state; }
        }
        LastCitadel.LOG.info("LC_CROWN station={} action={} option={}", panel, state, key);
        after = tick + 15;
        return Visit.values()[state.ordinal() + 1];
    }

    static boolean station(boolean lobby) {
        if (mc.screen!=null) return false;
        var p=mc.player;
        var hit=mc.level.getEntitiesOfClass(Interaction.class,p.getBoundingBox().inflate(40)).stream()
                .filter(e -> !lobby || e.distanceToSqr(20.5,81,4.5)<.1)
                .min(Comparator.comparingDouble(p::distanceToSqr)).orElse(null);
        if (hit==null) return false;
        boolean walk=p.distanceToSqr(hit)>6.25;
        aim((lobby && walk ? waypoint(hit.blockPosition()) : hit.position()).add(0,1,0));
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
    // A missing target means the next room is beyond the client's entity tracking range.
    // In that case take one step towards the furthest reachable part of the loaded floor.
    private static Vec3 waypoint(BlockPos goal) {
        var start=mc.player.blockPosition();
        var queue=new ArrayDeque<BlockPos>();
        var via=new HashMap<BlockPos,BlockPos>();
        BlockPos destination=start;
        queue.add(start);
        via.put(start,start);
        while (!queue.isEmpty() && via.size()<3000) {
            var at=queue.remove();
            destination=at;
            if (at.equals(goal)) break;
            for (var direction : Direction.Plane.HORIZONTAL) {
                var cell=at.relative(direction);
                if (via.containsKey(cell) || !mc.level.hasChunkAt(cell) || mc.level.isEmptyBlock(cell.below())
                        || !mc.level.getBlockState(cell).getCollisionShape(mc.level,cell).isEmpty()
                        || !mc.level.getBlockState(cell.above()).getCollisionShape(mc.level,cell.above()).isEmpty()) continue;
                via.put(cell,at);
                queue.add(cell);
            }
        }
        if (goal!=null && !destination.equals(goal)) return Vec3.atBottomCenterOf(goal);
        while (!via.get(destination).equals(start)) destination=via.get(destination);
        return Vec3.atBottomCenterOf(destination);
    }

    static void fight(RunSnapshot r, Member me) {
        if (mc.screen!=null || me==null) { release(); return; }
        var p=mc.player;
        var stat=me.combat();
        if (stat.firstCooldown()>0) skills|=1;
        if (stat.secondCooldown()>0) skills|=2;
        int phase=r.objective().bossPhase();
        if (phase>0 && (phases & (1<<(phase-1)))==0) {
            LastCitadel.LOG.info("LC_CROWN king phase={} tick={} hp={}",phase,tick,p.getHealth());
            phases|=1<<(phase-1);
            kingShot=tick+6;
        }
        var enemies=mc.level.getEntitiesOfClass(Revenant.class,p.getBoundingBox().inflate(75),Revenant::isAlive);
        var mob=enemies.stream().min(Comparator.comparingDouble(p::distanceToSqr)).orElse(null);
        // A shield faces one direction. Keep it towards the wind-up of the King's sweep
        // instead of turning to the nearest soldier in the middle of a combo.
        if (HERO == Hero.WARRIOR && phase == 2) {
            mob = enemies.stream().filter(e -> e.kind() == Bestiary.Kind.KING && e.windingUp()
                    && p.distanceToSqr(e) < 25 && p.hasLineOfSight(e)).findFirst().orElse(mob);
        }
        if (mob==null) {
            release();
            if (COMPANY!=null && mc.level.hasChunkAt(p.blockPosition())) {
                var next=waypoint(null);
                if (!BlockPos.containing(next).equals(p.blockPosition())) {
                    aim(next.add(0,1.5,0));
                    mc.options.keyUp.setDown(true);
                    if (tick%40==0) LastCitadel.LOG.info("LC_PARTY {} approach from={}",HERO,p.blockPosition());
                }
            }
            return;
        }
        double dist=p.distanceTo(mob);
        boolean visible=p.hasLineOfSight(mob);
        aim(visible ? mob.position().add(0,1.35,0) : waypoint(mob.blockPosition()).add(0,1.5,0));
        if (kingShot!=0 && tick>=kingShot && phase>0 && visible && dist<14) {
            capture("king-"+phase);
            kingShot=0;
        }
        if (HERO!=Hero.WARRIOR) {
            boolean firing=visible && dist<15;
            mc.options.keyUp.setDown(!visible || dist>8);
            mc.options.keyDown.setDown(visible && dist<4 && !p.horizontalCollision);
            mc.options.keyLeft.setDown(firing && (dist<7 || mob.windingUp() || phase==3));
            mc.options.keyUse.setDown(firing);
            if (firing && tick-lastCast>14) {
                if (stat.firstCooldown()==0 && (HERO!=Hero.PRIEST || dist<7.8)) {
                    press(GLFW.GLFW_KEY_Z);
                    lastCast=tick;
                } else if (stat.secondCooldown()==0 && (dist<5 || (skills&2)==0 || HERO==Hero.PRIEST)) {
                    press(GLFW.GLFW_KEY_X);
                    lastCast=tick;
                }
            }
            if (firing && skills==3) capture("combat-"+step);
            if (tick%80==0) LastCitadel.LOG.info("LC_CROWN target={} hp={} visible={} firing={} use={} cd={}/{}",
                    mob.kind(),mob.getHealth(),visible,firing,p.isUsingItem(),stat.firstCooldown(),stat.secondCooldown());
            return;
        }
        mc.options.keyUp.setDown(!visible || dist>2.25);
        boolean block=visible && mob.windingUp() && (phase!=3 || mob.kind()!=Bestiary.Kind.KING);
        mc.options.keyUse.setDown(block);
        mc.options.keyLeft.setDown(phase == 2 && !block && dist < 3.5
                || phase == 3 && r.objective().ticksLeft() > 0);
        if (tick%80==0) LastCitadel.LOG.info("LC_CROWN target={} hp={} pos={} visible={} cd={}/{}",
                mob.kind(),mob.getHealth(),mob.blockPosition(),visible,stat.firstCooldown(),stat.secondCooldown());
        // Open with a guard and close the distance by charging. In a party the ranged
        // players can finish an archer before a walking warrior gets into melee range.
        if (COMPANY!=null && visible && tick-lastCast>14 && skills!=3) {
            if ((skills&2)==0 && stat.secondCooldown()==0) {
                press(GLFW.GLFW_KEY_X);
                lastCast=tick;
            } else if ((skills&1)==0 && stat.firstCooldown()==0) {
                press(GLFW.GLFW_KEY_Z);
                lastCast=tick;
            }
        }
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

    static void release() {
        mc.options.keyUp.setDown(false);
        mc.options.keyUse.setDown(false);
        mc.options.keyDown.setDown(false);
        mc.options.keyLeft.setDown(false);
    }
    static void finish() {
        release();
        step=-1;
        mc.stop();
    }
}
