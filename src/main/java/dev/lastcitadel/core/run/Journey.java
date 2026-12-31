package dev.lastcitadel.core.run;

import com.mojang.logging.LogUtils;
import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.Gameplay.EncounterHandler;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.economy.Wallet;
import dev.lastcitadel.core.profile.Profiles;
import dev.lastcitadel.core.route.RouteGraph;
import dev.lastcitadel.core.run.Party.Seat;
import java.util.ArrayList;
import java.util.List;
import java.util.SplittableRandom;
import java.util.UUID;
import static dev.lastcitadel.api.Contract.*;

/** One party, one path, at most one prepared successor. No cross-thread mutation. */
final class Journey {
    final UUID id = UUID.randomUUID();
    final long seed;
    final Party party;
    final Rules rules;
    final Platform host;
    final Gameplay game;
    final Profiles profiles;
    final RouteGraph graph;
    final Wallet wallet;
    final Souls souls = new Souls(this);
    final List<Integer> path = new ArrayList<>();
    Phase phase = Phase.STARTING;
    int current = -1;
    private int destination;
    Platform.Arena arena;
    private Platform.Arena preparing;
    NodeContext context;
    NodeCommerce commerce;
    EncounterHandler handler;
    long now;
    private long deadline;
    private boolean resolvedSuccess;
    boolean resolving;
    boolean dirty;
    Result result = Result.OK;
    String summary = "";

    Journey(Party party, Platform host, Rules rules, Profiles profiles, Gameplay game,
            long now, boolean shortRun) {
        this.party = party;
        this.host = host;
        this.game = game;
        this.rules = rules;
        this.profiles = profiles;
        this.now = now;
        seed = host.nextSeed();
        wallet = new Wallet(rules.maxBalance());
        graph = shortRun ? RouteGraph.linear(List.of(NodeType.BATTLE, NodeType.MERCHANT, NodeType.FINAL_BOSS))
                : RouteGraph.generate(seed, rules);
    }
    void changed() { dirty = true; }
    boolean live(UUID player) { return party.seats.containsKey(player) && party.seats.get(player).alive(); }
    boolean terminal() { return phase == Phase.VICTORY || phase == Phase.DEFEAT || phase == Phase.RETURNING; }
    NodeType type() { return graph.node(current).kind(); }
    long nodeSeed(int node) { return new SplittableRandom(seed ^ (0x9E3779B97F4A7C15L * (node + 1))).nextLong(); }
    Result prepare(int target) {
        if (preparing != null || terminal()) return Result.BUSY;
        var manifest = game.content().worlds().get(party.world);
        if (manifest == null) return Result.NO_CONTENT;
        var reserved = host.reserve(id, target, nodeSeed(target), graph.node(target).kind(), manifest);
        if (reserved.isEmpty()) return Result.NO_SPACE;
        preparing = reserved.get();
        destination = target;
        phase = current < 0 ? Phase.STARTING : Phase.TRANSITION;
        if (arena != null) arena.closePortals();
        party.show(Panel.TRAVEL);
        deadline = now + rules.prepareTimeout();
        changed();
        return Result.OK;
    }

    private void activate() {
        Platform.Arena previous = arena;
        arena = preparing;
        preparing = null;
        current = destination;
        path.add(current);
        resolving = false;
        phase = Phase.ACTIVE_NODE;
        deadline = now + rules.objectiveTimeout();
        context = new NodeContext(this);
        commerce = new NodeCommerce(this);
        try {
            for (Seat s : party.seats.values()) {
                s.panel = Panel.NONE;
                if (type() == NodeType.MERCHANT && s.challenge.equals(Profiles.ASCETIC)) s.challengeFailed = true;
                if (!s.online) continue;
                if (!arrive(s)) { end(false, Result.INVALID_ROOM); return; }
            }
        } finally {
            if (previous != null) previous.release();
        }
        commerce.open();
        souls.enter();
        handler = game.encounter(context);
        if (handler == null) { end(false, Result.NO_CONTENT); return; }
        handler.init(context);
        changed();
    }

    private boolean arrive(Seat s) {
        if (!arena.move(s.id, s.life)) return false;
        // A first login may land between objective completion and the next arena.
        // The class service needs an active generation to issue the starter kit.
        if (!s.started && s.alive() && context.active()) {
            s.started = true;
            if (!game.classes().start(context, s.id)) return false;
        }
        return true;
    }

    void rejoin(Seat s) {
        if (terminal()) return;
        if (phase == Phase.STARTING) {
            s.panel = Panel.TRAVEL;
            host.lobby(s.id);
            return;
        }
        boolean resume = s.started && !s.expired;
        if (!arrive(s)) { end(false, Result.INVALID_ROOM); return; }
        if (resume) game.combat().reconnected(context, s.id);
        if (phase == Phase.TRANSITION) {
            s.panel = Panel.TRAVEL;
            return;
        }
        if (s.pendingRestore && context.active()) souls.restore(s);
        s.panel = commerce.pending(s.id) && s.alive() ? Panel.REWARD : Panel.NONE;
        if (phase == Phase.ROUTE_SELECTION) arena.portals(party.liveOnline());
        changed();
    }

    boolean resolve(boolean success, String reason) {
        if (phase != Phase.ACTIVE_NODE || resolving) return false;
        resolving = true;
        resolvedSuccess = success;
        if (!success) LogUtils.getLogger().warn("Encounter failed in run {} node {}: {}", id, current, reason);
        return true;
    }

    private void cleared() {
        phase = Phase.NODE_CLEARED;
        if (type() == NodeType.FINAL_BOSS) {
            var drop = profiles.victory(context, seed ^ 0x4C43424F53534CL);
            for (Seat s : party.seats.values()) {
                if (s.expired) continue;
                profiles.unlock(s.id, drop.display().id(), s.challengeFailed ? EMPTY : s.challenge);
            }
            summary = drop.display().name();
            end(true, Result.VICTORY);
            return;
        }
        commerce.complete();
        deadline = now + rules.choiceTimeout();
        for (Seat s : party.seats.values()) s.panel = commerce.pending(s.id) && s.alive() ? Panel.REWARD : Panel.NONE;
        changed();
        if (!commerce.pending()) openPortals();
    }

    private void openPortals() {
        phase = Phase.ROUTE_SELECTION;
        commerce.clear();
        closeHandler();
        souls.clear();
        party.show(Panel.NONE);
        arena.portals(party.liveOnline());
        changed();
    }

    void tick(long tick) {
        now = tick;
        if (terminal()) return;
        for (Seat s : party.seats.values()) {
            if (!s.online && !s.expired && now - s.offlineSince >= rules.reconnectTimeout()) {
                s.expired = true;
                s.life = Life.SPECTATING_DEAD;
                s.memory = null;
                s.challengeFailed = true;
                party.elect();
                changed();
            }
        }
        if (!souls.anyAlive()) { end(false, Result.DEFEAT); return; }
        boolean present = !party.liveOnline().isEmpty();
        if (!present && phase != Phase.STARTING && phase != Phase.TRANSITION) return;
        switch (phase) {
            case STARTING, TRANSITION -> {
                // Preparation keeps running without players. Once the arena is ready, only
                // the reconnect window limits the wait for a living participant to return.
                switch (preparing.status()) {
                    case FAILED -> end(false, Result.INVALID_ROOM);
                    case PREPARING -> { if (now >= deadline) end(false, Result.TIMEOUT); }
                    case READY -> { if (present) activate(); }
                }
            }
            case ACTIVE_NODE -> {
                if (!resolving) souls.tick();
                if (!resolving) handler.tick();
                if (!resolving && now >= deadline) {
                    handler.expired();
                    if (!resolving) end(false, Result.TIMEOUT);
                }
                if (!terminal() && resolving) {
                    if (resolvedSuccess && souls.anyAlive()) cleared();
                    else end(false, Result.DEFEAT);
                }
            }
            case NODE_CLEARED -> {
                if (!commerce.pending() || now >= deadline) openPortals();
            }
            case ROUTE_SELECTION -> { /* Wait for the elected leader. */ }
            default -> throw new IllegalStateException("Unexpected phase " + phase);
        }
    }

    MarkerType actionMarker() {
        return switch (type()) {
            case MERCHANT -> MarkerType.MERCHANT;
            case REST -> MarkerType.REST;
            case EVENT -> MarkerType.EVENT;
            case CHEST_BRONZE, CHEST_SILVER, CHEST_GOLD -> MarkerType.CHEST;
            default -> MarkerType.OBJECTIVE;
        };
    }

    boolean rewardSecond() {
        return phase == Phase.NODE_CLEARED && deadline > now && (deadline - now) % 20 == 0;
    }

    String rewardHint(Seat seat) {
        if (commerce == null || !seat.alive() || !commerce.pending(seat.id)) return "";
        if (phase == Phase.ACTIVE_NODE) return "Личная награда";
        if (phase != Phase.NODE_CLEARED) return "";
        String coins = commerce.chestIncome() > 0 ? "+" + commerce.chestIncome() + " в общий кошелёк  ·  " : "";
        return "Личная награда  ·  " + coins + Math.ceilDiv(deadline - now, 20) + " с";
    }

    Result open(Seat s, Panel panel) {
        if (panel == Panel.ROUTE && phase == Phase.ROUTE_SELECTION) {
            if (s.alive() && !arena.near(s.id, MarkerType.PORTAL)) return Result.TOO_FAR;
        } else if (panel == Panel.REWARD && commerce != null && commerce.pending(s.id) && s.alive()) {
            // Recover an individually dismissed choice.
        } else if (phase == Phase.ACTIVE_NODE && !resolving && s.alive()
                && panel == (type() == NodeType.MERCHANT ? Panel.SHOP : Panel.EVENT)) {
            if (!arena.near(s.id, actionMarker())) return Result.TOO_FAR;
            if (panel == Panel.EVENT && handler.choices(s.id).isEmpty()) return Result.UNAVAILABLE;
        } else return Result.WRONG_PHASE;
        s.panel = panel;
        return Result.OK;
    }
    Result interact(Seat s, Marker marker) {
        if (marker.type() == MarkerType.PORTAL) return open(s, Panel.ROUTE);
        if (!s.alive() || phase != Phase.ACTIVE_NODE || resolving || !arena.near(s.id, marker.type()))
            return Result.FORBIDDEN;
        handler.onInteract(s.id, marker);
        if (resolving || commerce.pending(s.id)) return Result.OK;
        if (type() == NodeType.MERCHANT) return open(s, Panel.SHOP);
        // A regular objective interaction can succeed without presenting a decision.
        if (marker.type() == actionMarker() && !handler.choices(s.id).isEmpty()) s.panel = Panel.EVENT;
        return Result.OK;
    }

    Result act(Seat s, Intent in) {
        if (terminal()) return Result.WRONG_PHASE;
        if (in.verb() == Verb.SELECT_NODE) {
            if (phase != Phase.ROUTE_SELECTION) return Result.WRONG_PHASE;
            if (!s.alive() || !party.leader.equals(s.id)) return Result.FORBIDDEN;
            if (!graph.allows(current, in.value()) || s.panel != Panel.ROUTE) return Result.INVALID;
            if (!arena.near(s.id, MarkerType.PORTAL)) return Result.TOO_FAR;
            return prepare(in.value());
        }
        if (!s.alive()) return Result.FORBIDDEN;
        if (in.verb() == Verb.REWARD && (phase == Phase.ACTIVE_NODE || phase == Phase.NODE_CLEARED))
            return commerce.reward(s, in.key());
        if (phase != Phase.ACTIVE_NODE || resolving) return Result.WRONG_PHASE;
        return switch (in.verb()) {
            case REVIVE, BUY -> commerce.trade(s, in);
            case EVENT -> commerce.choose(s, in);
            case ABILITY, WEAPON -> {
                if (in.value() < 0 || in.value() > 1 || s.panel != Panel.NONE) yield Result.INVALID;
                boolean accepted = in.verb() == Verb.ABILITY ? game.combat().ability(context, s.id, in.value())
                        : game.combat().switchWeapon(context, s.id, in.value());
                yield accepted ? Result.OK : Result.UNAVAILABLE;
            }
            default -> Result.WRONG_PHASE;
        };
    }

    RunSnapshot snapshot(Seat seat) {
        var objective = handler == null ? ObjectiveSnapshot.IDLE : handler.snapshot();
        return new RunSnapshot(id, phase, 0, current, path.size(), wallet.balance(), objective,
                phase == Phase.ROUTE_SELECTION && seat.panel == Panel.ROUTE ? graph.visible(path) : List.of());
    }

    void end(boolean win, Result why) {
        if (terminal()) return;
        result = why;
        phase = win ? Phase.VICTORY : Phase.DEFEAT;
        party.show(Panel.RESULT);
        changed();
    }

    private void closeHandler() {
        var old = handler;
        handler = null;
        if (old != null) safe(old::cleanup);
    }
    void finish() {
        phase = Phase.RETURNING;
        closeHandler();
        souls.clear();
        for (Seat s : party.seats.values()) {
            if (s.started) safe(() -> game.combat().cleanup(id, s.id));
            if (s.online) safe(() -> host.lobby(s.id));
            // The victory loop skips expired seats. Do not promise its unlock to a late spectator.
            boolean missedVictory = s.expired && result == Result.VICTORY;
            s.outcome = missedVictory ? Result.DISCONNECTED : result;
            s.summary = missedVictory ? "" : summary;
            s.finish();
        }
        if (arena != null) safe(arena::release);
        if (preparing != null) safe(preparing::release);
        arena = null;
        preparing = null;
        context = null;
        commerce = null;
        party.run = null;
        party.elect();
    }
    private void safe(Runnable cleanup) {
        try { cleanup.run(); }
        catch (RuntimeException e) { LogUtils.getLogger().error("Cleanup failed for run {}", id, e); }
    }
}
