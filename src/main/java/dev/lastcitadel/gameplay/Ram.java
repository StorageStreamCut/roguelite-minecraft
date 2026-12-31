package dev.lastcitadel.gameplay;

import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.gameplay.Hero.WARRIOR;

/** Swept shield in the original facing direction. Only actual forward travel extends the hit area. */
final class Ram {
    private final Set<UUID> struck = new HashSet<>();
    private final Vec3 start, forward;
    private final long until;
    private double distance;
    private double previous;

    Ram(Vec3 start, Vec3 forward, long now) {
        this.start = start;
        this.forward = forward;
        until = now + WARRIOR.ticks("ramTicks");
    }

    boolean advance(Vec3 feet, long now) {
        var offset = feet.subtract(start);
        double along = offset.dot(forward);
        if (now >= until || along < distance - .25 || along > WARRIOR.value("travel")
                || offset.subtract(forward.scale(along)).lengthSqr() > 2.25) return false;
        previous = distance;
        distance = Math.max(distance, along);
        return true;
    }

    boolean contact(UUID id, Vec3 feet) {
        var delta = feet.subtract(start);
        double along = delta.dot(forward);
        double reach = WARRIOR.value("reach");
        double width = WARRIOR.value("width");
        return along >= previous && along <= distance + reach
                && delta.subtract(forward.scale(along)).lengthSqr() <= width*width && struck.add(id);
    }

    Vec3 direction() { return forward; }
}
