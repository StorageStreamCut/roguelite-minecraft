package dev.lastcitadel.exhibit;

import dev.lastcitadel.client.animation.ClassFigure;
import dev.lastcitadel.client.animation.ClassFigure.Layer;
import java.util.List;

/** Fixed lenses for the reading, equipment and staff studies. All offsets are in model units. */
record Polish(String hero, String filename, String title, int tint, double rate, List<Cut> cuts) implements Film {
    // In/out are source seconds. A slow take samples the same curves four times as often.
    record Cut(String clip, String label, double in, double out, double orbit, float pitch,
               double height, double x, double y, double z) {}

    private static final int GOLD = 0xFFFFDA85, GREEN = 0xFFB8E398, LILAC = 0xFFCAB2FF;
    static final Film[] FILMS = {
        new Polish("priest", "priest-reading", "ЖРЕЦ", GOLD, 1, List.of(
            new Cut("idle", "Чтение", 0, 7.24, -61, 13, 39, 0, 16, -6),
            new Cut("idle", "Через плечо", .64, 2.98, -128, 34, 24, 0, 19.5, -11),
            new Cut("idle", "Книга и ладони сверху", .6, 3.08, 180, 89, 21, 0, 18, -12),
            new Cut("walk", "Шаг", 0, 2.52, -79, 6, 43, 0, 16, -6),
            new Cut("run", "Бег", 0, 1.60, 84, 6, 48, 0, 16, -3),
            new Cut("jump", "Прыжок", 0, 1.34, 47, 7, 61, 0, 24, -5),
            new Cut("hurt", "Реакция на удар", 0, .72, -43, 10, 41, 0, 16, -6),
            new Cut("invoke", "Призыв", 0, 1.48, 37, 10, 42, -2, 16, -5),
            new Cut("blessing", "Благословение", 0, 2.53, 1, 10, 42, 0, 16, -7))),
        new Polish("priest", "priest-reading-slow", "ЖРЕЦ", GOLD, .25, List.of(
            new Cut("idle", "Перелистывание", .98, 2.54, -129, 38, 17, 0, 19, -13),
            new Cut("idle", "Книга и ладони сверху", 0, 3.62, 180, 89, 21, 0, 18, -12),
            new Cut("invoke", "Правая ладонь", 0, 1.48, -104, 16, 23, -7, 18, -11),
            new Cut("invoke", "Призыв левой рукой", 0, 1.48, 60, 18, 30, -1, 20, -9),
            new Cut("blessing", "Благословение", 0, 2.53, 1, 13, 31, 0, 20, -8))),
        new Polish("ranger", "ranger-exchange", "СЛЕДОПЫТ", GREEN, 1, List.of(
            // Hold the same camera across equip, waiting, two independent thrusts and return.
            new Cut("stab", "Убрать лук и вынуть кинжал", 0, 1.18, 30, 7, 42, 0, 16, -2),
            new Cut("dagger_idle", "Стойка с кинжалом", 0, 2.80, 30, 7, 42, 0, 16, -2),
            new Cut("stab", "Выпад", 1.18, 2.12, 30, 7, 42, 0, 16, -2),
            new Cut("dagger_hurt", "Реакция на удар", 0, .54, 30, 7, 42, 0, 16, -2),
            new Cut("stab", "Повторный выпад", 1.18, 2.12, 30, 7, 42, 0, 16, -2),
            new Cut("stab", "Убрать кинжал и снять лук", 2.12, 3.30, 30, 7, 42, 0, 16, -2),
            new Cut("stab", "Со стороны кинжала", 0, 3.30, 84, 6, 43, 0, 16, -8),
            new Cut("stab", "Со спины", 0, 3.30, -166, 8, 41, -2, 16, 2),
            new Cut("stab", "Смена сверху", 0, 3.30, -43, 82, 49, 0, 16, -7.2),
            new Cut("stab", "Крепление лука", 0, .94, -145, 10, 20, -4, 17, 7),
            new Cut("stab", "Хват и ножны", 0, 3.30, 50, 9, 33, 6, 14, -12),
            new Cut("stab", "Снятие лука", 2.36, 3.30, -129, 10, 20, -5, 17, 6),
            new Cut("dagger_walk", "Шаг с кинжалом", 0, 1.68, 61, 8, 45, 0, 16, -4),
            new Cut("dagger_run", "Бег с кинжалом", 0, 1.20, -126, 8, 53, 0, 16, -4),
            new Cut("dagger_jump", "Прыжок с кинжалом", 0, 1.04, 55, 6, 62, 0, 24, -4),
            new Cut("draw", "Выстрел", 0, 1.57, 48, 7, 45, 2, 18, -6),
            new Cut("loose", "Выстрел", 0, 1.11, 48, 7, 45, 2, 18, -6))),
        new Polish("ranger", "ranger-exchange-slow", "СЛЕДОПЫТ", GREEN, .25, List.of(
            new Cut("stab", "Лук и кинжал", 0, 3.30, 30, 7, 42, 0, 16, -2),
            new Cut("stab", "Со спины", 0, 3.30, -152, 17, 43, -1, 16, 2),
            new Cut("stab", "Лук в крепление", .08, .74, -143, 9, 18, -6, 17, 7),
            new Cut("stab", "Кинжал из ножен", .27, 1.18, 110, 13, 30, 9, 13.5, -9),
            new Cut("stab", "Кинжал в ножны", 2.12, 3.03, -10, 13, 28, 11, 13.5, -8),
            new Cut("stab", "Снятие лука", 2.56, 3.30, -125, 10, 18, -6, 17, 6),
            new Cut("dagger_walk", "Шаг с кинжалом", 0, .84, 57, 7, 43, 0, 16, -4),
            new Cut("dagger_run", "Бег с кинжалом", 0, .60, -125, 7, 44, 0, 16, -2),
            new Cut("dagger_jump", "Прыжок с кинжалом", 0, 1.04, 76, 8, 60, 0, 24, -5))),
        new Polish("mage", "mage-staff", "МАГ", LILAC, 1, List.of(
            new Cut("staff", "Посох спереди", 0, 1.47, 8, 7, 59, -3, 23.5, -7),
            new Cut("staff", "Профиль", 0, 1.47, -83, 7, 61, 0, 24.5, -11),
            new Cut("staff", "Со спины", 0, 1.47, -149, 10, 61, -3, 24, -6),
            new Cut("cast", "Заклинание", 0, 2.43, -17, 7, 55, -4, 23, -5),
            new Cut("cast", "Свободная рука", 0, 2.43, 58, 12, 56, -3, 22.5, -6))),
        new Polish("mage", "mage-staff-slow", "МАГ", LILAC, .25, List.of(
            new Cut("staff", "Перенос веса", 0, 1.47, -74, 6, 61, 0, 24.5, -10),
            new Cut("staff", "Хват и возврат", 0, 1.47, -23, 10, 58, -4, 24, -6),
            new Cut("cast", "Заклинание", 0, 2.43, 22, 7, 55, -4, 23, -4)))
    };

    @Override public double duration() {
        return cuts.stream().mapToDouble(cut -> cut.out - cut.in).sum() / rate;
    }

    @Override public Study.Frame pose(ClassFigure figure, double seconds) {
        double local = seconds * rate;
        for (Cut cut : cuts) {
            double span = cut.out - cut.in;
            if (local >= span - 1e-9) {
                local -= span;
                continue;
            }
            double time = cut.in + local;
            long ms = Math.round(time * 1000);
            Layer base = new Layer(cut.clip, ms, 1);
            if (hero.equals("priest")) {
                Layer hover = new Layer("hover", ms, 1);
                if (cut.clip.equals("hurt")) figure.pose(new Layer("idle", 0, 1), base, hover);
                else figure.pose(base, hover);
            } else if (cut.clip.equals("dagger_hurt")) {
                figure.pose(new Layer("dagger_idle", 0, 1), base);
            } else figure.pose(base);

            // The feet move at authored speed past a stationary camera.
            double stride = switch (cut.clip) {
                case "walk" -> 12.6;
                case "run" -> 21.6;
                case "dagger_walk" -> 16.8;
                case "dagger_run" -> 28.5;
                default -> 0;
            };
            double cycle = figure.clip(cut.clip).lengthInSeconds();
            double z = .5 + (local - span * .5) * stride / (16 * cycle);
            double air = cut.clip.endsWith("jump") ? Math.clamp((time / cycle - .2) / .52, 0, 1) : 0;
            double orbit = Math.toRadians(cut.orbit), pitch = Math.toRadians(cut.pitch);
            double distance = cut.height / 32 / Math.tan(Math.toRadians(.5 * Review.FOV));
            double cx = .5 + cut.x / 16 + distance * Math.cos(pitch) * Math.sin(orbit);
            double cy = cut.y / 16 + distance * Math.sin(pitch);
            double cz = .5 - cut.z / 16 + distance * Math.cos(pitch) * Math.cos(orbit);
            return new Study.Frame(seconds, .5, 4 * air * (1 - air), z, 0, cx, cy, cz, (float) (180 - cut.orbit),
                    cut.pitch, (rate == 1 ? "1×   " : "0,25×   ") + cut.label,
                    cut.clip, time / cycle % 1, false);
        }
        throw new IllegalArgumentException("Frame outside reel: " + seconds);
    }
}
