package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Court;
import net.minecraft.world.entity.Interaction;
import dev.lastcitadel.client.classselect.ClassScreen;
import java.util.Set;
import net.minecraft.client.KeyMapping;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.client.event.ClientChatReceivedEvent;
import java.util.stream.Collectors;
import net.minecraft.client.CameraType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.world.level.Level;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

/** Dev only. Use the actual labels, Interaction entities and screens in a fresh loopback world. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class StationsProbe {
    private record Stop(String label, Panel panel) {}
    private static final Stop[] ROUTE = {
            new Stop("Казармы · класс", Panel.CLASS), new Stop("Оружейная", Panel.ARMORY),
            new Stop("Тренировочный двор", Panel.TRAINING), new Stop("Таверна", Panel.TAVERN),
            new Stop("Хранитель реликвий", Panel.RELICS), new Stop("Портной", Panel.TAILOR),
            new Stop("Доска испытаний", Panel.CHALLENGES), new Stop("Начать забег", Panel.PORTAL)
    };
    private enum Step {
        HOME, ENTER, GROUP, PATROL, FRONT, PHOTO, WALK, INSPECT, REMOVE, EQUIP, CHECK, CLOSE, FACE, TALK, PORTRAIT, CIRCLET, APPROACH, AIM, FIRE, SCORE, EXIT, RETURN, DONE
    }
    private static final String MODE = System.getProperty("lastcitadel.probe", "");
    private static final boolean REWEAR = MODE.equals("stations-worn");
    private static final boolean PATROL = MODE.equals("stations-patrol");
    private static final boolean PEOPLE = MODE.equals("stations-court") || PATROL;
    private static final String[] GUIDES = {"guard_e", "guard_w", "herald"};
    private BlockPos court;
    private int guide, lineAt;
    private static final boolean YARD = MODE.equals("stations-yard") || PEOPLE;
    private String resident;
    private static StationsProbe probe;
    private BlockPos middle;
    private int shot, answers;
    private String score;
    private final Minecraft mc = Minecraft.getInstance();
    private final ProbeControls input = new ProbeControls(mc);
    private final CameraType camera = mc.options.getCameraType();
    private Step step = Step.HOME;
    private int index, ticks, started, next = 100;

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if (!MODE.equals("stations") && !REWEAR && !YARD) return;
        var mc = Minecraft.getInstance();
        if (mc.getCurrentServer() == null || !"127.0.0.1:25641".equals(mc.getCurrentServer().ip)) return;
        if (mc.player == null || mc.level == null || mc.gameMode == null) return;
        if (probe == null) probe = new StationsProbe();
        probe.advance(ClientBridge.current().orElse(null));
    }

    @SubscribeEvent public static void onMessage(ClientChatReceivedEvent.System event) {
        if (probe == null || probe.step != Step.SCORE || !event.isOverlay()) return;
        String text = event.getMessage().getString();
        if (text.endsWith("/3")) {
            probe.answers++;
            probe.score = text;
        }
    }

    private void go(Step to) {
        step = to;
        started = ticks;
        next = ticks + 15;
    }

    private void advance(View view) {
        if (step == Step.DONE || ++ticks < next) return;
        if (ticks - started > 600) {
            LastCitadel.LOG.error("LC_STATIONS FAIL index={} step={} panel={} pos={} screen={}", index, step,
                    view == null ? null : view.panel(), mc.player.blockPosition(), mc.screen);
            finish();
            return;
        }
        if (view == null || !mc.isWindowActive()) return;
        switch (step) {
            case HOME -> {
                if (mc.screen != null || !mc.level.dimension().equals(Level.OVERWORLD)
                        || !view.party().partyId().equals(NONE)) return;
                input.key(GLFW.GLFW_KEY_G);
                go(Step.ENTER);
            }
            case ENTER -> {
                if (input.click("Войти в цитадель")) go(Step.GROUP);
            }
            case GROUP -> {
                if (view.panel() == Panel.PARTY && input.click("В лобби")) go(REWEAR ? Step.FRONT : PATROL ? Step.PATROL : Step.WALK);
            }
            case PATROL -> {
                if (mc.screen != null || view.panel() != Panel.NONE) return;
                if (court == null) court = origin();
                if (court == null) return;
                var m = Court.PEOPLE.stream().filter(a -> a.tag().equals(GUIDES[guide])).findFirst().orElseThrow();
                var point = Court.feet(m, mc.level.getGameTime(), 0).add(Vec3.atLowerCornerOf(court)).add(0, 1.48, 0);
                var eye = mc.player.getEyePosition();
                // Stay in the open aisle, away from the lamps separating the central nave.
                double aisle = court.getX() + (guide == 1 ? 10.75 : 30.25);
                double clear = court.getZ() + 23.5;
                if (Math.abs(eye.x - aisle) > .52) {
                    var path = Math.abs(eye.z - clear) > .55 && guide < 2
                            ? new Vec3(eye.x, eye.y, clear) : new Vec3(aisle, eye.y, eye.z);
                    aim(path);
                    mc.options.keyUp.setDown(true);
                    return;
                }
                if (eye.distanceTo(point) > (guide == 2 ? 3.9 : 2.8) && lineAt == 0) {
                    aim(new Vec3(aisle, eye.y, point.z));
                    mc.options.keyUp.setDown(true);
                    return;
                }
                input.stop();
                aim(point);
                if (lineAt == 0) lineAt = ticks + 7;
                if (ticks == lineAt) input.key(GLFW.GLFW_KEY_J);
                if (ticks < lineAt + 10) return;
                capture("npc-" + GUIDES[guide]);
                lineAt = 0;
                go(++guide == 1 ? Step.PATROL : Step.WALK);
            }
            case FRONT -> {
                if (mc.screen != null || view.panel() != Panel.NONE
                        || !mc.levelRenderer.isSectionCompiled(mc.player.blockPosition())) return;
                mc.options.setCameraType(CameraType.THIRD_PERSON_FRONT);
                mc.player.setXRot(0);
                go(Step.PHOTO);
            }
            case PHOTO -> {
                if (ticks - started < 45) return;
                capture("arrival");
                go(Step.WALK);
            }
            case WALK -> {
                if (REWEAR && index == 0) mc.options.setCameraType(camera);
                if (view.panel() != Panel.NONE || !input.interact(ROUTE[index].label())) return;
                LastCitadel.LOG.info("LC_STATIONS walk={} ticks={}", ROUTE[index].panel(), ticks - next);
                go(Step.INSPECT);
            }
            case INSPECT -> {
                if (!shown(view) || !validOptions(view)) return;
                LastCitadel.LOG.info("LC_STATIONS {} options={}", view.panel(), view.options().size());
                capture(view.panel().name());
                go(REWEAR && view.panel() == Panel.TAILOR ? Step.REMOVE : Step.CLOSE);
            }
            case REMOVE -> {
                if (wears(view, true) && input.click("Снять украшение")) go(Step.EQUIP);
            }
            case EQUIP -> {
                if (!wears(view, false)) return;
                capture("removed");
                if (input.click("Венец рассвета")) go(Step.CHECK);
            }
            case CHECK -> {
                if (!wears(view, true)) return;
                capture("reequipped");
                LastCitadel.LOG.info("LC_STATIONS restored, removed and reequipped dawn_wreath");
                go(Step.CLOSE);
            }
            case CLOSE -> {
                if (!shown(view)) return;
                mc.screen.onClose();
                index++;
                resident = switch (view.panel()) {
                    case ARMORY -> "smith";
                    case TAVERN -> "innkeeper";
                    case RELICS -> "keeper";
                    case TAILOR -> "tailor";
                    default -> null;
                };
                go(PATROL && view.panel() == Panel.CHALLENGES ? Step.PATROL
                        : PEOPLE && resident != null ? Step.FACE : YARD && view.panel() == Panel.TRAINING ? Step.APPROACH
                        : index < ROUTE.length ? Step.WALK : Step.EXIT);
            }
            case FACE -> {
                if (mc.screen != null || view.panel() != Panel.NONE) return;
                var origin = origin();
                if (origin == null) return;
                var m = Court.PEOPLE.stream().filter(a -> a.tag().equals(resident)).findFirst().orElseThrow();
                var point = Vec3.atBottomCenterOf(origin.offset(Court.pos(m.at()))).add(0, 1.48, 0);
                var spot = point.add(m.at().x() < 20 ? 2.85 : -2.85, 0, resident.equals("smith") ? -1.5 : 0);
                if (mc.player.getEyePosition().distanceTo(spot) > .53) {
                    aim(spot);
                    mc.options.keyUp.setDown(true);
                    return;
                }
                input.stop();
                aim(point);
                go(Step.TALK);
            }
            case TALK -> {
                input.key(GLFW.GLFW_KEY_J);
                go(Step.PORTRAIT);
            }
            case PORTRAIT -> {
                capture("npc-" + resident);
                if (resident.equals("keeper")) {
                    var eye = mc.player.getEyePosition();
                    aim(eye.add(4.5, 1.8, 0));
                    go(Step.CIRCLET);
                } else go(Step.WALK);
            }
            case CIRCLET -> {
                capture("circlet");
                go(Step.WALK);
            }
            case APPROACH -> {
                if (mc.screen != null || view.panel() != Panel.NONE) return;
                if (middle == null) {
                    var p = mc.player.blockPosition().above();
                    middle = BlockPos.betweenClosedStream(p.offset(-8,0,-6), p.offset(8,0,6))
                            .filter(b -> mc.level.getBlockState(b).is(Blocks.TARGET)
                                    && mc.level.getBlockState(b.north(2)).is(Blocks.TARGET)
                                    && mc.level.getBlockState(b.south(2)).is(Blocks.TARGET))
                            .map(BlockPos::immutable).findFirst().orElse(null);
                    if (middle == null) return;
                }
                aim(Vec3.atCenterOf(middle));
                if (mc.player.getEyePosition().distanceTo(Vec3.atCenterOf(middle)) > 3.3) {
                    mc.options.keyUp.setDown(true);
                    return;
                }
                input.stop();
                go(Step.AIM);
            }
            case AIM -> {
                if (shot == 0) capture("yard");
                var target = middle.offset(0,0,(shot - 1) * 2);
                aim(Vec3.atCenterOf(target).add(.5, shot == 0 ? 0 : shot == 1 ? .21 : -.40, 0));
                go(Step.FIRE);
            }
            case FIRE -> {
                if (!(mc.hitResult instanceof BlockHitResult hit)
                        || !hit.getBlockPos().equals(middle.offset(0,0,(shot - 1) * 2))) return;
                answers = 0;
                score = null;
                // Queue two use inputs on the same client tick. The drill must score at most once.
                KeyMapping.click(mc.options.keyUse.getKey());
                KeyMapping.click(mc.options.keyUse.getKey());
                go(Step.SCORE);
            }
            case SCORE -> {
                if (answers == 0) return;
                if (answers != 1 || !score.endsWith((3-shot) + "/3")
                        || !mc.player.getInventory().isEmpty() || mc.player.experienceLevel != 0
                        || !view.run().runId().equals(NONE) || view.run().wallet() != 0) {
                    LastCitadel.LOG.error("LC_STATIONS FAIL shot={} answers={} score={} run={}",
                            shot, answers, score, view.run());
                    finish();
                    return;
                }
                capture("score-" + (3-shot));
                LastCitadel.LOG.info("LC_STATIONS dummy={} score={}", shot, score);
                go(++shot < 3 ? Step.AIM : Step.WALK);
            }
            case EXIT -> {
                if (view.panel() == Panel.NONE && input.interact("Вернуться в мир")) go(Step.RETURN);
            }
            case RETURN -> {
                if (!mc.level.dimension().equals(Level.OVERWORLD) || !view.party().partyId().equals(NONE)
                        || mc.screen != null || ticks - started < 35) return;
                LastCitadel.LOG.info("LC_STATIONS PASS panels={}", index);
                finish();
            }
            case DONE -> {}
        }
    }

    private BlockPos origin() {
        var seen = mc.level.getEntitiesOfClass(Interaction.class, mc.player.getBoundingBox().inflate(52))
                .stream().map(Interaction::blockPosition).collect(Collectors.toSet());
        return Court.locate(seen).orElse(null);
    }

    private void aim(Vec3 target) {
        var direction = target.subtract(mc.player.getEyePosition());
        mc.player.setYRot((float) Math.toDegrees(Math.atan2(-direction.x, direction.z)));
        mc.player.setXRot((float) -Math.toDegrees(Math.atan2(direction.y, direction.horizontalDistance())));
    }

    private boolean shown(View view) {
        if (view.panel() != ROUTE[index].panel() || view.result() != Result.OK) return false;
        if (view.panel() == Panel.CLASS) return mc.screen instanceof ClassScreen;
        return mc.screen instanceof CitadelScreen screen && screen.panel() == view.panel();
    }

    private static boolean validOptions(View view) {
        var ids = view.options().stream().map(Option::id).collect(Collectors.toSet());
        return switch (view.panel()) {
            case CLASS -> ids.equals(Set.of(id("warrior"), id("ranger"), id("mage"), id("priest")));
            case CHALLENGES -> ids.containsAll(Set.of(EMPTY, id("no_deaths"), id("no_merchants")));
            case TAILOR -> ids.contains(EMPTY);
            case ARMORY, RELICS -> ids.containsAll(Set.of(id("sword_shield"), id("short_bow"),
                    id("dagger"), id("staff"), id("wand"))) && view.options().stream().noneMatch(Option::enabled);
            case PORTAL -> ids.contains(KINGDOM);
            default -> true;
        };
    }

    private boolean wears(View view, boolean equipped) {
        return shown(view) && view.panel() == Panel.TAILOR
                && view.options().stream().anyMatch(o -> o.id().equals(id("dawn_wreath")) && o.enabled() != equipped)
                && view.options().stream().anyMatch(o -> o.id().equals(EMPTY) && o.enabled() == equipped);
    }

    private void capture(String label) {
        Screenshot.grab(mc.gameDirectory, "station-" + label + ".png", mc.getMainRenderTarget(),
                message -> LastCitadel.LOG.info("LC_STATIONS {}", message.getString()));
    }

    private void finish() {
        mc.options.setCameraType(camera);
        step = Step.DONE;
        input.stop();
        mc.stop();
    }
}
