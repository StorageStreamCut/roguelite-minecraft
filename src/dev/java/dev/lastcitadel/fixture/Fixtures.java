package dev.lastcitadel.fixture;

import dev.lastcitadel.api.WorldContentManifest;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

public final class Fixtures {
    private Fixtures() {}
    public static RoomTemplate room(Role role) {
        String name = role == Role.START ? "start" : role == Role.OBJECTIVE ? "goal" : "middle";
        List<Marker> markers = new ArrayList<>();
        markers.add(new Marker(MarkerType.SPAWN, new Point(2, 1, 4), ""));
        markers.add(new Marker(MarkerType.PORTAL, new Point(6, 1, 4), ""));
        markers.add(new Marker(MarkerType.ENEMY, new Point(5, 1, 5), ""));
        markers.add(new Marker(MarkerType.SOUL, new Point(5, 1, 2), ""));
        markers.add(new Marker(switch (role) {
            case MERCHANT -> MarkerType.MERCHANT;
            case REST -> MarkerType.REST;
            case CHEST -> MarkerType.CHEST;
            case EVENT -> MarkerType.EVENT;
            default -> MarkerType.OBJECTIVE;
        }, new Point(4, 1, 4), ""));
        return new RoomTemplate(id("fixture/" + name), role, new Point(9, 5, 9),
                List.of(new Door("hall", Face.WEST, new Point(0, 1, 4)),
                        new Door("hall", Face.EAST, new Point(8, 1, 4))), markers, Set.of("fixture"));
    }

    public static WorldContentManifest manifest() {
        var markers = new ArrayList<Marker>();
        markers.add(new Marker(MarkerType.SPAWN, new Point(10, 1, 10), ""));
        var stations = List.of(MarkerType.PORTAL, MarkerType.BARRACKS, MarkerType.ARMORY, MarkerType.TRAINING,
                MarkerType.TAVERN, MarkerType.RELICS, MarkerType.TAILOR, MarkerType.CHALLENGES, MarkerType.EXIT);
        for (int i = 0; i < stations.size(); i++) {
            double angle = 2 * Math.PI * i / stations.size();
            markers.add(new Marker(stations.get(i), new Point(10 + (int) Math.round(7 * Math.sin(angle)),
                    1, 10 + (int) Math.round(7 * Math.cos(angle))), ""));
        }
        var lobby = new RoomTemplate(id("fixture/lobby"), Role.LOBBY, new Point(21, 5, 21),
                List.of(), markers, Set.of("fixture"));
        var rooms = new ArrayList<RoomTemplate>();
        for (Role role : Role.values()) if (role != Role.LOBBY) rooms.add(room(role));
        return new WorldContentManifest(SCHEMA, KINGDOM, lobby, rooms);
    }
}
