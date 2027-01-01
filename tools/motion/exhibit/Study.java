package dev.lastcitadel.exhibit;

import dev.lastcitadel.client.animation.ClassFigure;
import dev.lastcitadel.client.animation.ClassFigure.Layer;
import java.util.ArrayList;
import java.util.List;

/** A shot list for the isolated gallery. All time codes are in seconds of film. */
record Study(String hero, String title, int tint, int direction, double walkStride, double runStride,
             double height, double idleAngle, double duration, List<Beat> beats) implements Film {
    static final double TRACK = 2.35, RUN = 4.48, JUMP = 6.60, FRONT = 8.06, HURT = 8.34;
    static final int FOV = 31;

    record Beat(double start, String clip, String label, double angle, double height, double lead) {}

    static final Study[] FILMS = {
        new Study("warrior", "ВОИН", 0xFFE39578, 1, .90625, 1.525, 3.89, 15, 15.48, List.of(
                new Beat(9.46, "sweep", "Боковой удар", 3, 4.34, 0),
                new Beat(11.13, "cleave", "Удар сверху", 52, 4.45, .52),
                new Beat(13.13, "guard", "Блок щитом", -27, 4.18, -.19))),
        new Study("ranger", "СЛЕДОПЫТ", 0xFFA9D79A, 1, 1.05, 1.78125, 2.91, -9, 14.15, List.of(
                new Beat(9.46, "draw", "Натяжение лука", -47, 3.08, -.39),
                new Beat(11.03, "loose", "Выстрел", -60, 3.08, -.39),
                new Beat(12.37, "stab", "Выпад с кинжалом", -54, 3.06, -.45))),
        new Study("mage", "МАГ", 0xFFCAB2FF, -1, .825, 1.3875, 3.52, -3, 14.53, List.of(
                new Beat(9.46, "staff", "Удар посохом", 46, 4.21, .36),
                new Beat(11.16, "cast", "Чтение заклинания", -43, 3.87, -.35))),
        new Study("priest", "ЖРЕЦ", 0xFFFFDA85, -1, .7875, 1.35, 2.90, 2, 15.94, List.of(
                new Beat(9.46, "invoke", "Призыв света", -21, 3.04, -.44),
                new Beat(11.18, "blessing", "Благословение", 18, 3.61, -.29)))
    };

    record Frame(double seconds, double x, double y, double z, float facing, double cameraX,
                 double cameraY, double cameraZ, float cameraYaw, float pitch, String label,
                 String action, double phase, boolean hit) {}

    static double rise(double t, double start, double end) {
        double f = Math.clamp((t - start) / (end - start), 0, 1);
        return f * f * (3 - 2 * f);
    }

    /** Integral of rise. A planted foot and the tracking camera use the same stride distance. */
    private static double distance(double t, double start, double end) {
        if (t <= start) return 0;
        if (t >= end) return t - (end + start) * .5;
        double f = (t - start) / (end - start);
        return (end - start) * f * f * f * (1 - .5 * f);
    }

    private static double length(ClassFigure figure, String name) {
        return figure.clip(name).lengthInSeconds();
    }

    private static Layer layer(String name, double time, double weight) {
        return new Layer(name, Math.max(0, Math.round(1000 * time)), (float) Math.clamp(weight, 0, 1));
    }

    @Override public Frame pose(ClassFigure figure, double t) {
        List<Layer> layers = new ArrayList<>();
        String label = "Ожидание", action = "idle";
        double phase = 0, x = .5, y = 0, z = .5, facing = 0, main = 0;
        double angle = idleAngle + 9 - 18 * rise(t, -.45, TRACK + .6);
        double span = height + .15 - .23 * rise(t, -.62, TRACK + .75);
        double lead = switch (hero) {
            case "priest" -> -.36;
            case "warrior", "mage" -> -.16;
            default -> 0;
        };
        double center = 0;
        float pitch = 5;
        if (t >= TRACK && t < FRONT) {
            double walk = length(figure, "walk"), run = length(figure, "run");
            double jump = length(figure, "jump"), landing = JUMP + .72 * jump;
            double moving = rise(t, TRACK, TRACK + .38);
            double sprint = rise(t, RUN, RUN + .47);
            double spring = rise(t, JUMP - .13, JUMP + .10);
            double settle = rise(t, JUMP + .81 * jump, JUMP + jump);
            double step = distance(t, TRACK, TRACK + .38);
            double fast = distance(t, RUN, RUN + .47);
            double stop = distance(t, landing - .09, landing + .19);
            double cycle = (step - fast) / walk + fast / run;
            double travel = walkStride * (step - fast) / walk + runStride * (fast - stop) / run;
            double u = Math.clamp(((t - JUMP) / jump - .20) / .52, 0, 1);
            y = 4 * u * (1 - u);
            x += direction * (travel - 4.1);
            facing = direction * 90;
            main = moving - settle;
            layers.add(layer("walk", walk * cycle, moving - sprint));
            layers.add(layer("run", run * cycle, sprint - spring));
            layers.add(layer("jump", t - JUMP, spring - settle));
            double wide = rise(t, JUMP - .68, JUMP + .31) - rise(t, landing - .12, landing + .45);
            span = height + .25 + 1.02 * wide;
            center = .09 * wide;
            angle = direction * (52 + 22 * rise(t, TRACK - .8, JUMP) - 13 * rise(t, JUMP, FRONT + .15));
            if (hero.equals("warrior")) angle = 37 + 13 * rise(t, TRACK, JUMP);
            lead = direction * (.27 + .15 * sprint);
            label = t < RUN + .21 ? "Ходьба" : t < JUMP ? "Бег" : "Прыжок";
            action = t < RUN + .21 ? "walk" : t < JUMP ? "run" : "jump";
        } else if (t >= FRONT) {
            angle = -13 + 19 * rise(t, FRONT - .34, 9.67);
            span = height + .12;
            label = "Получение урона";
            action = "hurt";
            if (t >= HURT && t < HURT + length(figure, "hurt")) {
                layers.add(layer("hurt", t - HURT, 1));
            }
            Beat beat = null;
            for (Beat candidate : beats) if (t >= candidate.start) beat = candidate;
            if (beat != null) {
                double local = t - beat.start;
                action = beat.clip;
                label = beat.label;
                double len = length(figure, action);
                phase = local / len;
                double start = action.equals("loose") ? 1 : rise(local, 0, .13);
                double end = action.equals("draw") ? 0 : rise(local, len - .15, len);
                main = start - end;
                layers.add(layer(action, local, main));
                angle = beat.angle - 4 + 8 * rise(phase, -.15, 1.26);
                lead = beat.lead;
                span = beat.height;
                if (action.equals("cleave")) {
                    double high = rise(phase, 0, .345) - rise(phase, .565, .87);
                    span += 1.17 * high;
                    lead *= rise(phase, .34, .68);
                } else if (action.equals("draw") || action.equals("loose")) {
                    angle = -46 - 18 * rise(t, 9.36, 12.51);
                } else if (action.equals("sweep")) {
                    span += .63 * (rise(phase, .01, .28) - rise(phase, .72, 1));
                } else if (action.equals("blessing")) {
                    pitch = 7;
                }
                if (phase > 1.1) label = "Ожидание";
            }
        }
        layers.add(layer("idle", t, 1 - main));
        if (hero.equals("priest")) {
            layers.add(layer("hover", t, 1));
            if (t >= 13.97) {
                double ease = rise(t, 13.55, duration + .35);
                span = 1.87 - .19 * ease;
                angle = -19 + 10 * ease;
                center = .85;
                lead = -.61;
                pitch = 11;
                label = "Парящая книга";
            }
            for (double start : new double[]{.48, 11.19, 14.26}) {
                if (t >= start && t < start + length(figure, "turn")) {
                    layers.add(layer("turn", t - start, 1));
                    if (start < 1 || start > 13) label = "Перелистывание";
                }
            }
        }
        figure.pose(layers.toArray(Layer[]::new));
        // Angle is the actor's screen yaw. The camera, not an already planted foot, turns.
        double orbit = Math.toRadians(facing - angle), theta = Math.toRadians(pitch);
        double d = span * .5 / Math.tan(Math.toRadians(FOV * .5));
        double cx = x + d * Math.cos(theta) * Math.sin(orbit) + lead * Math.cos(orbit);
        double cz = z + d * Math.cos(theta) * Math.cos(orbit) - lead * Math.sin(orbit);
        double cy = span * .383 + center + d * Math.sin(theta);
        return new Frame(t, x, y, z, (float) facing, cx, cy, cz, (float) (180 - facing + angle),
                pitch, label, action, phase, t >= HURT && t < HURT + .156);
    }
}
