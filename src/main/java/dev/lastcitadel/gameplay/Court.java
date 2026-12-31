package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Contract.Option;
import dev.lastcitadel.api.Gameplay.Tier;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.api.WorldContentManifest.Point;
import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.api.WorldContentManifest.MarkerType.*;

/** B's local court layout. The placed lobby is translated by A, never at a hardcoded world position. */
public final class Court {
    private static final List<Marker> MARKERS = Kingdom.manifest().lobby().markers();
    public static final List<Marker> PEOPLE = MARKERS.stream().filter(m -> m.type() == NPC).toList();
    private static final List<BlockPos> STATIONS = MARKERS.stream()
            .filter(m -> m.type() != SPAWN && m.type() != NPC).map(m -> pos(m.at())).toList();
    public static final BlockPos TROPHY = marker(RELICS).offset(3, 3, 2);
    public static final BlockPos TRAINER = marker(TRAINING);
    public static final List<BlockPos> TARGETS = List.of(TRAINER.offset(-4, 1, -2),
            TRAINER.offset(-4, 1, 0), TRAINER.offset(-4, 1, 2));

    private Court() {}

    public static BlockPos pos(Point p) { return new BlockPos(p.x(), p.y(), p.z()); }

    public static BlockPos marker(MarkerType type) {
        return MARKERS.stream().filter(m -> m.type() == type).map(m -> pos(m.at())).findFirst().orElseThrow();
    }

    /** Stops at either end of the arcade to turn. Each client uses the same server game time. */
    private static double patrol(long tick, float partial) {
        double t = Math.floorMod(tick, 480) + partial;
        if (t >= 240) return 11 - Math.min(22, (t - 240) / 10);
        return -11 + Math.min(22, t / 10);
    }

    public static Vec3 feet(Marker m, long tick, float partial) {
        var base = Vec3.atBottomCenterOf(pos(m.at()));
        return switch (m.tag()) {
            case "guard_e" -> base.add(0, 0, patrol(tick, partial));
            case "guard_w" -> base.add(0, 0, -patrol(tick, partial));
            default -> base;
        };
    }

    /** The Keeper's list from A includes ordinary weapons but hides locked relics. */
    public static boolean trophy(List<Option> options) {
        return options.stream().map(o -> Gear.find(o.id()))
                .anyMatch(g -> g != null && g.tier == Tier.UNIQUE);
    }

    /** Infer the translation from tracked station hitboxes. Ignore incomplete or ambiguous layouts. */
    public static Optional<BlockPos> locate(Set<BlockPos> visible) {
        if (visible.size() < 4) return Optional.empty();
        var counts = new HashMap<BlockPos, Integer>();
        for (var hit : visible) for (var station : STATIONS)
            counts.merge(hit.subtract(station), 1, Integer::sum);
        int best = Collections.max(counts.values());
        if (best < 4 || Collections.frequency(counts.values(), best) != 1) return Optional.empty();
        return counts.entrySet().stream().filter(e -> e.getValue() == best).map(Map.Entry::getKey).findFirst();
    }
}
