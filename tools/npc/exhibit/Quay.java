package dev.lastcitadel.exhibit;

import com.google.gson.*;
import java.io.IOException;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;

/** Read the same assets a client renderer would use. No new entities or registrations. */
final class Quay {
    static final String[] ALL = {
        "guard", "innkeeper", "weaver", "merchant", "smith", "traveler",
        "player", "keeper", "dockworker", "citizen", "herald", "tailor", "cook"
    };
    static final Map<String, String[]> GROUPS = new LinkedHashMap<>();
    static {
        GROUPS.put("all", ALL);
        GROUPS.put("founders", new String[]{"guard", "innkeeper", "weaver", "player"});
        GROUPS.put("market", new String[]{"merchant", "smith", "traveler", "player"});
        GROUPS.put("quay", new String[]{"keeper", "dockworker", "citizen", "player"});
        GROUPS.put("square", new String[]{"herald", "tailor", "cook", "player"});
        GROUPS.put("guild", new String[]{"merchant/factor", "smith/apprentice", "traveler/pilgrim", "player"});
        GROUPS.put("waterside", new String[]{"keeper/scribe", "dockworker/barge", "citizen/sunday", "player"});
        GROUPS.put("fair", new String[]{"herald/courier", "tailor/cutter", "cook/baker", "player"});
        GROUPS.put("star", new String[]{"cook", "dockworker/carpenter", "citizen/minstrel", "player"});
        GROUPS.put("mole", new String[]{"dockworker/stevedore", "dockworker/skipper", "guard", "player"});
        GROUPS.put("tea", new String[]{"merchant/monger", "merchant/buyer", "cook/tea_host", "player"});
        GROUPS.put("neighbors", new String[]{"citizen", "citizen/sunday", "citizen/minstrel", "player"});
    }

    private static JsonObject read(String path) throws IOException {
        var resources = Minecraft.getInstance().getResourceManager();
        try (var in = resources.openAsReader(ResourceLocation.parse(path))) {
            return JsonParser.parseReader(in).getAsJsonObject();
        }
    }

    static void load(Map<String, JsonObject> models) throws IOException {
        var catalog = read("lastcitadel:figures/npc/catalog.json");
        var library = read(catalog.get("library").getAsString());
        var modules = library.getAsJsonObject("modules");
        for (var entry : catalog.getAsJsonArray("figures")) {
            var figure = entry.getAsJsonObject();
            String id = figure.get("id").getAsString().substring("lastcitadel:npc/".length());
            if (figure.has("geometry")) {
                models.put(id, read(figure.get("geometry").getAsString()));
                continue;
            }
            for (var value : figure.getAsJsonArray("variants")) {
                var look = value.getAsJsonObject();
                String key = look.get("figureId").getAsString().substring("lastcitadel:npc/".length());
                var model = new JsonObject();
                for (String prop : List.of("atlas", "texture")) model.add(prop, library.get(prop));
                model.add("scale", look.get("scale"));
                var nodes = new JsonObject();
                library.getAsJsonObject("nodes").entrySet().forEach(n -> nodes.add(n.getKey(), n.getValue()));
                for (var ref : look.getAsJsonObject("parts").entrySet()) {
                    var part = modules.getAsJsonObject(ref.getValue().getAsString());
                    for (var n : part.entrySet()) {
                        if (nodes.has(n.getKey())) throw new IllegalArgumentException("Repeated node " + n.getKey());
                        nodes.add(n.getKey(), n.getValue());
                    }
                }
                model.add("nodes", nodes);
                var poses = new JsonObject();
                var pose = look.getAsJsonObject("presentation");
                var zero = JsonParser.parseString("[0,0,0]");
                for (String bone : nodes.keySet()) if (!pose.has(bone)) pose.add(bone, zero);
                poses.add("presentation", pose);
                model.add("poses", poses);
                models.put(key, model);
            }
        }
        for (var group : GROUPS.values()) for (String key : group) {
            if (!key.equals("player") && !models.containsKey(key)) throw new IllegalArgumentException(key);
        }
    }

    private Quay() {}
}
