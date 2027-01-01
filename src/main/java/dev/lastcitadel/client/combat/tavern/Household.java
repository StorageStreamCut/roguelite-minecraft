package dev.lastcitadel.client.combat.tavern;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import dev.lastcitadel.gameplay.tavern.Gesture;
import dev.lastcitadel.gameplay.tavern.Motion;
import dev.lastcitadel.gameplay.tavern.Role;
import java.util.*;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import static dev.lastcitadel.client.combat.tavern.TavernFigure.RAD;
import static dev.lastcitadel.client.combat.tavern.TavernFigure.rotation;

/** D-R03 household sampler adapted from D's Household. All channels are local; travel and
 * heading belong exclusively to the server's route. There is no review timeline here. */
final class Household {
    private static final String PREFIX = "lastcitadel:npc/motion/";
    private record Clip(double duration, boolean loop, Map<String, float[][]> tracks,
                        Map<String, Map<String, float[][]>> byMount) {}

    private final Map<String, Clip> clips = new HashMap<>();
    private final float rate, hip, seatHeight, seatScale;

    Household(JsonObject data, JsonObject catalog) {
        if (data.get("schema").getAsInt() != 1 || !data.get("rig").equals(catalog.get("rig"))
                || !"lastcitadel:npc/humanoid_v1".equals(data.get("rig").getAsString()))
            throw new IllegalArgumentException("Expected D-R03 humanoid_v1");
        rate = data.get("rate").getAsFloat();
        hip = data.get("referenceHip").getAsFloat();
        seatHeight = data.get("seatHeight").getAsFloat();
        seatScale = data.getAsJsonObject("seatFit").get("scale").getAsFloat();
        var gson = new Gson();
        for (String id : List.of("idle", "walk", "stop", "turn", "sit_down", "seated", "stand_up",
                "mug_hold", "mug_toast", "mug_sip", "talk", "listen", "greet")) {
            var json = data.getAsJsonObject("clips").getAsJsonObject(PREFIX + id);
            if (json != null) clips.put(id, gson.fromJson(json, Clip.class));
        }
    }

    /** Per draw. The same geometry can serve two actors without leaking poses or visibility. */
    static final class Pose {
        final Map<String, Vector3f> channels = new HashMap<>();
        final Set<String> hidden;
        final TavernFigure figure;
        final float h;
        float sip;

        Pose(TavernFigure figure, float referenceHip) {
            this.figure = figure;
            h = figure.hip / referenceHip;
            hidden = new HashSet<>(figure.hands);
        }

        Vector3f at(String bone) { return channels.computeIfAbsent(bone, k -> new Vector3f()); }

        void present(String item, float amount) {
            if (amount <= 0) return;
            hidden.remove(item);
            for (String key : List.of("upper_r", "lower_r", "grip_r", item)) {
                var target = figure.presentation.get(key);
                if (target != null) at(key).lerp(target, amount);
            }
        }

        private void angles(String name, Quaternionf q) {
            q.normalize();
            at(name).set((float)Math.atan2(q.w*q.x + q.y*q.z, .5f - q.x*q.x - q.y*q.y),
                    (float)Math.asin(Math.clamp(2*(q.w*q.y - q.z*q.x), -1f, 1f)),
                    (float)Math.atan2(q.w*q.z + q.x*q.y, .5f - q.y*q.y - q.z*q.z)).mul(1 / RAD);
        }

        // D's wrist compensation: keep the mug upright during body lean, but follow the lips in a sip.
        void steadyMug() {
            if (figure.mug == null || hidden.contains(figure.mug) || sip >= 1) return;
            var arm = rotation(at("upper_l")).mul(rotation(at("lower_l")));
            var parent = rotation(at("torso")).mul(arm);
            var grip = rotation(at("grip_l"));
            var upright = new Quaternionf().rotationY(RAD * at("torso").y).mul(arm).mul(grip);
            angles("grip_l", parent.invert().mul(upright).slerp(grip, sip));
        }

        // Keep D's two support intervals. Recompute the planted ankle for the actual heading,
        // accounting for the reflected local Z axis. Never add a second yaw to the character.
        void steer(Role role, Motion motion, double clock, float weight) {
            double t = motion.progress(clock);
            float turned = motion.yaw() - motion.facing(role, clock);
            float amount = -motion.sweep() / 52;
            at("head").y *= amount;
            at("torso").y *= amount;
            plant("l", 2.34f, turned + motion.sweep() * smooth((t - .09) / .32), weight);
            plant("r", -2.34f, turned + motion.sweep() * smooth((t - .45) / .37), weight);
        }

        private void plant(String side, float pivot, float angle, float weight) {
            var offset = new Vector3f(pivot, 0, 0).rotateY(angle * RAD);
            at("shift_thigh_" + side).set((offset.x - pivot) * weight - at("move").x, 0, offset.z * weight);
            float ankle = -at("thigh_" + side).x - at("shin_" + side).x;
            angles("shoe_" + side, new Quaternionf().rotateX(ankle * RAD).rotateY(angle * RAD * weight));
        }
    }

    private static float smooth(double t) {
        double u = Math.clamp(t, 0, 1);
        return (float)(u * u * (3 - 2 * u));
    }

    private static float fade(double age, int duration, double edge) {
        return smooth(age / edge) * smooth((duration - age) / edge);
    }

    private static void blend(Pose pose, Map<String, float[][]> tracks, double frame, float weight) {
        for (var entry : tracks.entrySet()) {
            String name = entry.getKey();
            if (name.equals("travel") || name.equals("heading")) continue;
            float[][] values = entry.getValue();
            int last = values.length - 1;
            int lo = Math.min(last, (int)frame);
            float[] a = values[lo], b = values[Math.min(last, lo + 1)];
            float u = (float)(frame - lo);
            var v = pose.at(name);
            v.x += (a[0] + (b[0] - a[0]) * u - v.x) * weight;
            v.y += (a[1] + (b[1] - a[1]) * u - v.y) * weight;
            v.z += (a[2] + (b[2] - a[2]) * u - v.z) * weight;
        }
    }

    private void layer(Pose pose, String name, double time, float weight) {
        Clip clip = clips.get(name);
        if (clip == null || weight <= 0 || time < 0) return;
        double frame = rate * (clip.loop ? time % clip.duration : Math.min(time, clip.duration));
        if (clip.byMount != null) {
            String mug = pose.figure.mug;
            if (mug == null || !clip.byMount.containsKey(mug)) return;
            pose.hidden.remove(mug);
            if ("mug_sip".equals(name)) pose.sip = weight;
            blend(pose, clip.byMount.get(mug), frame, weight);
        }
        blend(pose, clip.tracks, frame, weight);
        if (clip.tracks.containsKey("seat_weight")) {
            pose.hidden.addAll(pose.figure.pack);
            float correction = seatHeight * (1 / pose.figure.scale - pose.h / seatScale);
            pose.at("move").y += pose.at("seat_weight").x * correction / pose.h;
        }
    }

    Pose sample(TavernFigure figure, Role role, Motion motion, Gesture gesture, double clock) {
        var p = new Pose(figure, hip);
        double idle = (clock + role.ordinal() * 33.67) / 20;
        double age = Math.max(0, clock - motion.start());
        layer(p, "idle", idle, 1);
        switch (motion.kind()) {
            case WALK -> layer(p, "walk", motion.walkSeconds(role, clock), smooth(age / 4));
            case STOP -> layer(p, "stop", age / 20, smooth((Motion.STOP - age) / 3.2));
            case TURN -> {
                float weight = fade(age, Motion.TURN, 3);
                layer(p, "turn", age / 20, weight);
                p.steer(role, motion, clock, weight);
            }
            case SIT_DOWN -> layer(p, "sit_down", age / 20, smooth(age / 3.4));
            case SEATED -> layer(p, "seated", age / 20, 1);
            case STAND_UP -> layer(p, "stand_up", age / 20, smooth((Motion.SIT - age) / 3.4));
            case REST -> { }
        }
        for (String item : figure.pack) {
            var mount = figure.presentation.get(item);
            if (mount != null) p.at(item).set(mount);
        }
        if (figure.mug != null) layer(p, "mug_hold", idle, 1);
        if (gesture.active(clock)) {
            double elapsed = clock - gesture.start();
            float mix = fade(elapsed, gesture.ticks(), 4);
            double beat = 3 * elapsed / gesture.ticks();
            switch (gesture.kind()) {
                case TALK -> layer(p, "talk", beat, mix);
                case LISTEN -> layer(p, "listen", beat, mix);
                case GREET -> {
                    layer(p, "greet", elapsed / 20, fade(elapsed, 33, 3));
                    if (elapsed > 33) layer(p, "listen", (elapsed - 33) / 20, mix * smooth((elapsed - 33) / 4));
                }
                case SIP -> layer(p, "mug_sip", elapsed / 20, fade(elapsed, 59, 2.6));
                case TOAST -> layer(p, "mug_toast", elapsed / 20, fade(elapsed, 39, 2.6));
                case LADLE -> p.present("ladle", mix);
                case WATCH -> p.present("watch_spear", mix);
                case NONE -> { }
            }
            if (gesture.kind() != Gesture.Kind.SIP) p.at("head").y += mix * gesture.look();
        }
        p.steadyMug();
        return p;
    }
}
