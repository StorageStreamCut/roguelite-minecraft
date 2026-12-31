package dev.lastcitadel.gameplay;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.phys.Vec3;

/** Immutable ground footprint locked at wind-up. The client draws exactly these server coordinates. */
public record Threat(Shape shape, List<Vec3> points, double radius, double cosine, long start, int duration) {
    public enum Shape { CIRCLES, SWEEP, CHARGE }

    public Threat {
        points = List.copyOf(points);
        if (points.isEmpty() || points.size() > 4 || shape != Shape.CIRCLES && points.size() != 2
                || points.stream().anyMatch(p -> !Double.isFinite(p.lengthSqr())))
            throw new IllegalArgumentException("Invalid attack footprint");
        Balance.range("radius", radius, .1, 32);
        Balance.range("cosine", cosine, 0, 1);
        Balance.range("duration", duration, 1, 200);
    }

    static Threat circles(List<Vec3> centers, double radius, long start, int ticks) {
        return new Threat(Shape.CIRCLES, centers, radius, 0, start, ticks);
    }

    static Threat sweep(Vec3 center, Vec3 direction, double radius, double cosine, long start, int ticks) {
        return new Threat(Shape.SWEEP, List.of(center, direction.multiply(1,0,1).normalize()), radius, cosine, start, ticks);
    }

    static Threat charge(Vec3 from, Vec3 to, double width, long start, int ticks) {
        return new Threat(Shape.CHARGE, List.of(from, to), width, 0, start, ticks);
    }

    public float progress(long tick, float partial) {
        return Math.clamp(((tick - start) + partial) / duration, 0f, 1f);
    }

    boolean contains(Vec3 feet) {
        Vec3 first = points.getFirst();
        return switch (shape) {
            case CIRCLES -> points.stream().anyMatch(center -> inside(center, feet, radius));
            case SWEEP -> {
                Vec3 flat = feet.subtract(first).multiply(1,0,1);
                yield inside(first, feet, radius) && (flat.lengthSqr() < 1e-8 || flat.normalize().dot(points.getLast()) >= cosine);
            }
            case CHARGE -> touches(first, points.getLast(), feet, radius);
        };
    }

    static boolean touches(Vec3 from, Vec3 to, Vec3 feet, double radius) {
        var line = to.subtract(from).multiply(1,0,1);
        double t = line.lengthSqr() == 0 ? 0 : Math.clamp(feet.subtract(from).dot(line)/line.lengthSqr(), 0, 1);
        return inside(from.lerp(to, t), feet, radius);
    }

    private static boolean inside(Vec3 at, Vec3 feet, double radius) {
        return Math.abs(at.y-feet.y) <= 1.5 && feet.subtract(at).horizontalDistanceSqr() <= radius*radius;
    }

    // Only sent at the start and end of an attack, via this mob's built-in entity data.
    CompoundTag encode() {
        var tag = new CompoundTag();
        tag.putInt("shape", shape.ordinal());
        tag.putInt("count", points.size());
        for (int i=0; i<points.size(); i++) {
            Vec3 v = points.get(i);
            tag.putDouble("x"+i, v.x);
            tag.putDouble("y"+i, v.y);
            tag.putDouble("z"+i, v.z);
        }
        tag.putDouble("radius",radius);
        tag.putDouble("cosine",cosine);
        tag.putLong("start",start);
        tag.putInt("duration",duration);
        return tag;
    }

    static Threat decode(CompoundTag tag) {
        int count = tag.getInt("count"), shape = tag.getInt("shape");
        if (count < 1 || count > 4 || shape < 0 || shape >= Shape.values().length) return null;
        var points = new ArrayList<Vec3>();
        for (int i=0; i<count; i++)
            points.add(new Vec3(tag.getDouble("x"+i), tag.getDouble("y"+i), tag.getDouble("z"+i)));
        return new Threat(Shape.values()[shape],points,tag.getDouble("radius"),tag.getDouble("cosine"),
                tag.getLong("start"), tag.getInt("duration"));
    }
}
