package dev.lastcitadel.workshop;

import java.util.ArrayList;
import java.util.Collections;
import java.util.Comparator;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.PriorityQueue;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.Shapes;

/** A* on half-block centres using the actual server block shapes. No flight, block breaking or jumping. */
final class Routes {
    private static final Point SPAWN = new Point(1, 83, -47);
    private static final double STEP = 0.6;
    private static final double DROP = 1.0;
    private static final int[][] DIR = {{1,0},{-1,0},{0,1},{0,-1}};

    private record Point(int x2, double y, int z2) {
        double x() { return x2 * .5; }
        double z() { return z2 * .5; }
        BlockPos feet() { return BlockPos.containing(x(), y, z()); }
        AABB body() { return new AABB(x()-.3, y, z()-.3, x()+.3, y+1.8, z()+.3); }
        double distance(BlockPos goal) {
            return Math.abs(x()-goal.getX()-.5) + Math.abs(z()-goal.getZ()-.5);
        }
    }

    private record Node(Point point, int cost, double estimate, Node prev) {}

    static void survey(ServerLevel world) {
        Routes paths = new Routes(world);
        if (!paths.clear(SPAWN.body())) throw new IllegalStateException("Spawn obstructed");
        paths.walk("street", 17,83,-45);
        paths.walk("harbour", 35,80,-8);
        paths.walk("inn", 0,79,3);
        paths.walk("hearth", 0,81,23);
        paths.walk("tavern", -3,81,30);
        paths.walk("training", -37,83,-30);
        paths.walk("hall", 0,88,-87);
        paths.walk("gate", 0,90,-104);
    }

    private final ServerLevel level;
    private final Map<Point, List<Point>> edges = new HashMap<>();

    private Routes(ServerLevel level) { this.level = level; }

    private boolean clear(AABB box) { return !level.getBlockCollisions(null, box).iterator().hasNext(); }

    private List<Point> steps(Point from) {
        var next = new ArrayList<Point>();
        for (var dir : DIR) {
            var shifted = new Point(from.x2 + dir[0], from.y, from.z2 + dir[1]);
            if (Math.abs(shifted.x()) > 60 || shifted.z() < -110 || shifted.z() > 42) continue;
            AABB test = shifted.body().move(0,STEP,0);
            double down = -STEP-DROP-.001;
            double offset = Shapes.collide(Direction.Axis.Y, test,
                    level.getBlockCollisions(null, test.expandTowards(0,down,0)), down);
            if (offset <= down + .00001) continue;
            double y = Math.rint((test.minY + offset) * 4096) / 4096;
            if (y < 77 || y > 94 || y > from.y+STEP+.00001 || y < from.y-DROP-.00001) continue;
            var dest = new Point(shifted.x2, y, shifted.z2);
            if (!level.getFluidState(dest.feet()).isEmpty()) continue;
            double top = Math.max(y, from.y);
            // Up, horizontal sweep, down. Each segment includes the player's full width and headroom.
            if (clear(from.body().expandTowards(0,top-from.y,0))
                    && clear(from.body().move(0,top-from.y,0).expandTowards(dir[0]*.5,0,dir[1]*.5))
                    && clear(dest.body().expandTowards(0,top-y,0))) next.add(dest);
        }
        return next;
    }

    private void walk(String name, int x, int y, int z) {
        var goal = new BlockPos(x,y,z);
        var best = new HashMap<Point,Integer>();
        var open = new PriorityQueue<Node>(Comparator.comparingDouble(Node::estimate).thenComparingInt(n -> -n.cost));
        open.add(new Node(SPAWN, 0, 0, null));
        best.put(SPAWN, 0);
        Node found = null;
        while (!open.isEmpty() && best.size() < 15000) {
            Node n = open.remove();
            var point = n.point;
            if (n.cost != best.get(point)) continue;
            if (point.distance(goal) == 0 && Math.abs(y-point.y) < .61) {
                found = n;
                break;
            }
            for (var move : edges.computeIfAbsent(point, this::steps)) {
                if (best.getOrDefault(move, Integer.MAX_VALUE) <= n.cost+1) continue;
                best.put(move, n.cost+1);
                open.add(new Node(move, n.cost+1, n.cost+1+move.distance(goal)*2, n));
            }
        }
        if (found == null) throw new IllegalStateException("No walking path to " + name + " " + best.size());
        var samples = new ArrayList<Integer>();
        var sky = new ArrayList<Integer>();
        double rise = 0, drop = 0;
        for (Node n = found; n != null; n = n.prev) {
            samples.add(level.getBrightness(LightLayer.BLOCK, n.point.feet()));
            sky.add(level.getBrightness(LightLayer.SKY, n.point.feet()));
            if (n.prev != null) {
                rise = Math.max(rise, n.point.y - n.prev.point.y);
                drop = Math.max(drop, n.prev.point.y - n.point.y);
            }
        }
        Collections.sort(samples);
        System.out.println("BR05 PATH " + name + " length=" + found.cost*.5 + " rise=" + rise + " drop=" + drop
                + " block=" + samples.getFirst() + "/" + samples.get(samples.size()/2) + "/" + samples.getLast()
                + " sky=" + Collections.min(sky) + "/" + Collections.max(sky) + " to=" + found.point.feet());
    }
}
