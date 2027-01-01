package dev.lastcitadel.exhibit;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import org.joml.Vector3f;

/** Reference sampler for B. Produces a local pose only, with no rendering or entity logic. */
final class Household {
    private static final String PREFIX = "lastcitadel:npc/motion/";
    private final JsonObject clips;
    private final float rate, referenceHip;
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
        final float hipRatio, scale;
        final String cup;

        Pose(JsonObject model, float referenceHip) {
            var nodes = model.getAsJsonObject("nodes");
            scale = model.has("scale") ? model.get("scale").getAsFloat() : 1;
            hipRatio = nodes.getAsJsonObject("torso").getAsJsonArray("offset").get(1).getAsFloat() / referenceHip;
            cup = nodes.has("stein") ? "stein" : nodes.has("tankard") ? "tankard" : null;
            // All grip props are opt-in. The selected mug is the only hand item inside the hall.
            for (var e : nodes.entrySet()) {
                var parent = e.getValue().getAsJsonObject().get("parent");
                if (!parent.isJsonNull() && parent.getAsString().startsWith("grip_")) hidden.add(e.getKey());
            }
        }

        Vector3f at(String key) { return channels.computeIfAbsent(key, k -> new Vector3f()); }

        JsonArray offset(String key, JsonArray bind) {
            var shift = channels.get(key.equals("root") ? "move" : "shift_" + key);
            return shift == null ? bind : vector(read(bind).fma(hipRatio,shift));
        }
    }

    Pose start(JsonObject model, double seconds) {
        var pose = new Pose(model, referenceHip);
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
            blend(variants.getAsJsonObject(pose.cup), pose, frame, weight);
        }
        blend(clip.getAsJsonObject("tracks"), pose, frame, weight);
    }
}
