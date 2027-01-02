package dev.lastcitadel.gameplay.tavern;

import dev.lastcitadel.gameplay.tavern.DialogueBook.Entry;
import dev.lastcitadel.gameplay.tavern.DialogueBook.Turn;
import dev.lastcitadel.gameplay.tavern.FloorPlan.Zone;
import java.util.*;
import java.util.function.Predicate;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.gameplay.tavern.DialogueBook.BOOK;
import static dev.lastcitadel.gameplay.tavern.FloorPlan.Place.*;
import static dev.lastcitadel.gameplay.tavern.Role.*;

/** One shared floor for speech. Listeners can enter mid-conversation; the server never replays
 * earlier turns for them. Approach records live only while a visitor is in the tavern. */
final class Conversations {
    record Visitor(UUID id, Vec3 eye, Predicate<Vec3> visible, Vec3 look) {
        Visitor(UUID id, Vec3 eye, Predicate<Vec3> visible) { this(id, eye, visible, Vec3.ZERO); }
    }
    private static final class Contact {
        final Deque<Long> visits = new ArrayDeque<>();
        boolean inside;
        long blockedSince = -1;
        boolean warned;
    }
    private static final class Visit {
        final Map<Role, Contact> contacts = new EnumMap<>(Role.class);
        final Map<String, Long> ready = new HashMap<>();
        final Map<Role, String> previous = new EnumMap<>(Role.class);
        long quietUntil, nextClick, nextReply;
    }

    private final EnumMap<Role, Routine> people;
    private final Random random;
    private final Random personal;
    private final Map<Role, Long> greeted = new EnumMap<>(Role.class);
    private final Map<UUID, Visit> visitors = new HashMap<>();
    private final Map<String, Integer> variants = new HashMap<>();
    private final Map<String, Long> ready = new HashMap<>();
    private final Map<Role, Long> voice = new EnumMap<>(Role.class);
    private final Map<String, Integer> rounds = new HashMap<>();
    private final Set<Role> cast = EnumSet.noneOf(Role.class);
    private String previous = "";
    private Entry exchange;
    private int turn;
    private long nextLine, nextStory, nextVoice, chimeUntil, nextApproach;
    private long now;

    Conversations(EnumMap<Role, Routine> people, long seed) {
        this.people = people;
        this.random = new Random(seed);
        this.personal = new Random(~seed);
    }

    void update(long tick, List<Visitor> audience) {
        now = tick;
        if (exchange != null && now >= nextLine) advance();
        if (now % 5 != 0) return;
        visitors.keySet().removeIf(id -> audience.stream().noneMatch(v -> v.id().equals(id)));
        for (Visitor visitor : audience) approach(visitor);
        if (exchange == null && now >= nextStory && now >= nextVoice && now % 20 == 0) chooseStory();
    }

    /** Empty optional = repeated input. An empty line is silence and still permits Holt's menu.
     * This path never sets a gesture, a seat, inDialogue, a scene deadline or the ambient RNG. */
    Optional<String> reply(long tick, UUID player, Role role) {
        var visit = visitors.computeIfAbsent(player, id -> new Visit());
        if (tick < visit.nextClick) return Optional.empty();
        visit.nextClick = tick + 12;
        long quiet = tick + 20L * BOOK.rules.npcGlobalCooldownSec();
        visit.quietUntil = Math.max(visit.quietUntil, quiet);
        var actor = people.get(role);
        if (tick < visit.nextReply || tick < greeted.getOrDefault(role, 0L)
                || actor.inDialogue || actor.gesture.active(tick) && actor.gesture.speaking())
            return Optional.of("");

        visit.nextReply = quiet;
        var warm = warm(role);
        var neutral = BOOK.entries.get("greet_" + role.tag + "_neutral");
        boolean friendly = visit.ready.getOrDefault(warm.id(), 0L) <= tick;
        boolean plain = visit.ready.getOrDefault(neutral.id(), 0L) <= tick;
        if (!friendly && !plain) return Optional.of("");
        Entry response = !plain || friendly && actor.free(tick)
                && personal.nextDouble() * (warm.weight() + neutral.weight()) < warm.weight() ? warm : neutral;
        if (role != HOLT && personal.nextDouble() < Math.max(BOOK.rules.defaultNoReactionChance(),
                response.noReactionChance())) {
            visit.nextReply = tick + 20L * BOOK.entries.get("player_no_reaction").cooldownSec();
            return Optional.of("");
        }
        var variants = response.turns().getFirst().variants();
        int i = personal.nextInt(variants.size());
        if (variants.get(i).equals(visit.previous.get(role))) i = (i + 1) % variants.size();
        String words = variants.get(i);
        visit.previous.put(role, words);
        visit.ready.put(response.id(), tick + 20L * response.cooldownSec());
        return Optional.of(words);
    }

    private static Entry warm(Role role) {
        String suffix = switch (role) {
            case HOLT -> "ok";
            case DAL -> "wry";
            default -> "friendly";
        };
        return BOOK.entries.get("greet_" + role.tag + "_" + suffix);
    }

    private boolean available(Entry entry) {
        if (ready.getOrDefault(entry.id(), 0L) > now) return false;
        return switch (entry.repeatLimit()) {
            case "no_consecutive_same_scene" -> !entry.id().equals(previous);
            case "max_once_per_cycle" -> rounds.getOrDefault(entry.id(), -1) != people.get(entry.turns().getFirst().role()).rounds;
            default -> true;
        };
    }

    private boolean roomFor(Role speaker) {
        if (now < voice.getOrDefault(speaker, 0L)) return false;
        var point = people.get(speaker).feet(now);
        int count = 0;
        for (var p : people.values()) {
            if (p.gesture.active(now) && p.gesture.speaking()
                    && point.closerThan(p.feet(now), BOOK.rules.bubbleCapRadiusBlocks())) ++count;
        }
        return count < BOOK.rules.maxConcurrentBubblesInRadius();
    }

    private boolean at(Role role, Zone zone) { return people.get(role).place().zone == zone; }
    private boolean close(Role a, Role b) {
        return people.get(a).feet(now).closerThan(people.get(b).feet(now), BOOK.rules.listenRadiusBlocks());
    }

    private boolean triggered(String id) {
        var cook = people.get(YARA);
        var guest = people.get(FEB);
        var weaver = people.get(STEFA);
        return switch (id) {
            case "dlg_door_draft" -> weaver.place() == DOOR && now - weaver.arrived < 260
                    && close(HOLT, STEFA) && close(FEB, HOLT);
            case "dlg_wet_wood" -> at(HOLT, Zone.KITCHEN) && at(YARA, Zone.KITCHEN) && close(HOLT, YARA);
            case "dlg_fish_and_cloth" -> at(STEFA, Zone.TABLES) && at(FEB, Zone.TABLES) && close(STEFA, FEB);
            case "dlg_lute_and_guard" -> at(DAL, Zone.GALLERY) && (at(ORIK, Zone.TERRACE) || at(ORIK, Zone.HEARTH))
                    && close(DAL, ORIK);
            case "dlg_holt_chime_music" -> now < chimeUntil && at(HOLT, Zone.BAR);
            case "dlg_bread_for_guard" -> people.get(ORIK).place() == BREAD && close(YARA, ORIK);
            case "dlg_supper_reminder" -> cook.place() == SERVE && now - cook.arrived > 120 && close(HOLT, YARA);
            case "dlg_stool_fixed" -> guest.stoolFixed && guest.place() == TABLE && now - guest.arrived > 70;
            case "chore_weaver_idle" -> at(STEFA, Zone.TABLES) && now - weaver.arrived > 145;
            case "chore_innkeeper_idle" -> at(HOLT, Zone.BAR) && now - people.get(HOLT).arrived > 150;
            default -> false;
        };
    }

    private void chooseStory() {
        Entry best = null;
        for (var e : BOOK.entries.values()) {
            if (e.category().startsWith("player_") || !available(e) || !triggered(e.id())) continue;
            if (best != null && best.priority() >= e.priority()) continue;
            if (e.turns().stream().anyMatch(t -> !people.get(t.role()).free(now)
                    || (t.other() != null && !people.get(t.other()).free(now)))) continue;
            if (!roomFor(e.turns().getFirst().role())) continue;
            best = e;
        }
        if (best == null || best.priority() == 0 && random.nextDouble() > .17) return;
        exchange = best;
        turn = 0;
        for (var t : best.turns()) {
            cast.add(t.role());
            if (t.other() != null) cast.add(t.other());
        }
        for (Role r : cast) people.get(r).inDialogue = true;
        if (best.id().equals("dlg_stool_fixed")) people.get(FEB).stoolFixed = false;
        advance();
    }

    private void advance() {
        if (turn == exchange.turns().size()) {
            for (Role r : cast) people.get(r).inDialogue = false;
            cast.clear();
            previous = exchange.id();
            if (previous.equals("dlg_lute_and_guard") && random.nextDouble() < .6) chimeUntil = now + 240;
            nextStory = now + random.nextInt(45, 99);
            exchange = null;
            return;
        }
        Turn line = exchange.turns().get(turn);
        if (!roomFor(line.role())) {
            nextLine = now + 5;
            return;
        }
        Routine actor = people.get(line.role());
        Routine other = line.other() == null ? null : people.get(line.other());
        speak(exchange, turn++, other == null ? null : other.feet(now));
        if (other != null)
            other.gesture = new Gesture(Gesture.Kind.LISTEN, now, actor.gesture.ticks(), "", look(other, actor.feet(now)));
        nextLine = actor.gesture.end() + (turn == exchange.turns().size() ? 0 : BOOK.gap(random));
    }

    private float look(Routine actor, Vec3 point) {
        if (point == null) return 0;
        return Mth.clamp(Mth.wrapDegrees(FloorPlan.yaw(actor.feet(now), point) - actor.motion.yaw()), -46, 46);
    }

    private void speak(Entry entry, int number, Vec3 target) {
        Turn line = entry.turns().get(number);
        Routine actor = people.get(line.role());
        String key = entry.id() + "/" + number;
        int previousChoice = variants.getOrDefault(key, -1);
        int choices = line.variants().size();
        int choice = random.nextInt(choices);
        if (BOOK.rules.noImmediateRepeatVariant() && previousChoice == choice)
            choice = (choice + 1 + random.nextInt(choices - 1)) % choices;
        variants.put(key, choice);
        String words = line.variants().get(choice);
        boolean wave = entry.category().equals("player_greeting");
        actor.gesture = new Gesture(wave ? Gesture.Kind.GREET : Gesture.Kind.TALK, now,
                BOOK.duration(words), words, look(actor, target));
        if (number == 0) {
            ready.put(entry.id(), now + 20L * entry.cooldownSec());
            rounds.put(entry.id(), actor.rounds);
        }
        voice.put(actor.role, now + 20L * BOOK.rules.npcGlobalCooldownSec());
        nextVoice = actor.gesture.end() + BOOK.gap(random);
    }

    private void approach(Visitor visitor) {
        var visit = visitors.computeIfAbsent(visitor.id(), id -> new Visit());
        Role best = null;
        Entry response = null;
        double nearest = BOOK.rules.playerGreetRadiusBlocks();
        for (Routine actor : people.values()) {
            Role role = actor.role;
            Contact c = visit.contacts.computeIfAbsent(role, id -> new Contact());
            Vec3 head = actor.feet(now).add(0, 1.48, 0);
            double distance = head.distanceTo(visitor.eye());
            if (distance > BOOK.rules.playerGreetRadiusBlocks() + 1) {
                c.inside = false;
                c.blockedSince = -1;
                c.warned = false;
                continue;
            }
            if (distance > BOOK.rules.playerGreetRadiusBlocks() || !actor.motion.settled()
                    || !visitor.visible().test(head)) {
                c.blockedSince = -1;
                continue;
            }

            boolean entered = !c.inside;
            if (entered) {
                c.inside = true;
                while (!c.visits.isEmpty() && now - c.visits.getFirst() > 1200) c.visits.removeFirst();
                c.visits.addLast(now);
            }
            float angle = Math.abs(Mth.wrapDegrees(FloorPlan.yaw(head, visitor.eye()) - actor.motion.yaw()));
            boolean blocks = role == ORIK && (at(ORIK, Zone.BRIDGE_DOOR) || at(ORIK, Zone.TERRACE))
                    && distance < 2.2 && angle < 45;
            if (blocks && c.blockedSince < 0) c.blockedSince = now;
            if (!blocks) c.blockedSince = -1;
            boolean warn = blocks && !c.warned && now - c.blockedSince >= 80;
            if (warn) c.warned = true;
            if ((!entered && !warn) || visit.quietUntil > now || now < nextVoice || now < nextApproach
                    || distance > nearest || !roomFor(role)) continue;
            // Leave a deliberate face-to-face approach for the player's own click.
            if (!actor.free(now) || !warn && visitor.look().dot(head.subtract(visitor.eye()).normalize()) > .97)
                continue;

            Entry e = response(actor, visitor.eye(), distance, angle, c.visits.size(), warn);
            if (e != null && available(e)) {
                best = role;
                response = e;
                nearest = distance;
            }
        }
        if (best == null) return;
        // Four people entering together get one roll, including when the result is silence.
        nextApproach = now + 20L * BOOK.rules.npcGlobalCooldownSec();
        double ignore = exchange != null ? BOOK.rules.noReactionDuringDialogueChance()
                : Math.max(BOOK.rules.defaultNoReactionChance(),
                        response.noReactionChance() == null ? 0 : response.noReactionChance());
        if (random.nextDouble() < ignore) {
            visit.quietUntil = now + 20L * BOOK.entries.get("player_no_reaction").cooldownSec();
            return;
        }
        greeted.put(best, nextApproach);
        speak(response, 0, visitor.eye());
        visit.quietUntil = now + 20L * BOOK.rules.npcGlobalCooldownSec();
    }

    private Entry response(Routine actor, Vec3 eye, double distance, float angle, int visits, boolean warn) {
        Role role = actor.role;
        String rare = switch (role) {
            case HOLT -> visits >= 3 && at(HOLT, Zone.BAR) ? "greet_innkeeper_grumpy" : null;
            case YARA -> angle > 115 && distance < 2 && actor.place() == STOVE ? "greet_cook_busy" : null;
            case ORIK -> warn ? "greet_watchman_cold" : null;
            case STEFA -> distance < 1.5 && angle > 90 && !actor.motion.sitting() ? "greet_weaver_prickly" : null;
            default -> null;
        };
        if (rare != null) {
            Entry entry = BOOK.entries.get(rare);
            if (random.nextDouble() < entry.weight() && available(entry)) return entry;
            if (warn || role == HOLT) return null;
        }
        if (role == DAL && eye.closerThan(new Vec3(-7.5, 88.5, 26.5), 3)) return BOOK.entries.get("dlg_oaths_glance");
        String prefix = "greet_" + role.tag + "_";
        Entry warm = warm(role);
        Entry neutral = BOOK.entries.get(prefix + "neutral");
        if (role == STEFA && distance < 2 || role == YARA && angle > 100) return neutral;
        if (!available(warm)) return neutral;
        if (!available(neutral)) return warm;
        return random.nextDouble() * (warm.weight() + neutral.weight()) < warm.weight() ? warm : neutral;
    }
}
