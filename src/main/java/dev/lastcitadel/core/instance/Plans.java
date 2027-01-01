package dev.lastcitadel.core.instance;

import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.Contract.NodeType;
import dev.lastcitadel.api.WorldContentManifest;
import dev.lastcitadel.core.Rules;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import java.util.SplittableRandom;
import static dev.lastcitadel.api.Contract.SCHEMA;
import static dev.lastcitadel.api.WorldContentManifest.*;

/** Pure geometry. Boxes use inclusive minima and exclusive maxima. */
public final class Plans {
    private Plans() {}
    public static final int RADIUS = 240;
    public record Box(Point min, Point max) {
        public boolean overlaps(Box b) {
            return min.x() < b.max.x() && max.x() > b.min.x() && min.y() < b.max.y() && max.y() > b.min.y()
                    && min.z() < b.max.z() && max.z() > b.min.z();
        }
        public boolean contains(Point p) {
            return p.x() >= min.x() && p.x() < max.x() && p.y() >= min.y() && p.y() < max.y()
                    && p.z() >= min.z() && p.z() < max.z();
        }
    }
    public record Plan(Point origin, List<PlacedRoom> rooms) {
        public Plan {
            rooms = List.copyOf(rooms);
            if (rooms.isEmpty()) throw new IllegalArgumentException("Empty plan");
        }
        public List<Marker> markers() { return rooms.stream().flatMap(r -> r.markers().stream()).toList(); }
        public Marker spawnMarker() {
            return rooms.getFirst().markers().stream().filter(m -> m.type() == MarkerType.SPAWN)
                    .findFirst().orElseThrow();
        }
        public Point spawn() { return spawnMarker().at(); }

        /** Markers here already include both the room rotation and the arena offset. */
        public Point entryTarget() {
            if (rooms.size() > 1) return rooms.get(1).min();
            var first = rooms.getFirst();
            var target = switch (first.template().role()) {
                case LOBBY -> MarkerType.PORTAL;
                case CHEST -> MarkerType.CHEST;
                default -> MarkerType.MERCHANT;
            };
            return first.markers().stream().filter(m -> m.type() == target)
                    .findFirst().map(Marker::at).orElse(first.min());
        }

        public boolean contains(Point p) { return rooms.stream().anyMatch(r -> bounds(r).contains(p)); }
    }

    public static void validate(WorldContentManifest world) {
        if (world == null || world.schema() != SCHEMA || world.worldId() == null || world.lobby() == null
                || world.lobby().role() != Role.LOBBY || world.rooms().isEmpty() || world.rooms().size() > 256)
            throw new IllegalArgumentException("Invalid world manifest");
        validate(world.lobby());
        for (var room : world.rooms()) {
            if (room.role() == Role.LOBBY) throw new IllegalArgumentException("Duplicate lobby");
            validate(room);
        }
    }

    public static void validate(RoomTemplate room) {
        Point s = room.size();
        boolean tidewatch = TidewatchLobby.STRUCTURE.equals(room.structure());
        if (tidewatch && (room.role() != Role.LOBBY || !TidewatchLobby.SIZE.equals(s) || !room.doors().isEmpty()))
            bad(room, "B-R01 must be the complete standalone lobby");
        int max = room.role() == Role.LOBBY ? 128 : 64;
        if (room.role() == null || room.structure() == null || s.x() < 3 || s.y() < 3 || s.z() < 3
                || (!tidewatch && (s.x() > max || s.z() > max || s.y() > 48)) || room.doors().size() > 12
                || room.markers().size() > 128 || room.tags().size() > 32) bad(room, "dimensions / limits");
        var markers = new HashSet<MarkerType>();
        for (var m : room.markers()) {
            if (!standing(m.at(), s) || m.type() == null || m.tag() == null || m.tag().length() > 128)
                bad(room, "marker " + m);
            markers.add(m.type());
        }
        if (room.doors().size() != new HashSet<>(room.doors()).size()) bad(room, "duplicate doorway");
        for (Door d : room.doors()) {
            if (d.socket() == null || d.socket().isBlank() || d.socket().length() > 64 || !standing(d.at(), s)
                    || !switch (d.face()) {
                        case NORTH -> d.at().z() == 0;
                        case EAST -> d.at().x() == s.x() - 1;
                        case SOUTH -> d.at().z() == s.z() - 1;
                        case WEST -> d.at().x() == 0;
                    }) bad(room, "doorway " + d);
        }
        if (room.role() == Role.START || room.role() == Role.BATTLE || room.role() == Role.OBJECTIVE
                || room.role() == Role.CONNECTOR) {
            if (room.doors().isEmpty()) bad(room, "no doorway");
        }
        if ((room.role() == Role.CONNECTOR || room.role() == Role.BATTLE) && room.doors().size() < 2)
            bad(room, "no onward door");
        Set<MarkerType> required = switch (room.role()) {
            case LOBBY -> Set.of(MarkerType.SPAWN, MarkerType.PORTAL, MarkerType.BARRACKS, MarkerType.ARMORY,
                    MarkerType.TRAINING, MarkerType.TAVERN, MarkerType.RELICS, MarkerType.TAILOR, MarkerType.CHALLENGES);
            case START -> Set.of(MarkerType.SPAWN);
            case BATTLE -> Set.of(MarkerType.ENEMY);
            case OBJECTIVE -> Set.of(MarkerType.OBJECTIVE);
            case MINIBOSS, FINAL_BOSS -> Set.of(MarkerType.ENEMY, MarkerType.OBJECTIVE);
            case MERCHANT -> Set.of(MarkerType.SPAWN, MarkerType.MERCHANT);
            case REST -> Set.of(MarkerType.SPAWN, MarkerType.REST);
            case CHEST -> Set.of(MarkerType.SPAWN, MarkerType.CHEST);
            case EVENT -> Set.of(MarkerType.SPAWN, MarkerType.EVENT);
            default -> Set.of();
        };
        if (!markers.containsAll(required)) bad(room, "missing a required marker " + required);
    }
    private static void bad(RoomTemplate room, String what) {
        throw new IllegalArgumentException(room.structure() + " (" + room.role() + ") " + what);
    }
    private static boolean standing(Point p, Point s) {
        return p != null && p.x() >= 0 && p.x() < s.x() && p.z() >= 0 && p.z() < s.z()
                && p.y() > 0 && p.y() < s.y() - 1;
    }

    public static Box bounds(PlacedRoom p) {
        var s = p.template().size();
        return new Box(p.min(), p.min().plus(p.rotation() % 2 == 0 ? s : new Point(s.z(), s.y(), s.x())));
    }
    public static Point rotate(Point p, Point size, int turns) {
        return switch (turns) {
            case 0 -> p;
            case 1 -> new Point(size.z() - 1 - p.z(), p.y(), p.x());
            case 2 -> new Point(size.x() - 1 - p.x(), p.y(), size.z() - 1 - p.z());
            case 3 -> new Point(p.z(), p.y(), size.x() - 1 - p.x());
            default -> throw new IllegalArgumentException("Invalid rotation");
        };
    }
    public static Door door(PlacedRoom room, Door d) {
        Face f = Face.values()[(d.face().ordinal() + room.rotation()) % 4];
        return new Door(d.socket(), f, room.min().plus(rotate(d.at(), room.template().size(), room.rotation())));
    }
    public static Point outward(Face f) {
        return switch (f) {
            case NORTH -> new Point(0, 0, -1);
            case EAST -> new Point(1, 0, 0);
            case SOUTH -> new Point(0, 0, 1);
            case WEST -> new Point(-1, 0, 0);
        };
    }
    private static PlacedRoom place(RoomTemplate room, Point min, int turns) {
        return new PlacedRoom(room, min, turns, room.markers().stream()
                .map(m -> new Marker(m.type(), min.plus(rotate(m.at(), room.size(), turns)), m.tag())).toList());
    }

    public static Plan lobby(WorldContentManifest world, Point origin) {
        validate(world);
        return new Plan(origin, List.of(place(world.lobby(), origin, 0)));
    }

    /** A guarded scene is self-contained. Older reward rooms follow B's short clearance layout. */
    public static Plan approach(WorldContentManifest world, Point origin, NodeType kind, long seed, Rules rules) {
        if (!kind.chest() && kind != NodeType.MERCHANT) throw new IllegalArgumentException("Unexpected approach " + kind);
        var scene = dungeon(world, origin, kind, seed, rules, false);
        var action = kind.chest() ? MarkerType.CHEST : MarkerType.MERCHANT;
        if (scene.markers().stream().filter(m -> m.type() == action).count() != 1)
            throw new IllegalArgumentException("Expected one station for " + kind);
        if (scene.markers().stream().anyMatch(m -> m.type() == MarkerType.ENEMY)) return scene;
        return dungeon(world, origin, NodeType.BATTLE, seed, rules, true);
    }

    public static Plan dungeon(WorldContentManifest world, Point origin, NodeType kind, long seed,
                               Rules rules, boolean shortRun) {
        validate(world);
        var random = new SplittableRandom(seed);
        Role last = switch (kind) {
            case MERCHANT -> Role.MERCHANT;
            case REST -> Role.REST;
            case EVENT -> Role.EVENT;
            case BATTLE -> Role.OBJECTIVE;
            case MINIBOSS -> Role.MINIBOSS;
            case FINAL_BOSS -> Role.FINAL_BOSS;
            default -> Role.CHEST;
        };
        var scenes = new ArrayList<>(world.rooms().stream().filter(t -> t.role() == last).toList());
        if (kind.chest()) {
            var specific = scenes.stream().filter(t -> t.tags().contains(kind.name().toLowerCase(java.util.Locale.ROOT))).toList();
            if (!specific.isEmpty()) scenes = new ArrayList<>(specific);
            else scenes.removeIf(t -> t.tags().stream().anyMatch(tag -> tag.startsWith("chest_")));
        }
        if (scenes.isEmpty()) throw new IllegalArgumentException("Missing role " + last);
        if (!kind.combat() || (kind != NodeType.BATTLE && scenes.stream().noneMatch(s -> !s.doors().isEmpty()))) {
            RoomTemplate scene = scenes.get(random.nextInt(scenes.size()));
            Plan plan = new Plan(origin, List.of(place(scene, origin, random.nextInt(4))));
            plan.spawn();
            return plan;
        }
        int count = shortRun ? 3 : random.nextInt(rules.minRooms(), rules.maxRooms() + 1);
        var pool = new ArrayList<List<RoomTemplate>>();
        for (int i = 0; i < count; i++) {
            Role role = i == 0 ? Role.START : i == count - 1 ? last : Role.BATTLE;
            boolean connector = i >= 2 && i % 2 == 0 && role == Role.BATTLE;
            var options = new ArrayList<>(world.rooms().stream()
                    .filter(t -> t.role() == role || (connector && t.role() == Role.CONNECTOR)).toList());
            if (options.isEmpty()) throw new IllegalArgumentException("Missing role " + role);
            shuffle(options, random);
            pool.add(options);
        }
        var result = new ArrayList<PlacedRoom>();
        Budget budget = new Budget(rules.placementAttempts());
        for (var start : pool.getFirst()) {
            if (budget.left < 1) break;
            result.add(place(start, origin, random.nextInt(4)));
            if (extend(origin, result, pool, random, budget)) return new Plan(origin, result);
            result.removeLast();
        }
        throw new IllegalArgumentException("No connected non-overlapping layout within placement budget");
    }

    private static final class Budget {
        int left;
        Budget(int left) { this.left = left; }
    }
    private static boolean extend(Point origin, List<PlacedRoom> path, List<List<RoomTemplate>> pool,
                                  SplittableRandom random, Budget budget) {
        if (path.size() == pool.size()) return true;
        var last = path.getLast();
        var exits = new ArrayList<>(last.template().doors());
        shuffle(exits, random);
        var candidates = new ArrayList<>(pool.get(path.size()));
        candidates.sort(java.util.Comparator.comparing(t -> t.structure().equals(last.template().structure())));
        for (var local : exits) {
            Door exit = door(last, local);
            Point at = exit.at().plus(outward(exit.face()));
            if (path.stream().anyMatch(p -> bounds(p).contains(at))) continue;
            for (var next : candidates) {
                var entrances = new ArrayList<>(next.doors());
                shuffle(entrances, random);
                for (var in : entrances) {
                    if (--budget.left < 0) return false;
                    if (!in.socket().equals(exit.socket())) continue;
                    int r = (exit.face().ordinal() + 6 - in.face().ordinal()) % 4;
                    var off = rotate(in.at(), next.size(), r);
                    Point min = at.plus(new Point(-off.x(), -off.y(), -off.z()));
                    var room = place(next, min, r);
                    Box box = bounds(room);
                    if (Math.abs(min.x() - origin.x()) > RADIUS || Math.abs(min.z() - origin.z()) > RADIUS
                            || box.max().x() - origin.x() > RADIUS || box.max().z() - origin.z() > RADIUS
                            || min.y() < 1 || box.max().y() > 250 || path.stream().anyMatch(p -> box.overlaps(bounds(p))))
                        continue;
                    path.add(room);
                    if (extend(origin, path, pool, random, budget)) return true;
                    path.removeLast();
                }
            }
        }
        return false;
    }

    private static <T> void shuffle(List<T> values, SplittableRandom random) {
        for (int i = values.size() - 1; i > 0; i--) java.util.Collections.swap(values, i, random.nextInt(i + 1));
    }
}
