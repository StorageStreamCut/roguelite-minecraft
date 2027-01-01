package dev.lastcitadel.exhibit;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Reference sampler for B. Produces a local pose only, with no rendering or entity logic. */
final class Household {
    private static final String PREFIX = "lastcitadel:npc/motion/";
    private final JsonObject clips;
    private final float rate, referenceHip, seatHeight, seatScale;
    final Map<String, String> cast = new HashMap<>();

    private static JsonObject load(String path) throws IOException {
        var id = ResourceLocation.parse("lastcitadel:figures/npc/" + path + ".json");
        try (var reader = Minecraft.getInstance().getResourceManager().openAsReader(id)) {
            return JsonParser.parseReader(reader).getAsJsonObject();
        }
    }

    Household() throws IOException {
        var data = load("motion/household");
        var catalog = load("catalog");
        if (!data.get("rig").equals(catalog.get("rig")) || data.get("schema").getAsInt() != 1)
            throw new IllegalStateException("Unsupported motion library");
        for (var entry : catalog.getAsJsonArray("bindings")) {
            var c = entry.getAsJsonObject();
            cast.put(c.get("npcId").getAsString(), c.get("figureId").getAsString().substring("lastcitadel:npc/".length()));
        }
        rate = data.get("rate").getAsFloat();
        referenceHip = data.get("referenceHip").getAsFloat();
        seatHeight = data.get("seatHeight").getAsFloat();
        seatScale = data.getAsJsonObject("seatFit").get("scale").getAsFloat();
        clips = data.getAsJsonObject("clips");
    }

    static JsonArray vector(Vector3f v) {
        var result = new JsonArray(3);
        result.add(v.x); result.add(v.y); result.add(v.z);
        return result;
    }

    static Vector3f read(JsonArray v) {
        return new Vector3f(v.get(0).getAsFloat(),v.get(1).getAsFloat(),v.get(2).getAsFloat());
    }

    static final class Pose {
        final Map<String, Vector3f> channels = new HashMap<>();
        final Set<String> hidden = new HashSet<>();
        final Set<String> pack = new HashSet<>();
        final float hipRatio, scale, seatCorrection;
        final String cup;
        float sipWeight;

        Pose(JsonObject model, float referenceHip, float seatHeight, float seatScale) {
            var nodes = model.getAsJsonObject("nodes");
            scale = model.has("scale") ? model.get("scale").getAsFloat() : 1;
            hipRatio = nodes.getAsJsonObject("torso").getAsJsonArray("offset").get(1).getAsFloat() / referenceHip;
            // Preserve a physical seat height under different scales and bind leg lengths.
            seatCorrection = seatHeight * (1/scale - hipRatio/seatScale);
            cup = nodes.has("stein") ? "stein" : nodes.has("tankard") ? "tankard" : null;
            // All grip props are opt-in. The selected mug is the only hand item inside the hall.
            for (var e : nodes.entrySet()) {
                var parent = e.getValue().getAsJsonObject().get("parent");
                if (parent.isJsonNull()) continue;
                if (parent.getAsString().startsWith("grip_")) hidden.add(e.getKey());
                if (parent.getAsString().equals("back")) pack.add(e.getKey());
            }
        }

        Vector3f at(String key) { return channels.computeIfAbsent(key, k -> new Vector3f()); }

        private Quaternionf rotation(String name) {
            var v = at(name);
            float rad = (float)Math.PI / 180;
            return new Quaternionf().rotateZYX(rad*v.z,rad*v.y,rad*v.x);
        }

        // Compensate for lean through the wrist. Lip contact follows the head instead.
        void steadyMug() {
            if (cup == null || hidden.contains(cup) || sipWeight >= 1) return;
            var arm = rotation("upper_l").mul(rotation("lower_l"));
            var parent = rotation("torso").mul(arm);
            var grip = rotation("grip_l");
            var upright = new Quaternionf().rotationY((float)Math.toRadians(at("torso").y))
                    .mul(arm).mul(grip);
            var corrected = parent.invert().mul(upright).slerp(grip,sipWeight);
            // JOML 1.10.5 getEulerAnglesZYX adds y² in the X denominator.
            // Use the unit quaternion matrix directly to keep the stein upright.
            var q = corrected.normalize();
            at("grip_l").set(
                (float)Math.atan2(q.w*q.x+q.y*q.z,.5f-q.x*q.x-q.y*q.y),
                (float)Math.asin(Math.clamp(2*(q.w*q.y-q.z*q.x),-1f,1f)),
                (float)Math.atan2(q.w*q.z+q.x*q.y,.5f-q.y*q.y-q.z*q.z)
            ).mul(180f/(float)Math.PI);
            if (Math.abs(q.dot(rotation("grip_l"))) < .99999f)
                throw new IllegalStateException("Wrist rotation lost in export");
        }

        JsonArray offset(String key, JsonArray bind) {
            var shift = channels.get(key.equals("root") ? "move" : "shift_" + key);
            return shift == null ? bind : vector(read(bind).fma(hipRatio,shift));
        }
    }

    Pose start(JsonObject model, double seconds) {
        var pose = new Pose(model, referenceHip, seatHeight, seatScale);
        layer(pose, "idle", seconds, 1);
        return pose;
    }

    private static void blend(JsonObject tracks, Pose pose, double sample, float weight) {
        for (var channel : tracks.entrySet()) {
            var keys = channel.getValue().getAsJsonArray();
            int last = keys.size()-1;
            int lo = Math.min(last, (int)sample);
            var v = read(keys.get(lo).getAsJsonArray());
            if (lo < last) v.lerp(read(keys.get(lo+1).getAsJsonArray()), (float)(sample-lo));
            pose.at(channel.getKey()).lerp(v,weight);
        }
    }

    void layer(Pose pose, String name, double time, float weight) {
        if (time < 0 || weight <= 0) return;
        var clip = clips.getAsJsonObject(PREFIX + name);
        double length = clip.get("duration").getAsDouble();
        double frame = rate * (clip.get("loop").getAsBoolean() ? time % length : Math.min(time,length));
        var variants = clip.getAsJsonObject("byMount");
        if (variants != null) {
            if (pose.cup == null || !variants.has(pose.cup)) return;
            pose.hidden.remove(pose.cup);
            if ("mug_sip".equals(name)) pose.sipWeight = weight;
            blend(variants.getAsJsonObject(pose.cup), pose, frame, weight);
        }
        var tracks = clip.getAsJsonObject("tracks");
        blend(tracks, pose, frame, weight);
        if (tracks.has("seat_weight")) {
            pose.hidden.addAll(pose.pack);
            pose.at("move").y += pose.at("seat_weight").x * pose.seatCorrection / pose.hipRatio;
        }
    }
}
