package dev.lastcitadel.exhibit;

import dev.lastcitadel.client.animation.ClassFigure;
import dev.lastcitadel.client.animation.ClassFigure.Layer;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.stream.Stream;

/** Gallery only. New class clips at two native sample rates, with the original pair left separate. */
record Repertoire(String hero, String filename, String title, int tint, double walk, double run,
                  List<Cut> cuts) implements Film {
    // Shot heights and centres are in 1/16 block units, just like the authoring rigs.
    record View(double orbit, float pitch, double height, double x, double y, double z) {}
    record Cut(String clip, String label, double length, int cycles, View normal, View slow) {
        boolean stride() { return cycles > 1; }
        double padding() { return stride() || clip.equals("idle") || clip.equals("hover") ? 0 : .30; }
        double seconds(boolean detail) { return length * (detail ? 4 : cycles) + padding(); }
    }

    private static View v(double orbit, float pitch, double height, double x, double y, double z) {
        return new View(orbit, pitch, height, x, y, z);
    }

    private static Cut cut(String name, String label, double seconds, View normal, View slow) {
        int repeats = name.equals("walk") ? 2 : name.equals("run") ? 3 : 1;
        return new Cut(name, label, seconds, repeats, normal, slow);
    }

    private static final Repertoire[] FILMS = {
        new Repertoire("warrior", "warrior-classes", "ВОИН", 0xFFFFB38D, 14.5, 24.4, List.of(
            cut("idle", "Стойка", 3.40, v(-18, 6, 62, -5, 24, 4), v(-25, 6, 32, -3, 19, -4)),
            cut("walk", "Шаг", 1.16, v(43, 6, 59, -7, 22, -6), v(-76, 4, 62, 4, 24, -8)),
            cut("run", "Бег", .76, v(-79, 5, 61, 4, 23, -10), v(34, 5, 60, -8, 22, -5)),
            cut("jump", "Прыжок", 1.29, v(-54, 5, 86, 2, 34, 0), v(54, 5, 82, -7, 32, -7)),
            cut("hurt", "Получение урона", .67, v(8, 7, 64, -6, 24, 2), v(-44, 7, 45, -2, 19, 3)),
            cut("cleave", "Удар сверху", 1.85, v(-72, 6, 84, 6, 31, -11), v(-99, 3, 81, 0, 32, -10)),
            cut("guard", "Блок щитом", 1.68, v(-10, 6, 69, -8, 26, 4), v(63, 5, 66, -4, 24, -6)))),
        new Repertoire("ranger", "ranger-classes", "СЛЕДОПЫТ", 0xFFB8E398, 16.8, 28.5, List.of(
            cut("idle", "Стойка", 2.80, v(-8, 6, 43, 0, 16, 2), v(-23, 7, 30, 0, 20.5, -2)),
            cut("walk", "Шаг", .84, v(-47, 5, 44, 1, 16, 0), v(78, 4, 45, -2, 17, -5)),
            cut("run", "Бег", .60, v(71, 4, 45, -3, 17, -7), v(-42, 6, 44, 2, 16, 0)),
            cut("jump", "Прыжок", 1.04, v(-23, 5, 60, 2, 24, 1), v(66, 4, 63, -3, 24, -3)),
            cut("hurt", "Получение урона", .54, v(18, 6, 44, -2, 16, 1), v(-36, 6, 42, 1, 16, 1)),
            cut("stab", "Лук / кинжал", 3.30, v(-24, 6, 48, 0, 16, -4), v(34, 8, 48, 0, 16, -4)))),
        new Repertoire("mage", "mage-classes", "МАГ", 0xFFCAB2FF, 13.2, 22.2, List.of(
            cut("idle", "Стойка", 3.80, v(-9, 6, 57, -3, 22, 3), v(-17, 7, 33, -2, 23, -3)),
            cut("walk", "Шаг", 1.10, v(52, 6, 57, -4, 21, -2), v(-81, 4, 58, 2, 23, -5)),
            cut("run", "Бег", .74, v(-69, 4, 60, 3, 23, -3), v(32, 4, 58, -5, 22, -2)),
            cut("jump", "Прыжок", 1.21, v(-52, 6, 78, 3, 30, 2), v(63, 4, 74, -3, 29, -3)),
            cut("hurt", "Получение урона", .77, v(4, 6, 58, -3, 22, 2), v(-38, 7, 58, 0, 23, 3)),
            cut("staff", "Удар посохом", 1.47, v(-68, 4, 66, 5, 25, -10), v(-98, 4, 64, 0, 26, -13)),
            cut("cast", "Заклинание", 2.43, v(-16, 6, 60, -4, 23, 3), v(19, 7, 28, .5, 23, -8)))),
        new Repertoire("priest", "priest-classes", "ЖРЕЦ", 0xFFFFDA85, 12.6, 21.6, List.of(
            cut("idle", "Стойка и парение книги", 4.40, v(-9, 9, 43, -4, 16, 3), v(-9, 12, 31, -7, 20, -5)),
            cut("turn", "Перелистывание", 1.24, v(-2, 26, 20, 0, 19, -12), v(-5, 31, 16, 0, 19, -12)),
            cut("walk", "Шаг", 1.26, v(44, 5, 43, -4, 16, -3), v(-67, 5, 43, 2, 16, 0)),
            cut("run", "Бег", .80, v(-79, 4, 42, 2, 16, -4), v(28, 4, 43, -5, 16, -2)),
            cut("jump", "Прыжок", 1.34, v(-44, 6, 62, 1, 24, 3), v(53, 5, 62, -4, 24, -3)),
            cut("hurt", "Получение урона", .72, v(16, 6, 43, -5, 16, 0), v(-43, 6, 43, 0, 16, 3)),
            cut("invoke", "Призыв", 1.48, v(41, 6, 44, -4, 16, -3), v(78, 6, 43, -2, 16, -6)),
            cut("blessing", "Благословение", 2.53, v(-14, 6, 53, -3, 20, 3), v(17, 9, 53, -3, 20, 2)))),
        // Isolate the two additive book clips on the neutral stance, then show
        // the complete path of the codex through each spell with a fixed lens.
        new Repertoire("priest", "priest-book", "ЖРЕЦ  /  Книга", 0xFFFFDA85, 0, 0, List.of(
            cut("hover", "Парение", 3.62, v(-34, 13, 19.5, 0, 19, -12), v(23, 11, 20, 0, 19, -12)),
            cut("turn", "Перелистывание", 1.24, v(12, 36, 15, 0, 19, -12), v(-27, 29, 16.3, 0, 19, -12)),
            cut("invoke", "Призыв", 1.48, v(-25, 13, 26, -11, 23.5, -10), v(26, 16, 26, -11, 23.5, -8)),
            cut("blessing", "Благословение", 2.53, v(-15, 8, 35, -12, 26, -8), v(28, 15, 35, -12, 26, -8))))
    };

    /** A partial retake should never reopen or replace finished reels. */
    static Film[] select() {
        String selection = System.getenv("LC_MOTION_REELS");
        if (selection == null || selection.isBlank()) return FILMS;
        var films = new ArrayList<Film>();
        for (String id : selection.split(",", -1)) {
            Film film = Stream.concat(Arrays.stream(FILMS), Arrays.stream(Polish.FILMS))
                    .filter(f -> f.filename().equals(id.strip())).findFirst()
                    .orElseThrow(() -> new IllegalArgumentException("Unknown reel: " + id));
            if (!films.contains(film)) films.add(film);
        }
        return films.toArray(Film[]::new);
    }

    @Override public double duration() {
        return cuts.stream().mapToDouble(cut -> cut.seconds(false) + cut.seconds(true)).sum();
    }

    @Override public Study.Frame pose(ClassFigure figure, double seconds) {
        double local = seconds;
        // First pass in real time. Save the long, slow study of the resting pose for the end.
        for (int pass = 0; pass < 2; pass++) {
            boolean slow = pass == 1;
            for (int i = 0; i < cuts.size(); i++) {
                Cut cut = cuts.get((i + pass) % cuts.size());
                if (local < cut.seconds(slow)) return sample(figure, seconds, cut, slow, local);
                local -= cut.seconds(slow);
            }
        }
        throw new IllegalArgumentException("Frame outside reel: " + seconds);
    }

    private Study.Frame sample(ClassFigure figure, double seconds, Cut cut, boolean slow, double local) {
        double time = Math.max(0, local - cut.padding() * .4) * (slow ? .25 : 1);
        if (!cut.stride()) time = Math.min(time, cut.length);
        double phase = time / cut.length;
        long ms = Math.round(time * 1000);
        List<Layer> layers = new ArrayList<>(2);
        if (cut.clip.equals("hurt") || cut.clip.equals("turn") || cut.clip.equals("hover")) {
            layers.add(new Layer("idle", 0, 1));
        }
        layers.add(new Layer(cut.clip, ms, 1));
        if (hero.equals("priest") && cut.clip.equals("idle")) layers.add(new Layer("hover", ms, 1));
        figure.pose(layers.toArray(Layer[]::new));

        // Move at the authored ground speed, exactly one stride per loop.
        double z = .5;
        if (cut.stride()) z += (phase - (slow ? 1 : cut.cycles) * .5)
                * (cut.clip.equals("walk") ? walk : run) / 16;
        // The entity supplies world height. Show a one-block arc from toe-off to touch-down.
        double air = cut.clip.equals("jump") ? Math.clamp((phase - .20) / .52, 0, 1) : 0;
        double height = 4 * air * (1 - air);
        View v = slow ? cut.slow : cut.normal;
        double orbit = Math.toRadians(v.orbit), pitch = Math.toRadians(v.pitch);
        double distance = v.height / 32 / Math.tan(Math.toRadians(.5 * Review.FOV));
        double cx = .5 + v.x / 16 + distance * Math.cos(pitch) * Math.sin(orbit);
        double cy = v.y / 16 + distance * Math.sin(pitch);
        double cz = z - v.z / 16 + distance * Math.cos(pitch) * Math.cos(orbit);
        String label = (slow ? "0,25×   " : "1×   ") + cut.label;
        return new Study.Frame(seconds, .5, height, z, 0, cx, cy, cz, (float) (180 - v.orbit),
                v.pitch, label, cut.clip, phase % 1, false);
    }
}
