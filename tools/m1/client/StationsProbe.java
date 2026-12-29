package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.client.classselect.ClassScreen;
import java.util.Set;
import java.util.stream.Collectors;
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
    private enum Step { HOME, ENTER, GROUP, WALK, INSPECT, CLOSE, EXIT, RETURN, DONE }
    private static StationsProbe probe;
    private final Minecraft mc = Minecraft.getInstance();
    private final ProbeControls input = new ProbeControls(mc);
    private Step step = Step.HOME;
    private int index, ticks, started, next = 100;

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if (!"stations".equals(System.getProperty("lastcitadel.probe"))) return;
        var mc = Minecraft.getInstance();
        if (mc.getCurrentServer() == null || !"127.0.0.1:25641".equals(mc.getCurrentServer().ip)) return;
        if (mc.player == null || mc.level == null || mc.gameMode == null) return;
        if (probe == null) probe = new StationsProbe();
        probe.advance(ClientBridge.current().orElse(null));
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
                if (view.panel() == Panel.PARTY && input.click("В лобби")) go(Step.WALK);
            }
            case WALK -> {
                if (view.panel() != Panel.NONE || !input.interact(ROUTE[index].label())) return;
                LastCitadel.LOG.info("LC_STATIONS walk={} ticks={}", ROUTE[index].panel(), ticks - next);
                go(Step.INSPECT);
            }
            case INSPECT -> {
                if (!shown(view) || !validOptions(view)) return;
                LastCitadel.LOG.info("LC_STATIONS {} options={}", view.panel(), view.options().size());
                Screenshot.grab(mc.gameDirectory, "station-" + view.panel() + ".png", mc.getMainRenderTarget(),
                        message -> LastCitadel.LOG.info("LC_STATIONS {}", message.getString()));
                go(Step.CLOSE);
            }
            case CLOSE -> {
                if (!shown(view)) return;
                mc.screen.onClose();
                go(++index < ROUTE.length ? Step.WALK : Step.EXIT);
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

    private void finish() {
        step = Step.DONE;
        input.stop();
        mc.stop();
    }
}
