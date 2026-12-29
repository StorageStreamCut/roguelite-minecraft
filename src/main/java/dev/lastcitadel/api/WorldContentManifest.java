package dev.lastcitadel.api;

import java.util.List;
import java.util.Set;
import net.minecraft.resources.ResourceLocation;

/** Coordinates are local to the NBT template before rotation. Doors sit on the outer face at feet height. */
public record WorldContentManifest(int schema, ResourceLocation worldId, RoomTemplate lobby,
                                   List<RoomTemplate> rooms) {
    public WorldContentManifest { rooms = List.copyOf(rooms); }

    public enum Role { LOBBY, START, BATTLE, CONNECTOR, OBJECTIVE, MERCHANT, REST, CHEST, EVENT, MINIBOSS, FINAL_BOSS }
    public enum MarkerType {
        SPAWN, ENEMY, OBJECTIVE, MERCHANT, REST, CHEST, EVENT, PORTAL, BARRACKS, ARMORY, TRAINING,
        TAVERN, RELICS, TAILOR, CHALLENGES, NPC, EXIT, SOUL
    }
    public enum Face { NORTH, EAST, SOUTH, WEST }

    public record Point(int x, int y, int z) {
        public Point plus(Point p) { return new Point(x + p.x, y + p.y, z + p.z); }
    }
    public record Door(String socket, Face face, Point at) {}
    public record Marker(MarkerType type, Point at, String tag) {}
    public record RoomTemplate(ResourceLocation structure, Role role, Point size, List<Door> doors,
                               List<Marker> markers, Set<String> tags) {
        public RoomTemplate {
            doors = List.copyOf(doors);
            markers = List.copyOf(markers);
            tags = Set.copyOf(tags);
        }
    }
    /** Rotation is clockwise in quarter turns. Markers in a placed room are absolute. */
    public record PlacedRoom(RoomTemplate template, Point min, int rotation, List<Marker> markers) {
        public PlacedRoom { markers = List.copyOf(markers); }
    }
}
