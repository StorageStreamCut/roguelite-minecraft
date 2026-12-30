package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.client.InputType;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.AbstractButton;
import org.lwjgl.glfw.GLFW;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

/** Drive the default nine-stage route using only the player's visible options and loaded world. */
final class CampaignProbe {
    private static final List<ResourceLocation> PREFERRED = List.of(id("battle_axe"), id("execution"),
            id("royal_guard"), id("might"), id("vitality"), id("bleed"), id("chill"));
    private final Minecraft mc;
    private final ProbeControls input;
    private final Consumer<String> shot;
    private final List<Integer> path = new ArrayList<>();
    private final Set<UUID> activated = new HashSet<>();
    private NodeType kind = NodeType.BATTLE;
    private int expected, pauseUntil, before, cost, progress;
    private UUID pendingMarker;
    private boolean purchased, picked, selected;

    CampaignProbe(Minecraft mc, ProbeControls input, Consumer<String> shot) {
        this.mc = mc;
        this.input = input;
        this.shot = shot;
    }

    int beforePurchase() { return before; }
    int cost() { return cost; }

    /** Return true only after a victory at the end of the recorded path. */
    boolean advance(View view, Member me, int tick, Runnable fight) {
        var run = view.run();
        if (view.panel() == Panel.RESULT) {
            require(view.result() == Result.VICTORY && path.size() == 9 && kind == NodeType.FINAL_BOSS
                    && (cost == 0 || purchased),
                    "Unexpected campaign result");
            LastCitadel.LOG.info("LC_TEST campaign complete path={} bought={}", path, purchased);
            return true;
        }
        if (run.phase() == Phase.STARTING || run.phase() == Phase.TRANSITION || tick < pauseUntil) return false;
        if (path.isEmpty() || path.getLast() != run.current()) {
            require(run.current() == expected && run.stage() == path.size() + 1 && !path.contains(expected),
                    "Unexpected campaign transition");
            path.add(expected);
            picked = selected = false;
            activated.clear();
            pendingMarker = null;
            LastCitadel.LOG.info("LC_TEST campaign stage={} node={} kind={} objective={} wallet={} hp={}",
                    run.stage(), run.current(), kind, run.objective().id(), run.wallet(), me.combat().hp());
        }
        if (selected) return false;
        if (view.panel() == Panel.ROUTE) {
            route(view, me, tick);
        } else if (view.panel() == Panel.REWARD) {
            require(!view.options().isEmpty() && view.options().size() <= 3, "Bad reward count");
            if (picked) return false;
            var option = view.options().stream().filter(Option::enabled)
                    .min(Comparator.comparingInt(o -> {
                        int index = PREFERRED.indexOf(o.id());
                        return index < 0 ? PREFERRED.size() : index;
                    })).orElseThrow(() -> new IllegalStateException("No enabled reward"));
            picked = choose(view, option, tick);
        } else if (view.panel() == Panel.SHOP) {
            if (cost > 0 && !purchased) {
                if (run.wallet() == before) return false;
                require(run.wallet() == before - cost && me.combat().weaponId().equals(id("battle_axe")),
                        "Unconfirmed campaign purchase");
                purchased = true;
                LastCitadel.LOG.info("LC_TEST campaign bought cost={} balance={}", cost, run.wallet());
            }
            var axe = view.options().stream().filter(o -> o.enabled() && o.id().equals(id("battle_axe"))).findFirst();
            if (axe.isPresent() && !purchased) {
                if (choose(view, axe.get(), tick)) {
                    before = run.wallet();
                    cost = axe.get().price();
                    require(cost > 0 && cost <= before, "Bad campaign price");
                }
            } else choose(view, option(view, "leave_market"), tick);
        } else if (view.panel() == Panel.EVENT) {
            var skip = view.options().stream().filter(o -> o.id().getPath().endsWith("_decline")).findFirst();
            choose(view, skip.orElseThrow(() -> new IllegalStateException("Missing event decline")), tick);
        } else if (mc.screen == null && view.panel() == Panel.NONE) {
            if (run.phase() == Phase.ROUTE_SELECTION) {
                require(run.route().isEmpty(), "Map sent outside the route panel");
                if (input.interact("Выбор маршрута")) pauseUntil = tick + 6;
            } else if (run.phase() == Phase.ACTIVE_NODE) {
                if (kind.chest()) {
                    if (input.interact("Сундук")) pauseUntil = tick + 6;
                } else if (kind == NodeType.MERCHANT || kind == NodeType.EVENT) {
                    if (input.interact(Words.node(kind))) pauseUntil = tick + 6;
                } else if (kind.combat()) {
                    if (!objective(run.objective(), tick)) fight.run();
                }
            }
        }
        return false;
    }

    private boolean objective(ObjectiveSnapshot objective, int tick) {
        boolean siege = objective.id().equals(id("siege"));
        if (siege && !objective.title().startsWith("Подойдите")) {
            if (objective.title().startsWith("До волны")) {
                input.stop();
                return true;
            }
            return false;
        }
        if (pendingMarker != null) {
            if (objective.progress() > progress) activated.add(pendingMarker);
            pendingMarker = null;
        }
        if (!siege && (!(objective.id().equals(id("rifts")) || objective.id().equals(id("ritual")))
                || objective.progress() >= objective.goal() || input.enemyNearby())) return false;
        // A siege uses the central altar. Get close to the middle of the three visible markers.
        var marker = input.objective(activated, siege);
        if (marker == null) return false;
        if (siege) {
            input.approach(marker, 1.8);
        } else if (input.interact(marker)) {
            pendingMarker = marker.getUUID();
            progress = objective.progress();
            pauseUntil = tick + 8;
            LastCitadel.LOG.info("LC_TEST campaign objective={} interact={}", objective.id(), marker.blockPosition());
        }
        return true;
    }

    private void route(View view, Member me, int tick) {
        var run = view.run();
        var nodes = run.route();
        var current = nodes.stream().filter(n -> n.id() == run.current()).findFirst().orElseThrow();
        require(run.stage() == path.size() && current.layer() == path.size() - 1
                && nodes.stream().filter(RouteNode::visited).count() == path.size(), "Unexpected visited path");
        for (var n : nodes) {
            require(n.visited() == path.contains(n.id()) && n.available() == current.edges().contains(n.id()),
                    "Incorrect map visibility");
            if (n.visited() || n.available()) require(n.type() != null, "Missing visible type");
            else require(n.layer() == 8 ? n.type() == NodeType.FINAL_BOSS : n.type() == null, "Leaked future type");
        }
        var target = nodes.stream().filter(RouteNode::available)
                .min(Comparator.comparingInt(n -> priority(n.type(), me))).orElseThrow();
        require(target.layer() == path.size(), "Layer skipped");
        if (!(mc.screen instanceof RouteScreen map)) return;
        var star = RouteLayout.place(nodes, map.width, map.height).stream()
                .filter(s -> s.node().id() == target.id()).findFirst().orElseThrow();
        if (preview(tick, button -> button.getX() + button.getWidth() / 2 == star.x()
                && button.getY() + button.getHeight() / 2 == star.y())) return;
        if (!map.mouseClicked(star.x(), star.y(), 0)) return;
        input.stop();
        shot.accept("map-" + run.stage());
        LastCitadel.LOG.info("LC_TEST campaign map={} options={} next={} type={} wallet={}",
                run.stage(), current.edges(), target.id(), target.type(), run.wallet());
        kind = target.type();
        expected = target.id();
        selected = true;
        pauseUntil = tick + 5;
    }

    private int priority(NodeType type, Member me) {
        return switch (type) {
            case FINAL_BOSS -> 0;
            case REST -> me.combat().hp() < .72f * me.combat().maxHp() ? 1 : 7;
            case MERCHANT -> purchased || me.combat().weaponId().equals(id("battle_axe")) ? 8 : 2;
            case CHEST_GOLD -> 3;
            case CHEST_SILVER -> 4;
            case CHEST_BRONZE -> 5;
            case EVENT -> 6;
            case MINIBOSS -> 9;
            case BATTLE -> 10;
        };
    }

    private static Option option(View view, String name) {
        return view.options().stream().filter(o -> o.id().equals(id(name))).findFirst()
                .orElseThrow(() -> new IllegalStateException("Missing option " + name));
    }

    private boolean previewed;

    private boolean preview(int tick, java.util.function.Predicate<AbstractButton> matches) {
        if (previewed) {
            previewed = false;
            return false;
        }
        var screen = mc.screen;
        if (screen == null || screen.children().stream().noneMatch(w ->
                w instanceof AbstractButton b && b.active && b.visible && matches.test(b))) return false;
        mc.setLastInputType(InputType.KEYBOARD_TAB);
        for (int i = 0; i <= screen.children().size(); i++) {
            screen.keyPressed(GLFW.GLFW_KEY_TAB, 0, 0);
            if (screen.getFocused() instanceof AbstractButton button && matches.test(button)) {
                LastCitadel.LOG.info("LC_TEST campaign focus={} size={}x{}", button.getMessage().getString(),
                        screen.width, screen.height);
                if (screen instanceof CitadelScreen panel) {
                    panel.refreshControls();
                    require(panel.getFocused() instanceof AbstractButton focused && matches.test(focused),
                            "Lost campaign focus after refresh");
                }
                previewed = true;
                pauseUntil = tick + 10;
                return true;
            }
        }
        throw new IllegalStateException("Campaign choice unreachable with Tab");
    }

    private boolean choose(View view, Option option, int tick) {
        if (preview(tick, button -> button.getMessage().getString().equals(option.name()))) return false;
        if (!input.click(option.name())) {
            if (input.click(">")) pauseUntil = tick + 4;
            return false;
        }
        input.stop();
        shot.accept("stage-" + view.run().stage() + "-" + option.id().getPath());
        LastCitadel.LOG.info("LC_TEST campaign action={} price={} wallet={}", option.id(), option.price(), view.run().wallet());
        pauseUntil = tick + 8;
        return true;
    }

    private static void require(boolean valid, String reason) {
        if (!valid) throw new IllegalStateException(reason);
    }
}
