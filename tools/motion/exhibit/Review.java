package dev.lastcitadel.exhibit;

import dev.lastcitadel.client.animation.ClassFigure;
import java.util.List;

/** Two fixed-camera studies. Sample the live animation at both rates, without cross-fades. */
record Review(String hero, String title, int tint, String filename, List<Take> takes) implements Film {
    static final boolean CLASSES = "classes".equals(System.getenv("LC_MOTION_REVIEW"));
    static final boolean ENABLED = CLASSES || "pair".equals(System.getenv("LC_MOTION_REVIEW"));
    static final int FOV = 22;

    // Camera orbit, elevation and framing in the same model coordinates as the source curves.
    record View(String label, double orbit, float pitch, double height, double x, double y, double z) {}
    record Take(View view, double seconds, double rate, double lead, boolean immediate) {}

    private static final View CUT_FRONT = new View("Спереди", -13, 10, 68, -1.5, 17.7, 3.5);
    private static final View CUT_SIDE = new View("Сбоку", -96, 3, 65.5, .4, 24.3, -8.6);
    private static final View HILT = new View("Хват", -28, 4, 24.5, -5.7, 15.2, -9);
    private static final View SHOT_FRONT = new View("Спереди", -13, 5, 46.5, 2.3, 18, 1);
    private static final View SHOT_SIDE = new View("Сбоку", 81, 5, 47, -2, 17.8, -11);
    private static final View RELEASE = new View("Первый выстрел", 48, 17, 21.5, 4, 23.5, -8.25);

    static final Review[] FILMS = {
        new Review("warrior", "ВОИН  /  Боковой удар", 0xFFFFB38D, "warrior-sweep", List.of(
                new Take(CUT_FRONT, 2, 1, .14, false),
                new Take(CUT_SIDE, 2, 1, .14, false),
                new Take(HILT, 2, 1, .14, false),
                new Take(CUT_FRONT, 6.5, .25, .15, false),
                new Take(CUT_SIDE, 6.5, .25, .15, false),
                new Take(HILT, 6.5, .25, .15, false))),
        new Review("ranger", "СЛЕДОПЫТ  /  Выстрел", 0xFFB8E398, "ranger-shot", List.of(
                new Take(SHOT_FRONT, 3, 1, .18, false),
                new Take(SHOT_SIDE, 3, 1, .18, false),
                new Take(RELEASE, 1.5, 1, .3, true),
                new Take(SHOT_FRONT, 11, .25, .17, false),
                new Take(SHOT_SIDE, 11, .25, .17, false),
                new Take(RELEASE, 5, .25, .35, true)))
    };

    @Override public double duration() {
        return takes.stream().mapToDouble(Take::seconds).sum();
    }

    @Override public Study.Frame pose(ClassFigure figure, double seconds) {
        double local = seconds;
        for (Take take : takes) {
            if (local >= take.seconds) {
                local -= take.seconds;
                continue;
            }
            // Lead is a held first frame for the cut between cameras. The direct entry
            // never plays draw, and the shot starts on the first millisecond of loose.
            double time = Math.max(0, local - take.lead) * take.rate;
            String clip = "sweep";
            if (hero.equals("ranger")) {
                double draw = take.immediate ? 0 : figure.clip("draw").lengthInSeconds();
                clip = time < draw ? "draw" : "loose";
                if (time >= draw) time -= draw;
            }
            double length = figure.clip(clip).lengthInSeconds();
            time = Math.min(time, length);
            figure.pose(new ClassFigure.Layer(clip, Math.round(time * 1000), 1));

            View v = take.view;
            double orbit = Math.toRadians(v.orbit), pitch = Math.toRadians(v.pitch);
            double distance = v.height / 32 / Math.tan(Math.toRadians(.5 * FOV));
            double x = .5 + v.x / 16 + distance * Math.cos(pitch) * Math.sin(orbit);
            double y = v.y / 16 + distance * Math.sin(pitch);
            double z = .5 - v.z / 16 + distance * Math.cos(pitch) * Math.cos(orbit);
            String label = (take.rate == 1 ? "1×" : "0,25×") + "   " + v.label;
            return new Study.Frame(seconds, .5, 0, .5, 0, x, y, z, (float) (180 - v.orbit),
                    v.pitch, label, clip, time / length, false);
        }
        throw new IllegalArgumentException("Frame outside review: " + seconds);
    }
}
