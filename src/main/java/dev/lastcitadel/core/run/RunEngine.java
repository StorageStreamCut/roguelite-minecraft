package dev.lastcitadel.core.run;

import com.mojang.logging.LogUtils;
import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.ProfileStore;
import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.profile.Profiles;
import dev.lastcitadel.core.run.Party.Seat;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

/** Server-authoritative group membership, dispatch, revisions and delivery. One instance per server. */
public final class RunEngine {
    /** Lobby-only equipment custody. The supplier captures the exact party, seat and confirmed role. */
    public interface Practice {
        default void update(UUID id, ResourceLocation role, BooleanSupplier eligible) {}
        default void close(UUID id) {}
        default Result act(UUID id, Verb verb, int slot) { return Result.WRONG_PHASE; }
    }

    private final Practice practice;
    private final Thread owner = Thread.currentThread();
    private final Platform host;
    private final Rules rules;
    private final Profiles profiles;
    private final Gameplay game;
    private final boolean shortRun;
    private final Map<UUID, Party> membership = new HashMap<>();
    private final Map<UUID, Party> parties = new LinkedHashMap<>();
    private final Map<UUID, String> online = new HashMap<>();
    private final Map<UUID, RequestWindow> windows = new HashMap<>();
    private final Map<UUID, View> published = new HashMap<>();
    private record Invite(UUID leader, UUID party, long expires) {}
    private final Map<UUID, Map<UUID, Invite>> invites = new HashMap<>();
    private long clock;

    public RunEngine(Platform platform, Rules rules, ProfileStore store, Gameplay content, boolean shortRun) {
        this(platform, rules, store, content, shortRun, new Practice() {});
    }
    public RunEngine(Platform platform, Rules rules, ProfileStore store, Gameplay content, boolean shortRun,
                     Practice practice) {
        this.practice = practice;
        this.host = platform;
        this.rules = rules;
        this.profiles = new Profiles(store, content);
        this.game = content;
        this.shortRun = shortRun;
    }
    private void checkThread() {
        if (Thread.currentThread() != owner) throw new IllegalStateException("Expected server thread");
    }
    public boolean joined(UUID id) { return membership.containsKey(id); }
    public Optional<RunContext> current(UUID id) {
        checkThread();
        var party = membership.get(id);
        if (party == null || party.run == null || party.run.terminal() || party.run.context == null
                || party.seats.get(id).expired) return Optional.empty();
        return Optional.of(party.run.context);
    }
    public boolean owns(UUID id, UUID runId, int node) {
        var p = membership.get(id);
        return p != null && p.run != null && p.run.id.equals(runId) && p.run.current == node;
    }
    public boolean frozen(UUID id) {
        var p = membership.get(id);
        return p != null && p.run != null && (p.phase() != Phase.ACTIVE_NODE || !p.seats.get(id).alive());
    }
    public void connect(UUID id, String name) {
        checkThread();
        practice.close(id);
        online.put(id, name);
        windows.put(id, new RequestWindow());
        var party = membership.get(id);
        if (party == null) return;
        var s = party.seats.get(id);
        s.online = true;
        s.name = name;
        party.elect();
        if (party.run != null) {
            guard(party, () -> party.run.rejoin(s));
        } else {
            party.reset();
            host.lobby(id);
            if (s.panel != Panel.RESULT) s.panel = Panel.PARTY;
        }
        publishChange(party, NONE, NONE);
    }
    public void disconnect(UUID id) {
        checkThread();
        practice.close(id);
        online.remove(id);
        windows.remove(id);
        published.remove(id);
        removeInvites(id);
        Party party = membership.get(id);
        if (party == null) return;
        var s = party.seats.get(id);
        s.online = false;
        s.offlineSince = clock;
        s.panel = Panel.NONE;
        party.elect();
        if (party.run == null) party.reset();
        else if (s.started && party.run.context != null)
            guard(party, () -> game.combat().disconnected(party.run.context, id));
        publishChange(party, NONE, NONE);
    }

    private void removeInvites(UUID id) {
        invites.remove(id);
        invites.values().forEach(inbox -> inbox.remove(id));
    }
    private void attach(Party p, Seat s) {
        p.seats.put(s.id, s);
        parties.put(p.id, p);
        membership.put(s.id, p);
        p.reset();
    }
    private Seat detach(Party p, UUID id) {
        practice.close(id);
        var s = p.seats.remove(id);
        membership.remove(id);
        removeInvites(id);
        if (p.seats.isEmpty()) parties.remove(p.id);
        else {
            p.reset();
            p.elect();
            publishChange(p, NONE, NONE);
        }
        return s;
    }

    public Result request(UUID actor, Intent intent) {
        return request(actor, intent, false);
    }

    // Only the station callback can supply this authority. Never derive it from a packet or a panel.
    private Result request(UUID actor, Intent intent, boolean portalHit) {
        checkThread();
        if (!online.containsKey(actor)) return Result.FORBIDDEN;
        var window = windows.get(actor);
        Result result = window.accept(intent, clock);
        if (result == Result.RATE_LIMIT && window.warned) return result;
        if (result == Result.RATE_LIMIT) window.warned = true;
        var before = membership.get(actor);
        if (result == Result.OK) {
            try {
                result = dispatch(actor, before, intent, portalHit);
            } catch (RuntimeException problem) {
                fault(before, problem);
                result = Result.FAILED;
            }
        }
        var after = membership.get(actor);
        if (result == Result.OK && after != null && switch (intent.verb()) {
            case OPEN, CLOSE, SYNC, ABILITY, WEAPON -> false;
            default -> true;
        }) publishChange(after, actor, intent.requestId());
        else send(actor, intent.requestId(), result, true);
        return result;
    }

    private Result dispatch(UUID actor, Party p, Intent in, boolean portalHit) {
        if (in.verb() == Verb.SYNC) return Result.OK;
        if (p == null) {
            if (in.verb() != Verb.ENTER || !in.partyId().equals(NONE) || !in.runId().equals(NONE)
                    || in.revision() != 0 || in.nodeId() != -1) return Result.FORBIDDEN;
            if (game == null || game.content().worlds().isEmpty()) return Result.NO_CONTENT;
            var world = game.content().worlds().containsKey(KINGDOM) ? KINGDOM
                    : game.content().worlds().keySet().stream().sorted().findFirst().orElseThrow();
            if (!host.enter(actor)) return Result.UNAVAILABLE;
            Seat s = new Seat(actor, online.get(actor));
            attach(new Party(s, world), s);
            return Result.OK;
        }
        if (!p.id.equals(in.partyId())) return Result.FORBIDDEN;
        if (!(p.run == null ? NONE : p.run.id).equals(in.runId()) || (p.run == null ? -1 : p.run.current) != in.nodeId())
            return Result.STALE;
        if (p.revision != in.revision()) return Result.STALE;
        Seat s = p.seats.get(actor);
        if (!s.online) return Result.FORBIDDEN;
        if (in.verb() == Verb.CLOSE) {
            if (s.panel != Panel.TRAVEL) s.panel = Panel.NONE;
            return Result.OK;
        }
        if (in.verb() == Verb.OPEN) {
            if (in.value() < 0 || in.value() >= Panel.values().length) return Result.INVALID;
            Panel panel = Panel.values()[in.value()];
            if (p.run == null) return lobbyPanel(s, panel);
            return p.run.open(s, panel);
        }
        if (p.run != null) return p.run.act(s, in);
        if (in.verb() == Verb.ABILITY || in.verb() == Verb.WEAPON) {
            if (in.value() < 0 || in.value() > 1 || !NONE.equals(in.target()) || !EMPTY.equals(in.key()))
                return Result.INVALID;
            if (!mayPractice(p, s, s.role)) return Result.WRONG_PHASE;
            return practice.act(actor, in.verb(), in.value());
        }
        if (in.verb() == Verb.EXIT) {
            exitLobby(p, actor);
            return Result.OK;
        }
        if (in.verb() == Verb.LEAVE) {
            if (p.seats.size() <= 1) return Result.UNAVAILABLE;
            var single = detach(p, actor);
            single.panel = Panel.PARTY;
            attach(new Party(single, p.world), single);
            return Result.OK;
        }
        if (in.verb() == Verb.JOIN) {
            var invite = invites.getOrDefault(actor, Map.of()).get(in.target());
            if (invite == null || invite.expires <= clock) return Result.NO_INVITE;
            Party group = parties.get(invite.party);
            if (group == null || group == p || group.run != null || p.seats.size() != 1
                    || !group.leader.equals(invite.leader) || !online.containsKey(invite.leader))
                return Result.FORBIDDEN;
            if (group.seats.size() >= 4) return Result.FULL;
            detach(p, actor);
            attach(group, s);
            s.panel = Panel.PARTY;
            return Result.OK;
        }
        if (in.verb() == Verb.SELECT_CLASS) {
            if (!selectable(actor, in.key())) return Result.INVALID;
            practice.close(actor);
            s.role = in.key();
            s.ready = false;
            s.panel = Panel.PARTY;
            return Result.OK;
        }
        if (in.verb() == Verb.READY) {
            if (in.value() < 0 || in.value() > 1 || s.role.equals(EMPTY)) return Result.INVALID;
            s.ready = in.value() == 1;
            return Result.OK;
        }
        if (in.verb() == Verb.CHALLENGE) {
            if (!host.nearLobby(actor, MarkerType.CHALLENGES)) return Result.TOO_FAR;
            if (!in.key().equals(EMPTY) && !profiles.challenge(in.key())) return Result.INVALID;
            s.challenge = in.key();
            s.ready = false;
            return Result.OK;
        }
        if (in.verb() == Verb.COSMETIC) {
            if (!host.nearLobby(actor, MarkerType.TAILOR)) return Result.TOO_FAR;
            if (!in.key().equals(EMPTY) && (!profiles.read(actor).cosmetics().contains(in.key())
                    || game.content().cosmetics().stream().noneMatch(d -> d.id().equals(in.key())))) return Result.FORBIDDEN;
            profiles.wear(actor, in.key());
            host.player(actor).ifPresent(player -> game.content().wear(player, in.key()));
            return Result.OK;
        }
        if (!actor.equals(p.leader)) return Result.FORBIDDEN;
        return switch (in.verb()) {
            case INVITE -> invite(p, in.target());
            case WORLD -> {
                if (!game.content().worlds().containsKey(in.key())) yield Result.NOT_FOUND;
                p.world = in.key();
                p.reset();
                yield Result.OK;
            }
            case DIFFICULTY -> {
                if (in.value() < 0 || in.value() >= Difficulty.values().length) yield Result.INVALID;
                p.difficulty = Difficulty.values()[in.value()];
                p.reset();
                yield Result.OK;
            }
            case START -> portalHit ? start(p) : Result.FORBIDDEN;
            default -> Result.WRONG_PHASE;
        };
    }

    private boolean selectable(UUID id, ResourceLocation role) {
        return !EMPTY.equals(role) && game.classes().canSelect(id, role) && game.classes().catalog().stream()
                .anyMatch(c -> c.display().id().equals(role));
    }

    private boolean mayPractice(Party party, Seat seat, ResourceLocation role) {
        return party.run == null && !party.starting && membership.get(seat.id) == party
                && party.seats.get(seat.id) == seat && seat.alive() && seat.panel == Panel.NONE
                && role.equals(seat.role) && selectable(seat.id, role);
    }

    private void exitLobby(Party p, UUID actor) {
        practice.close(actor);
        host.exit(actor);
        detach(p, actor);
    }

    private Result invite(Party p, UUID target) {
        if (p.seats.size() >= 4) return Result.FULL;
        Party other = membership.get(target);
        if (!online.containsKey(target) || other == null || other == p || other.run != null
                || other.seats.size() != 1) return Result.FORBIDDEN;
        var inbox = invites.computeIfAbsent(target, id -> new HashMap<>());
        if (inbox.size() >= 32 && !inbox.containsKey(p.leader)) return Result.FULL;
        inbox.put(p.leader, new Invite(p.leader, p.id, clock + rules.inviteTimeout()));
        send(target, NONE, Result.OK, true);
        return Result.OK;
    }
    private Result start(Party p) {
        if (!p.ready()) return Result.NOT_READY;
        if (!host.nearLobby(p.leader, MarkerType.PORTAL)) return Result.TOO_FAR;
        if (parties.values().stream().filter(a -> a.run != null).count() >= rules.activeRuns()) return Result.NO_SPACE;
        for (Seat s : p.seats.values()) if (!game.classes().canSelect(s.id, s.role)) return Result.INCOMPATIBLE;
        // prepare reserves the room before p.run is assigned. Revoke the whole group first.
        if (p.starting) return Result.BUSY;
        p.starting = true;
        try {
            p.seats.keySet().forEach(practice::close);
            Journey run = new Journey(p, host, rules, profiles, game, clock, shortRun);
            var result = run.prepare(0);
            if (result == Result.OK) {
                p.run = run;
                p.seats.values().forEach(s -> {
                    removeInvites(s.id);
                    s.outcome = Result.OK;
                    s.summary = "";
                });
            }
            return result;
        } finally {
            p.starting = false;
        }
    }

    public void interact(UUID actor, UUID run, int node, Marker marker) {
        checkThread();
        Party p = membership.get(actor);
        if (p == null) return;
        var s = p.seats.get(actor);
        Result result;
        try {
            if (p.run != null) {
                if (!owns(actor, run, node)) return;
                result = p.run.interact(s, marker);
            } else {
                if (!s.online || !run.equals(NONE) || node != -1 || !host.nearLobby(actor, marker.type())) return;
                if (marker.type() == MarkerType.TRAINING) return;
                if (marker.type() == MarkerType.PORTAL) {
                    // Reuse request throttling, party checks and the single publish path.
                    request(actor, view(actor, NONE, Result.OK).intent(Verb.START, NONE, EMPTY, 0), true);
                    return;
                }
                if (marker.type() == MarkerType.EXIT) {
                    exitLobby(p, actor);
                    send(actor, NONE, Result.OK, true);
                    return;
                }
                Panel panel = switch (marker.type()) {
                    case BARRACKS -> Panel.CLASS;
                    case ARMORY -> Panel.ARMORY;
                    case TAVERN -> Panel.TAVERN;
                    case RELICS -> Panel.RELICS;
                    case TAILOR -> Panel.TAILOR;
                    case CHALLENGES -> Panel.CHALLENGES;
                    default -> Panel.PARTY;
                };
                host.player(actor).ifPresent(player -> game.lobby(player, marker, profiles.read(actor)));
                result = lobbyPanel(s, panel);
            }
        } catch (RuntimeException ex) { fault(p, ex); result = Result.FAILED; }
        send(actor, NONE, result, true);
    }
    private Result lobbyPanel(Seat s, Panel panel) {
        MarkerType required = switch (panel) {
            case ARMORY -> MarkerType.ARMORY;
            case TAVERN -> MarkerType.TAVERN;
            case RELICS -> MarkerType.RELICS;
            case TAILOR -> MarkerType.TAILOR;
            case CHALLENGES -> MarkerType.CHALLENGES;
            default -> null;
        };
        if (required == null && panel != Panel.PARTY && panel != Panel.DIRECTORY && panel != Panel.CLASS)
            return Result.WRONG_PHASE;
        if (required != null && !host.nearLobby(s.id, required)) return Result.TOO_FAR;
        practice.close(s.id);
        s.panel = panel;
        return Result.OK;
    }

    public boolean lethal(UUID id) {
        checkThread();
        var p = membership.get(id);
        if (p == null) return false;
        if (p.run != null) guard(p, () -> p.run.souls.die(id));
        else {
            practice.close(id);
            host.lobby(id);
        }
        return true;
    }

    public void death(UUID run, int node, UUID entity, UUID killer) {
        checkThread();
        for (Party p : parties.values()) {
            var r = p.run;
            if (r == null || !r.id.equals(run) || r.current != node || r.context == null || !r.context.active()
                    || !r.arena.owns(entity)) continue;
            guard(p, () -> {
                if (r.approach != null && !r.approach.death(entity)) return;
                r.souls.killed(entity);
                if (r.handler != null) r.handler.onDeath(entity, p.seats.containsKey(killer) ? killer : NONE);
            });
            return;
        }
    }

    public void tick() {
        checkThread();
        clock++;
        if (clock % 20 == 0) {
            invites.values().forEach(inbox -> inbox.values().removeIf(inv -> inv.expires <= clock));
            invites.values().removeIf(Map::isEmpty);
        }
        for (var p : List.copyOf(parties.values())) {
            Journey r = p.run;
            if (r == null) {
                for (var s : List.copyOf(p.seats.values())) {
                    if (!s.online && clock - s.offlineSince >= rules.reconnectTimeout()) detach(p, s.id);
                    else if (s.online) {
                        var role = s.role;
                        if (!p.starting && s.panel == Panel.NONE && !EMPTY.equals(role))
                            practice.update(s.id, role, () -> mayPractice(p, s, role));
                        if (clock % 20 == 0) refreshContacts(s);
                    }
                }
                continue;
            }
            guard(p, () -> r.tick(clock));
            if (r.terminal()) {
                r.finish();
                publishChange(p, NONE, NONE);
            } else if (r.dirty) publishChange(p, NONE, NONE);
            else if (r.rewardSecond()) {
                // Refresh the personal timer without expiring an in-flight selection or sending a graph.
                for (Seat s : p.seats.values()) if (s.alive() && r.commerce.pending(s.id))
                    send(s.id, NONE, Result.OK, false);
            } else if (p.phase() == Phase.ACTIVE_NODE && clock % rules.broadcastTicks() == 0)
                for (Seat s : p.seats.values()) if (s.online) send(s.id, NONE, Result.OK, false);
        }
    }

    public void stop() {
        checkThread();
        for (Party p : parties.values()) {
            p.seats.keySet().forEach(practice::close);
            if (p.run != null) { p.run.end(false, Result.DISCONNECTED); p.run.finish(); }
            for (Seat s : p.seats.values()) if (s.online) guard(p, () -> host.exit(s.id));
        }
        membership.clear();
        parties.clear();
        published.clear();
        online.clear();
        invites.clear();
        windows.clear();
        if (game != null) game.stop();
    }

    private void publishChange(Party p, UUID actor, UUID request) {
        p.revision++;
        if (p.run != null) p.run.dirty = false;
        for (Seat s : p.seats.values()) if (s.online)
            send(s.id, actor.equals(s.id) ? request : NONE, Result.OK, true);
    }
    private void send(UUID actor, UUID request, Result result, boolean force) {
        try {
            View view = view(actor, request, result);
            if (force || !view.equals(published.get(actor))) {
                host.publish(actor, view);
                published.put(actor, view);
            }
        } catch (RuntimeException problem) { fault(membership.get(actor), problem); }
    }

    private void refreshContacts(Seat seat) {
        var previous = published.get(seat.id);
        if (previous == null) return;
        var shown = previous.party().contacts();
        if (seat.panel != Panel.DIRECTORY && seat.panel != Panel.TAVERN && shown.stream().noneMatch(Contact::invitedMe))
            return;
        // A directory refresh must not invalidate another player's pending ready/selection request.
        if (!shown.equals(contacts(seat.id)) || seat.panel == Panel.DIRECTORY
                && !previous.options().equals(outgoing(seat.id, shown))) send(seat.id, NONE, Result.OK, false);
    }

    private List<Option> outgoing(UUID viewer, List<Contact> contacts) {
        var party = membership.get(viewer);
        if (!viewer.equals(party.leader) || party.seats.size() >= 4) return List.of();
        List<Option> sent = new ArrayList<>();
        for (var contact : contacts) {
            var invite = invites.getOrDefault(contact.id(), Map.of()).get(viewer);
            if (invite != null && invite.party.equals(party.id) && invite.expires > clock)
                sent.add(new Option(id("invite"), contact.name(), "", EMPTY, 0, false, contact.id()));
        }
        return List.copyOf(sent);
    }

    private List<Contact> contacts(UUID viewer) {
        var own = membership.get(viewer);
        var inbox = invites.getOrDefault(viewer, Map.of());
        var result = new ArrayList<Contact>();
        online.forEach((id, name) -> {
            var other = membership.get(id);
            if (other == null || other == own || other.run != null) return;
            var invite = inbox.get(id);
            boolean join = invite != null && invite.expires > clock && own.seats.size() == 1
                    && other.id.equals(invite.party) && other.leader.equals(id) && other.seats.size() < 4;
            if (join || other.seats.size() == 1) result.add(new Contact(id, name, join));
        });
        return result.stream().sorted(Comparator.comparing(Contact::invitedMe).reversed().thenComparing(Contact::name))
                .limit(64).toList();
    }

    private View view(UUID actor, UUID request, Result result) {
        Party p = membership.get(actor);
        if (p == null) {
            Member self = new Member(actor, online.get(actor), EMPTY, false, true, Life.ALIVE, CombatSnapshot.EMPTY_COMBAT);
            PartySnapshot party = new PartySnapshot(NONE, actor, KINGDOM, Difficulty.NORMAL, List.of(self), List.of());
            return new View(request, 0, party, RunSnapshot.LOBBY, Panel.NONE, result, "", List.of());
        }
        var seat = p.seats.get(actor);
        var members = new ArrayList<Member>();
        for (var s : p.seats.values()) {
            var combat = p.run != null && p.run.context != null && s.started
                    ? game.combat().snapshot(p.run.context, s.id) : CombatSnapshot.EMPTY_COMBAT;
            members.add(new Member(s.id, s.name, s.role, s.ready, s.online, s.life, combat));
        }
        var party = new PartySnapshot(p.id, p.leader, p.world, p.difficulty, members,
                p.run == null ? contacts(actor) : List.of());
        var run = p.run != null ? p.run.snapshot(seat) : new RunSnapshot(NONE, p.phase(), -1, -1, 0, 0,
                ObjectiveSnapshot.IDLE, List.of());
        List<Option> options;
        var panel = seat.panel;
        if (p.run != null) {
            var commerce = p.run.commerce;
            if (commerce != null) panel = commerce.panel(seat);
            options = commerce == null ? List.of() : commerce.options(seat, panel);
        } else if (seat.panel == Panel.CLASS) options = game.classes().catalog().stream()
                .map(c -> Profiles.option(c.display(), game.classes().canSelect(actor, c.display().id()))).toList();
        else if (seat.panel == Panel.PARTY || seat.panel == Panel.PORTAL) options = game.content().worlds().keySet()
                .stream().sorted().map(w -> new Option(w, w.getPath(), "", EMPTY, 0, actor.equals(p.leader), NONE)).toList();
        else if (seat.panel == Panel.DIRECTORY) options = outgoing(actor, party.contacts());
        else if (seat.panel == Panel.RESULT)
            options = profiles.challengeReport(actor, seat.attemptedChallenge, seat.challengePassed);
        else options = profiles.options(actor, p.world, seat.panel, seat.challenge);
        boolean outcome = seat.panel == Panel.RESULT && p.run == null;
        String message = outcome ? seat.summary : "";
        if (p.run != null && (seat.panel == Panel.REWARD || seat.panel == Panel.NONE))
            message = p.run.rewardHint(seat);
        else if (!seat.challenge.equals(EMPTY)) {
            if (seat.panel == Panel.PARTY || seat.panel == Panel.PORTAL)
                message = profiles.challengeName(seat.challenge);
            else if (seat.panel == Panel.ROUTE || seat.panel == Panel.TRAVEL)
                message = profiles.challengeName(seat.challenge) + (seat.challengeFailed ? " · нарушено" : " · в силе");
        }
        return new View(request, p.revision, party, run, panel,
                outcome && result == Result.OK ? seat.outcome : result, message, options);
    }
    private void guard(Party party, Runnable action) {
        try { action.run(); } catch (RuntimeException error) { fault(party, error); }
    }
    private void fault(Party party, RuntimeException error) {
        LogUtils.getLogger().error("Last Citadel rejected invalid content or failed operation", error);
        if (party != null && party.run != null) party.run.end(false, Result.FAILED);
    }
}
