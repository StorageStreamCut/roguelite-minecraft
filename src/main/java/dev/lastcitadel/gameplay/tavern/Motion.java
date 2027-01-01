package dev.lastcitadel.gameplay.tavern;

import dev.lastcitadel.gameplay.tavern.FloorPlan.Place;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/** The server publishes a segment, not a stream of animation frames. A late viewer samples
 * the same walk, chair and heading from the level clock, independently of client tickCount. */
public record Motion(Kind kind, Place from, Place to, long start, int ticks, float yaw, float sweep) {
    public enum Kind { REST, TURN, WALK, STOP, SIT_DOWN, SEATED, STAND_UP }
    public static final int SIT = 30, STOP = 13, TURN = 20;

    static Motion rest(Place place, long now) {
        return new Motion(Kind.REST, place, place, now, 0, place.yaw, 0);
    }

    static Motion walk(Role role, Place from, Place to, long now) {
        var path = FloorPlan.between(from, to);
        double run = path.length - role.stride / 4;
        return new Motion(Kind.WALK, from, to, now, Math.max(1, (int) Math.round(18 * run / role.stride)),
                path.heading(0), 0);
    }

    public boolean sitting() { return kind == Kind.SIT_DOWN || kind == Kind.SEATED || kind == Kind.STAND_UP; }
    public boolean settled() { return kind == Kind.REST || kind == Kind.SEATED; }
    public long end() { return start + ticks; }
    public double progress(double clock) { return Math.clamp((clock - start) / Math.max(ticks, 1), 0, 1); }

    private double distance(Role role, double clock) {
        var path = FloorPlan.between(from, to);
        double brake = role.stride / 4;
        if (kind == Kind.WALK) return (path.length - brake) * progress(clock);
        // D-R03 stops on the right support. Decelerate over the first .45 s, then settle.
        double left = 1 - Math.clamp((clock - start) / 9, 0, 1);
        return path.length - brake * left * left;
    }

    public double walkSeconds(Role role, double clock) {
        double remaining = (FloorPlan.between(from, to).length - role.stride / 4) * (1 - progress(clock));
        double cycles = -remaining / role.stride;
        return .9 * (cycles - Math.floor(cycles));
    }

    public Vec3 feet(Role role, double clock) {
        return switch (kind) {
            case WALK, STOP -> FloorPlan.between(from, to).at(distance(role, clock));
            default -> from.feet;
        };
    }

    public float facing(Role role, double clock) {
        if (kind == Kind.WALK || kind == Kind.STOP)
            return FloorPlan.between(from, to).heading(distance(role, clock));
        if (kind == Kind.TURN) {
            double u = Math.clamp((progress(clock) - .12) / .65, 0, 1);
            return yaw + sweep * (float) (u * u * (3 - 2 * u));
        }
        return yaw;
    }

    static Motion turn(Place at, float facing, float target, long now) {
        float angle = Mth.wrapDegrees(target - facing);
        // A long reversal takes several planted steps, never a 180° spin on a single foot.
        int steps = (int) Math.ceil(Math.abs(angle) / 60);
        return new Motion(Kind.TURN, at, at, now, TURN, facing, angle / Math.max(1, steps));
    }

    CompoundTag pack() {
        var t = new CompoundTag();
        t.putByte("kind", (byte)kind.ordinal());
        t.putByte("from", (byte)from.ordinal());
        t.putByte("to", (byte)to.ordinal());
        t.putLong("start", start);
        t.putInt("ticks", ticks);
        t.putFloat("yaw", yaw);
        t.putFloat("sweep", sweep);
        return t;
    }

    static Motion unpack(CompoundTag t) {
        return new Motion(Kind.values()[t.getByte("kind")], Place.values()[t.getByte("from")],
                Place.values()[t.getByte("to")], t.getLong("start"), t.getInt("ticks"),
                t.getFloat("yaw"), t.getFloat("sweep"));
    }
}
