package dev.lastcitadel.gameplay.tavern;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.phys.Vec3;

/** Walkable lanes surveyed in B-R01 4941b54, in world space (workshop origin already added).
 * Furniture, the TAVERN interaction and both door leaves stay exactly as exported. */
public final class FloorPlan {
    private FloorPlan() {}

    public enum Zone { BAR, KITCHEN, TABLES, HEARTH, GALLERY, TERRACE, BRIDGE_DOOR }

    public enum Place {
        COUNTER(Zone.BAR, -5.57, 30.40, -90),
        TAPS(Zone.BAR, -5.59, 26.55, -78),
        LEDGER(Zone.BAR, -7.80, 28.95, 92),
        HATCH(Zone.KITCHEN, -9.52, 34.52, 87),
        APRON(Zone.BAR, -8.14, 31.52, -76),
        POT(Zone.KITCHEN, -14.48, 24.65, 84),
        BOARD(Zone.KITCHEN, -12.56, 27.40, 90),
        STOVE(Zone.KITCHEN, -12.42, 31.52, 102),
        SERVE(Zone.KITCHEN, -12.48, 33.52, -84),
        BREAD(Zone.KITCHEN, -8.42, 34.58, 103),
        TABLE(Zone.TABLES, 1.99, 32.37, -87),
        STOOL(Zone.BAR, -3.155, 81, 31.30, -120, true),
        HIGH_SEAT(Zone.BAR, -3.12, 81, 27.63, -71, true),
        CUP(Zone.BAR, -2.92, 29.65, 90),
        FIRE(Zone.HEARTH, -1.26, 35.95, -18),
        BENCH(Zone.TABLES, 2.62, 29.68, 17),
        THREAD(Zone.TABLES, 4.5, 81, 23.10, 180, true),
        CLOTH(Zone.BAR, -2.64, 25.91, 80),
        DRY(Zone.HEARTH, 1.64, 35.83, 33),
        ARCH(Zone.BRIDGE_DOOR, 1.82, 19.93, 162),
        DOOR(Zone.BRIDGE_DOOR, -2.18, 23.6, 32),
        PORCH(Zone.BRIDGE_DOOR, -.44, 15.58, -4),
        OATHS(Zone.GALLERY, -6.54, 87, 25.82, 84, false),
        BALCONY(Zone.GALLERY, -3.45, 87, 20.60, -26, false),
        RAIL(Zone.GALLERY, 4.56, 87, 21.23, -10, false),
        PERCH(Zone.GALLERY, 9.10, 87, 25.5, 90, true),
        LANTERN(Zone.TERRACE, 10.44, 87, 18.52, 125, false),
        LOOKOUT(Zone.TERRACE, 12.35, 87, 15.35, -101, false),
        SONG(Zone.TERRACE, 10.67, 87, 14.63, -67, false);

        public final Zone zone;
        public final Vec3 feet;
        public final float yaw;
        public final boolean seat;

        Place(Zone zone, double x, double z, float yaw) { this(zone, x, 81, z, yaw, false); }
        Place(Zone zone, double x, double y, double z, float yaw, boolean seat) {
            this.zone = zone;
            this.feet = new Vec3(x, y, z);
            this.yaw = yaw;
            this.seat = seat;
        }
    }

    /** Arc-length sampling gives a continuous stride even as the route turns a corner. */
    public static final class Path {
        private final Vec3[] points;
        private final double[] distances;
        public final double length;

        private Path(List<Vec3> nodes) {
            points = nodes.toArray(Vec3[]::new);
            distances = new double[points.length];
            for (int i = 1; i < points.length; i++)
                distances[i] = distances[i - 1] + points[i - 1].distanceTo(points[i]);
            length = distances[points.length - 1];
        }

        public Vec3 at(double distance) {
            if (distance <= 0) return points[0];
            for (int i = 1; i < points.length; ++i) {
                if (distance < distances[i])
                    return points[i - 1].lerp(points[i],
                            (distance - distances[i - 1]) / (distances[i] - distances[i - 1]));
            }
            return points[points.length - 1];
        }

        public float heading(double distance) {
            return yaw(at(distance - .56), at(distance + .56));
        }
    }

    public static float yaw(Vec3 a, Vec3 b) {
        return (float) Math.toDegrees(Math.atan2(a.x - b.x, b.z - a.z));
    }

    private static Vec3 floor(double x, double z) { return new Vec3(x, 81, z); }
    private static Vec3 loft(double x, double z) { return new Vec3(x, 87, z); }
    private static final Path[][] PATHS = lanes();
    public static Path between(Place from, Place to) { return PATHS[from.ordinal()][to.ordinal()]; }

    private static Path[][] lanes() {
        var g = new Lanes();
        var till = floor(-6.75, 30.4);
        var casks = floor(-6.78, 26.54);
        var hatch = floor(-7.20, 33.50);
        var kitchen = floor(-12.50, 33.54);
        g.link(Place.COUNTER.feet, till, casks, Place.TAPS.feet);
        g.link(casks, Place.LEDGER.feet, till, hatch, floor(-9.45, 33.38), kitchen);
        g.link(floor(-9.45, 33.38), Place.HATCH.feet);
        g.link(Place.APRON.feet, till);
        g.link(Place.APRON.feet, hatch);
        g.link(hatch, Place.BREAD.feet);
        g.link(kitchen, Place.SERVE.feet);
        g.link(kitchen, Place.STOVE.feet, Place.BOARD.feet, floor(-12.55, 24.67), Place.POT.feet);

        var south = floor(-2.10, 33.52);
        var rug = floor(-1.25, 30.55);
        var center = floor(-1.25, 26.32);
        var north = floor(.46, 21.42);
        var table = floor(.54, 32.00);
        var aisle = floor(1.27, 29.56);
        g.link(hatch, south, rug, center, north, floor(.46, 18.70), floor(.46, 16.28), Place.PORCH.feet);
        g.link(north, Place.ARCH.feet);
        g.link(north, Place.DOOR.feet, center, Place.CLOTH.feet);
        g.link(center, Place.HIGH_SEAT.feet);
        g.link(Place.HIGH_SEAT.feet, floor(-2.28, 29.0), rug, Place.STOOL.feet);
        g.link(Place.CLOTH.feet, center, floor(-2.28, 29.0), Place.CUP.feet, rug);
        g.link(Place.CUP.feet, floor(-2.15, 30.75), Place.STOOL.feet);
        g.link(south, floor(-1.56, 34.38), floor(.55, 35.20), Place.DRY.feet);
        g.link(floor(-1.56, 34.38), Place.FIRE.feet);
        g.link(south, table, Place.TABLE.feet);
        g.link(table, aisle, floor(2.16, 23.04), floor(3.47, 22.33), Place.THREAD.feet);
        g.link(aisle, Place.BENCH.feet);
        g.link(aisle, rug, table);
        g.link(Place.DRY.feet, table);
        g.link(north, floor(3.47, 22.33));

        // The one public stair runs south above z=26..31. Never cut across its railing.
        var landing = loft(7.54, 21.40);
        g.link(north, floor(7.40, 21.42), floor(9.49, 23.6), floor(9.49, 25.8),
                new Vec3(9.49, 81.75, 26.5), new Vec3(9.49, 86.75, 31.5),
                loft(9.49, 31.96), loft(9.49, 32.48), loft(6.43, 32.48), loft(6.43, 26.57),
                loft(7.54, 26.50), landing);
        g.link(landing, Place.RAIL.feet, Place.BALCONY.feet, loft(-6.54, 20.6), Place.OATHS.feet);
        g.link(landing, loft(9.60, 20.6), loft(9.60, 15.48), loft(10.68, 15.48), Place.LOOKOUT.feet);
        g.link(loft(10.68, 15.48), Place.SONG.feet);
        g.link(loft(9.60, 20.6), Place.LANTERN.feet, loft(9.60, 15.48));
        g.link(loft(7.54, 26.50), Place.PERCH.feet);
        return g.paths();
    }

    /** Compute the small static graph once. In particular no per-tick path search or block edits. */
    private static final class Lanes {
        final List<Vec3> points = new ArrayList<>();
        final List<int[]> links = new ArrayList<>();

        void link(Vec3... line) {
            int last = -1;
            for (Vec3 point : line) {
                if (!points.contains(point)) points.add(point);
                int next = points.indexOf(point);
                if (last >= 0) links.add(new int[]{last, next});
                last = next;
            }
        }

        Path[][] paths() {
            int n = points.size();
            int[][] next = new int[n][n];
            double[][] cost = new double[n][n];
            for (int i = 0; i < n; i++) {
                java.util.Arrays.fill(cost[i], Double.POSITIVE_INFINITY);
                cost[i][i] = 0;
            }
            for (int[] link : links) {
                int i = link[0], j = link[1];
                next[i][j] = j;
                next[j][i] = i;
                cost[i][j] = cost[j][i] = points.get(i).distanceTo(points.get(j));
            }
            for (int k = 0; k < n; k++) for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) {
                if (cost[i][k] + cost[k][j] < cost[i][j]) {
                    cost[i][j] = cost[i][k] + cost[k][j];
                    next[i][j] = next[i][k];
                }
            }
            Place[] places = Place.values();
            Path[][] result = new Path[places.length][places.length];
            for (Place from : places) for (Place to : places) {
                int i = points.indexOf(from.feet), j = points.indexOf(to.feet);
                if (i < 0 || j < 0 || !Double.isFinite(cost[i][j])) throw new IllegalStateException(from + " → " + to);
                var path = new ArrayList<Vec3>();
                path.add(points.get(i));
                while (i != j) {
                    i = next[i][j];
                    path.add(points.get(i));
                }
                result[from.ordinal()][to.ordinal()] = new Path(path);
            }
            return result;
        }
    }
}
