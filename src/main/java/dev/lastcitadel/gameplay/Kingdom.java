package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.WorldContentManifest;
import java.util.*;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

final class Kingdom {
    static WorldContentManifest manifest() {
        var rooms = new ArrayList<RoomTemplate>();
        for (Role role : Role.values()) {
            switch (role) {
                case LOBBY -> {}
                case START -> rooms.add(room(role,"gate",6));
                case MERCHANT -> rooms.add(room(role,"market",6));
                case FINAL_BOSS, MINIBOSS -> rooms.add(room(role,"throne",10));
                case OBJECTIVE -> rooms.add(room(role,"altar",8));
                default -> rooms.add(room(role,"hall",7));
            }
        }
        return new WorldContentManifest(SCHEMA, KINGDOM, room(Role.LOBBY,"court",12), rooms);
    }

    private static RoomTemplate room(Role role, String path, int r) {
        List<Marker> marks = new ArrayList<>();
        marks.add(new Marker(MarkerType.SPAWN, new Point(2,1,r),""));
        marks.add(new Marker(MarkerType.PORTAL, new Point(2*r-2,1,r),""));
        if (role == Role.LOBBY) {
            int i = 0;
            for (var type : List.of(MarkerType.BARRACKS, MarkerType.ARMORY, MarkerType.TRAINING,
                    MarkerType.TAVERN, MarkerType.RELICS, MarkerType.TAILOR, MarkerType.CHALLENGES, MarkerType.EXIT)) {
                marks.add(new Marker(type,new Point(3+6*(i%4),1,i<4 ? 4 : 20),""));
                i++;
            }
        } else {
            var action = switch (role) {
                case MERCHANT -> MarkerType.MERCHANT;
                case CHEST -> MarkerType.CHEST;
                case REST -> MarkerType.REST;
                case EVENT -> MarkerType.EVENT;
                default -> MarkerType.OBJECTIVE;
            };
            marks.add(new Marker(action,new Point(r,1,r),""));
            if (role == Role.EVENT) {
                for (int x : new int[]{r+3,r-3}) for (int z : new int[]{r-3,r+3})
                    marks.add(new Marker(MarkerType.ENEMY,new Point(x,1,z),"trial"));
            }
            if (role == Role.OBJECTIVE) {
                marks.add(new Marker(MarkerType.OBJECTIVE,new Point(r-3,1,r+3),"west"));
                marks.add(new Marker(MarkerType.OBJECTIVE,new Point(r+3,1,r-3),"east"));
            }
            marks.add(new Marker(MarkerType.SOUL,new Point(r,1,r-3),""));
            if (Set.of(Role.BATTLE, Role.OBJECTIVE, Role.MINIBOSS, Role.FINAL_BOSS).contains(role))
                marks.add(new Marker(MarkerType.ENEMY,new Point(r+2,1,r+2),""));
        }
        return new RoomTemplate(id("kingdom/"+path), role, new Point(2*r+1,7,2*r+1),
                role == Role.LOBBY ? List.of() : List.of(new Door("hall",Face.WEST,new Point(0,1,r)),
                new Door("hall",Face.EAST,new Point(2*r,1,r))),marks,Set.of("kingdom"));
    }
}
