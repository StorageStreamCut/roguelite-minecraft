package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.WorldContentManifest;
import java.util.*;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

/** Geometry and markers are exported together by tools/kingdom_rooms.py. */
final class Kingdom {
    private static final WorldContentManifest WORLD = load();

    static WorldContentManifest manifest() { return WORLD; }

    private record Blueprint(String name, Role role, Point size, List<Door> doors,
                             List<Marker> markers, Set<String> tags) {
        RoomTemplate template() {
            return new RoomTemplate(id("kingdom/" + name), role, size, doors, markers, tags);
        }
    }

    private static WorldContentManifest load() {
        var rooms = new ArrayList<RoomTemplate>();
        var names = new HashSet<String>();
        var roles = EnumSet.noneOf(Role.class);
        RoomTemplate lobby = null;
        for (var entry : Balance.load("rooms", Blueprint[].class)) {
            if (entry.name() == null || !entry.name().matches("[a-z0-9_]+") || !names.add(entry.name()))
                throw new IllegalArgumentException("Invalid or duplicate room " + entry.name());
            var room = entry.template();
            roles.add(room.role());
            if (room.role() == Role.LOBBY) {
                if (lobby != null) throw new IllegalArgumentException("Duplicate lobby");
                lobby = room;
            } else rooms.add(room);
        }
        if (!roles.equals(EnumSet.allOf(Role.class)))
            throw new IllegalArgumentException("Missing rooms for " + EnumSet.complementOf(roles));
        return new WorldContentManifest(SCHEMA, KINGDOM, lobby, rooms);
    }
}
