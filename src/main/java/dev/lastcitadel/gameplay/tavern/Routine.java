package dev.lastcitadel.gameplay.tavern;

import dev.lastcitadel.gameplay.tavern.FloorPlan.Place;
import java.util.EnumMap;
import java.util.Random;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.gameplay.tavern.FloorPlan.Place.*;
import static dev.lastcitadel.gameplay.tavern.Motion.Kind.*;

/** An independent route clock for one resident. A conversation may extend a stop, never
 * interrupt an approach, a drink or a transfer of weight. No schedule depends on dayTime. */
final class Routine {
    final Role role;
    private final Random random;
    private int index;
    private long leave;
    private long nextChore;
    private Place destination;
    private Place reserved;
    Motion motion;
    Gesture gesture = Gesture.NONE;
    long arrived;
    boolean inDialogue;
    boolean stoolFixed;
    int rounds;

    Routine(Role role, long now, long seed) {
        this.role = role;
        random = new Random(seed);
        motion = Motion.rest(role.route[0], now);
        arrived = now;
        leave = now + 20L * role.initial + random.nextInt(20, 155);
        nextChore = now + random.nextInt(40, 108);
    }

    Place place() { return motion.from(); }
    Vec3 feet(double now) { return motion.feet(role, now); }
    boolean free(long now) { return destination == null && motion.settled() && !inDialogue && !gesture.active(now); }

    void advance(long now, EnumMap<Place, Role> seats) {
        if (motion.end() > now) return;
        switch (motion.kind()) {
            case REST, SEATED -> {
                if (now < leave) return;
                if (destination != null) {
                    turnOrGo(now, motion.yaw());
                    return;
                }
                if (!free(now)) return;
                if (motion.kind() == SEATED) {
                    motion = anchored(STAND_UP, now, Motion.SIT);
                    return;
                }
                choose(now, seats);
                if (destination != null) turnOrGo(now, motion.yaw());
            }
            case STAND_UP -> {
                seats.remove(reserved, role);
                reserved = null;
                motion = Motion.rest(place(), now);
            }
            case TURN -> turnOrGo(now, motion.yaw() + motion.sweep());
            case WALK -> motion = new Motion(STOP, place(), destination, now, Motion.STOP, 0, 0);
            case STOP -> {
                float course = motion.facing(role, now);
                motion = Motion.rest(destination, now);
                destination = null;
                turnOrGo(now, course);
            }
            case SIT_DOWN -> {
                motion = anchored(SEATED, now, 0);
                arrived = now;
                if (role == Role.FEB) stoolFixed = true;
            }
        }
    }

    /** Yield at a stop before two routes cross. All stationary places lie off other
     * people's lanes, so the first walker can always finish, even in a one-block passage. */
    void giveWay(long now, Iterable<Routine> others) {
        if (motion.kind() != WALK || motion.start() != now) return;
        for (var other : others) {
            var path = other.motion;
            if (other == this || path.kind() != WALK && path.kind() != STOP) continue;
            long through = Math.min(motion.end() + Motion.STOP, path.end() + Motion.STOP);
            for (long t = now; t <= through; t += 2) {
                if (!project(t).closerThan(other.project(t), .89)) continue;
                motion = new Motion(REST, place(), place(), now, 0, motion.yaw(), 0);
                leave = now + random.nextInt(13, 29);
                return;
            }
        }
    }

    private Vec3 project(long tick) {
        if (motion.kind() != WALK || tick < motion.end()) return feet(tick);
        return new Motion(STOP, place(), destination, motion.end(), Motion.STOP, 0, 0).feet(role, tick);
    }

    private Motion anchored(Motion.Kind kind, long now, int ticks) {
        return new Motion(kind, place(), place(), now, ticks, place().yaw, 0);
    }

    private void choose(long now, EnumMap<Place, Role> seats) {
        int next = (index + 1) % role.route.length;
        // A shorter errand sometimes replaces the detour. The next visit still has its own clock.
        if (next != 0 && next + 1 < role.route.length && random.nextFloat() < .18f
                && role.route[next + 1] != place() && !role.route[next].seat) ++next;
        Place wanted = role.route[next];
        if (wanted.seat && seats.putIfAbsent(wanted, role) != null) {
            leave = now + 40 + random.nextInt(40);
            return;
        }
        if (wanted.seat) reserved = wanted;
        destination = wanted;
        if (next == 0) rounds++;
        index = next;
    }

    private void turnOrGo(long now, float angle) {
        float target = destination == null ? place().yaw : FloorPlan.between(place(), destination).heading(0);
        if (Math.abs(Mth.wrapDegrees(target - angle)) > 2) {
            motion = Motion.turn(place(), angle, target, now);
        } else if (destination != null) {
            motion = Motion.walk(role, place(), destination, now);
        } else {
            arrived = now;
            int seconds = switch (place()) {
                case PORCH -> 10;
                case BREAD, HATCH, SERVE, BENCH, RAIL, LANTERN -> 23;
                case COUNTER, STOOL, HIGH_SEAT, THREAD, OATHS, STOVE -> 30;
                default -> 18;
            };
            leave = now + Math.max(100, 20 * seconds + random.nextInt(-160, 181));
            nextChore = now + random.nextInt(47, 105);
            motion = place().seat ? anchored(SIT_DOWN, now, Motion.SIT) : Motion.rest(place(), now);
        }
    }

    void work(long now) {
        if (!free(now) || now < nextChore) return;
        nextChore = now + random.nextInt(149, 290);
        if (role.hasMug()) {
            boolean sip = role == Role.FEB ? random.nextInt(4) != 0 : random.nextBoolean();
            gesture = new Gesture(sip ? Gesture.Kind.SIP : Gesture.Kind.TOAST, now, sip ? 59 : 39, "", 0);
        } else if (role == Role.YARA && (place() == POT || place() == BOARD || place() == STOVE)) {
            gesture = new Gesture(Gesture.Kind.LADLE, now, random.nextInt(86, 154), "", 0);
        } else if (role == Role.ORIK && place() == LOOKOUT) {
            gesture = new Gesture(Gesture.Kind.WATCH, now, 124, "", 0);
        } else {
            gesture = new Gesture(Gesture.Kind.LISTEN, now, 60, "", random.nextFloat(-26, 26));
        }
    }
}
