package dev.lastcitadel.gameplay.tavern;

import java.nio.charset.StandardCharsets;
import java.util.UUID;
import static dev.lastcitadel.gameplay.tavern.FloorPlan.Place.*;

/** Only F-R01. One stable identity per person, including Stefa who has no static marker. */
public enum Role {
    HOLT("innkeeper", 10.6305, 1, 29, COUNTER, TAPS, LEDGER, HATCH, COUNTER, TAPS, COUNTER, HATCH),
    YARA("cook", 12.35, .949, 10, STOVE, SERVE, APRON, BOARD, POT, STOVE, SERVE, BOARD),
    FEB("guest", 12.35, .973, 19, TABLE, HIGH_SEAT, CUP, TABLE, FIRE, STOOL),
    DAL("minstrel", 12.35, .939, 16, BALCONY, RAIL, SONG, RAIL, PERCH, BALCONY, OATHS),
    ORIK("watchman", 11.975, 1, 5, ARCH, DRY, BREAD, LANTERN, LOOKOUT, LANTERN),
    STEFA("weaver", 11.3035, 1, 3, PORCH, DOOR, CLOTH, BENCH, THREAD, BENCH, CLOTH, DOOR);

    public static final String PREFIX = "lastcitadel:npc/copper_star/";
    public final String tag;
    public final UUID uuid;
    public final double stride;
    final int initial;
    final FloorPlan.Place[] route;

    Role(String tag, double hip, double scale, int initial, FloorPlan.Place... route) {
        this.tag = tag;
        this.uuid = UUID.nameUUIDFromBytes((PREFIX + tag).getBytes(StandardCharsets.UTF_8));
        this.stride = 17.2 * (hip / 12.35) * scale / 16;
        this.initial = initial;
        this.route = route;
    }

    public String npcId() { return PREFIX + tag; }
    public boolean hasMug() { return this == HOLT || this == FEB; }

    static Role of(String id) {
        for (var role : values()) if (role.npcId().equals(id)) return role;
        throw new IllegalArgumentException("Unexpected F-R01 speaker " + id);
    }
}
