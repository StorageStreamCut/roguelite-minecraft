package dev.lastcitadel;

import com.google.common.base.Suppliers;
import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonParser;
import com.google.gson.JsonDeserializer;
import dev.lastcitadel.api.WorldContentManifest;
import dev.lastcitadel.api.WorldContentManifest.*;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.function.Supplier;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

/** The published B-R01 workshop manifest. No alternate geometry or fallback courtyard. */
public final class TidewatchLobby {
    public static final ResourceLocation DIMENSION = id("tidewatch");
    public static final ResourceLocation STRUCTURE = id("citadel/tidewatch");
    public static final Point SIZE = new Point(144, 96, 192);
    public static final float YAW = 180, PITCH = -9;

    private record Workshop(Point origin, Point maxInclusive, Point spawn, Face facing, int dataVersion,
                            int waterSurfaceY, List<Integer> seaLayers, Map<String, Face> markerFacing) {}
    private record Export(int schema, ResourceLocation worldId, Workshop workshop, RoomTemplate template) {}

    private TidewatchLobby() {}

    // Keep resources out of client class initialization and of the small fixture worlds.
    private static final Supplier<Export> MAP = Suppliers.memoize(TidewatchLobby::load);

    /** Keep the existing encounter pool, in order, until B's next submission is accepted. */
    public static WorldContentManifest attach(WorldContentManifest base) {
        var map = MAP.get();
        if (map.schema() != base.schema() || !map.worldId().equals(base.worldId()))
            throw new IllegalArgumentException("Incompatible B-R01 world");
        return new WorldContentManifest(base.schema(), base.worldId(), map.template(), base.rooms());
    }

    public static Point origin() { return MAP.get().workshop().origin(); }

    /** Convert the published local point exactly once. PlacedRoom markers are already absolute. */
    private static final Supplier<Marker> PORTAL = Suppliers.memoize(() -> {
        var map = MAP.get();
        var portal = map.template().markers().stream().filter(m -> m.type() == MarkerType.PORTAL)
                .filter(m -> m.tag().equals("kingdom")).findFirst().orElseThrow();
        return new Marker(portal.type(), map.workshop().origin().plus(portal.at()), portal.tag());
    });

    public static Marker portal() { return PORTAL.get(); }

    private static final Gson JSON = new GsonBuilder().registerTypeAdapter(ResourceLocation.class,
            (JsonDeserializer<ResourceLocation>) (json, type, context) ->
                    ResourceLocation.parse(json.getAsString())).create();

    /** A preinstalled QA-B02 dimension is a save, never a request to stamp a structure over it. */
    public static boolean external(Path save) {
        var manifest = save.resolve("lastcitadel/tidewatch.json");
        if (Files.notExists(manifest)) return false;
        String storage = "dimensions/lastcitadel/tidewatch/region";
        try {
            if (!Files.isRegularFile(manifest) || Files.size(manifest) > 65536)
                throw new IOException("Missing or oversized manifest");
            try (var reader = Files.newBufferedReader(manifest)) {
                var json = JsonParser.parseReader(reader).getAsJsonObject();
                var view = json.getAsJsonObject("spawnView");
                if (!MAP.get().equals(JSON.fromJson(json, Export.class))
                        || !DIMENSION.toString().equals(json.get("dimension").getAsString())
                        || !storage.equals(json.get("storage").getAsString())
                        || view.get("yaw").getAsFloat() != YAW || view.get("pitch").getAsFloat() != PITCH)
                    throw new IOException("Wrong dimension, placement or markers");
            }
            // Regions are editable after import. Compare the delivery hashes before the first boot only.
            for (int x = -1; x <= 0; x++) for (int z = -1; z <= 0; z++) {
                Path region = save.resolve(storage).resolve("r." + x + "." + z + ".mca");
                if (!Files.isRegularFile(region) || Files.size(region) <= 8192)
                    throw new IOException("Missing or empty " + region);
            }
            return true;
        } catch (IOException | RuntimeException error) {
            throw new IllegalStateException("Invalid Tidewatch-A save. Refusing NBT placement at " + manifest, error);
        }
    }

    private static Export load() {
        String path = "/data/lastcitadel/gameplay/tidewatch.json";
        try (var reader = new InputStreamReader(Objects.requireNonNull(
                TidewatchLobby.class.getResourceAsStream(path), path), StandardCharsets.UTF_8)) {
            var map = JSON.fromJson(reader, Export.class);
            var w = map.workshop();
            var t = map.template();
            if (map.schema() != SCHEMA || !KINGDOM.equals(map.worldId()) || w.dataVersion() != 3955
                    || t.role() != Role.LOBBY || !STRUCTURE.equals(t.structure()) || !SIZE.equals(t.size())
                    || !t.doors().isEmpty() || !w.origin().plus(SIZE).equals(w.maxInclusive().plus(new Point(1, 1, 1)))
                    || w.facing() != Face.NORTH || !w.seaLayers().equals(List.of(74, 75, 76))
                    || w.waterSurfaceY() != 77 || w.origin().y() != 74)
                throw new IllegalArgumentException("Unexpected B-R01 geometry or sea");
            var keys = new HashSet<String>();
            for (var marker : t.markers()) {
                var key = marker.type().name() + (marker.tag().isEmpty() ? "" : "/" + marker.tag());
                if (!keys.add(key) || w.markerFacing().get(key) == null)
                    throw new IllegalArgumentException("Duplicate or unoriented marker " + key);
                if (marker.type() == MarkerType.SPAWN && (!w.origin().plus(marker.at()).equals(w.spawn())
                        || w.markerFacing().get(key) != w.facing()))
                    throw new IllegalArgumentException("Workshop spawn mismatch");
            }
            if (!keys.equals(w.markerFacing().keySet()) || !keys.containsAll(List.of("SPAWN", "PORTAL/kingdom", "EXIT/home")))
                throw new IllegalArgumentException("Incomplete B-R01 markers");
            return map;
        } catch (IOException | RuntimeException error) {
            throw new IllegalStateException("Cannot load " + path, error);
        }
    }
}
