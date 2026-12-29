package dev.lastcitadel.core;

import com.google.gson.Gson;
import com.google.gson.JsonParseException;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.Reader;
import java.util.EnumMap;
import java.util.Map;
import java.util.Set;
import net.minecraft.server.packs.resources.ResourceManager;
import static dev.lastcitadel.api.Contract.*;

/** Server data pack, immutable for a server session. Durations use game ticks. */
public record Rules(int schema, int stages, int minWidth, int maxWidth, int minRooms, int maxRooms,
                    int placementAttempts, int activeRuns, int prepareTimeout, int inviteTimeout,
                    int reconnectTimeout, int choiceTimeout, int objectiveTimeout, int revivePrice,
                    double reviveFraction, int carrierAttempts, int carrierRetryTicks, int broadcastTicks,
                    int maxBalance, Map<NodeType, Integer> weights) {
    private static final Gson JSON = new Gson();
    private static final Set<String> FIELDS = java.util.Arrays.stream(Rules.class.getRecordComponents())
            .map(java.lang.reflect.RecordComponent::getName).collect(java.util.stream.Collectors.toUnmodifiableSet());

    public Rules {
        range("schema", schema, SCHEMA, SCHEMA);
        range("stages", stages, 4, 16);
        range("minWidth", minWidth, 2, 5);
        range("maxWidth", maxWidth, minWidth, 6);
        range("minRooms", minRooms, 4, 7);
        range("maxRooms", maxRooms, minRooms, 7);
        range("placementAttempts", placementAttempts, 8, 4096);
        range("activeRuns", activeRuns, 1, 16);
        range("prepareTimeout", prepareTimeout, 100, 12000);
        range("inviteTimeout", inviteTimeout, 20, 12000);
        range("reconnectTimeout", reconnectTimeout, 40, 72000);
        range("choiceTimeout", choiceTimeout, 20, 12000);
        range("objectiveTimeout", objectiveTimeout, 200, 144000);
        range("maxBalance", maxBalance, 1, 1000000000);
        range("revivePrice", revivePrice, 1, maxBalance);
        range("carrierAttempts", carrierAttempts, 1, 8);
        range("carrierRetryTicks", carrierRetryTicks, 5, 600);
        range("broadcastTicks", broadcastTicks, 2, 40);
        if (!Double.isFinite(reviveFraction) || reviveFraction <= 0 || reviveFraction > 1)
            throw new IllegalArgumentException("reviveFraction must be in (0, 1]");
        if (weights == null || weights.containsKey(NodeType.FINAL_BOSS))
            throw new IllegalArgumentException("weights must contain only intermediate nodes");
        var copy = new EnumMap<NodeType, Integer>(NodeType.class);
        weights.forEach((type, value) -> {
            range("weight " + type, value, 0, 100000);
            copy.put(type, value);
        });
        if (copy.values().stream().filter(n -> n > 0).count() < maxWidth)
            throw new IllegalArgumentException("Need at least maxWidth different positive weights");
        weights = Map.copyOf(copy);
    }
    private static void range(String key, int value, int lo, int hi) {
        if (value < lo || value > hi) throw new IllegalArgumentException(key + " outside [" + lo + "," + hi + "]");
    }
    public static Rules read(Reader input) {
        var obj = JsonParser.parseReader(input).getAsJsonObject();
        if (!obj.keySet().equals(FIELDS)) throw new JsonParseException("Missing or unknown rule: " + obj.keySet());
        for (var entry : obj.entrySet()) {
            if (entry.getKey().equals("weights")) {
                for (var w : entry.getValue().getAsJsonObject().entrySet()) {
                    NodeType.valueOf(w.getKey());
                    if (!w.getValue().isJsonPrimitive() || !w.getValue().getAsJsonPrimitive().isNumber())
                        throw new JsonParseException("Expected numeric weight");
                }
            } else if (!entry.getValue().isJsonPrimitive() || !entry.getValue().getAsJsonPrimitive().isNumber()) {
                throw new JsonParseException("Expected numeric rule: " + entry.getKey());
            }
        }
        return JSON.fromJson(obj, Rules.class);
    }
    public static Rules load(ResourceManager resources) throws IOException {
        try (Reader reader = resources.openAsReader(id("run/rules.json"))) { return read(reader); }
    }
}
