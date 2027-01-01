package dev.lastcitadel.gameplay;

import com.google.gson.GsonBuilder;
import com.google.gson.JsonDeserializer;
import dev.lastcitadel.api.Gameplay.EncounterHandler;
import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.api.WorldContentManifest;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.instance.Plans;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

/**
 * Dev-only stills from the actual planner, Clearance and Treasure. The two sittings are independent.
 * Never tick an objective, submit deaths, unlock a station, open a menu or issue a reward.
 */
public final class ApproachSitting {
    private record Placement(String key, Point min, int guards) {}
    private record Workshop(List<Placement> placements) {}
    private record Album(int schema, ResourceLocation worldId, List<RoomTemplate> rooms, Workshop workshop) {}
    private record Selection(NodeType kind, long seed, Plans.Plan plan, int guards, int stage) {}
    // Photographic examples only, never read by gameplay. Ordinary Normal rolls at three stages.
    private record Sample(long seed, int stage) {}
    private static final Map<String,Sample> PORTRAITS = Map.of(
            "mint", new Sample(1229,1), "assay", new Sample(1217,2),
            "regalia", new Sample(1237,4), "keel", new Sample(1243,2));
    private static final Map<String, Selection> selected = new LinkedHashMap<>();
    private static final List<EncounterHandler> views = new ArrayList<>();
    private static String mode = "";

    private static void load(Path root) throws IOException {
        var gson = new GsonBuilder().registerTypeAdapter(ResourceLocation.class,
                (JsonDeserializer<ResourceLocation>) (json, type, ctx) -> ResourceLocation.parse(json.getAsString()))
                .create();
        var album = gson.fromJson(Files.readString(root.resolve("manifest.json")), Album.class);
        var world = new WorldContentManifest(album.schema(), album.worldId(), Kingdom.manifest().lobby(), album.rooms());
        Rules rules;
        try (var reader = Files.newBufferedReader(root.resolve("rules.json"))) {
            rules = Rules.read(reader);
        }
        for (var entry : album.workshop().placements()) {
            var template = album.rooms().stream().filter(r -> r.structure().getPath().equals("kingdom/knell_"+entry.key()))
                    .findFirst().orElseThrow();
            var kind = template.role() == Role.MERCHANT ? NodeType.MERCHANT : NodeType.valueOf(template.tags()
                    .stream().filter(t -> t.startsWith("chest_")).findFirst().orElseThrow().toUpperCase(Locale.ROOT));
            // The NBTs in the photograph have rotation 0. Use the planner's own absolute coordinates.
            var sample = PORTRAITS.get(entry.key());
            var turns = new TreeSet<Integer>();
            for (long seed=sample.seed(); seed<sample.seed()+128 && turns.size()<4; seed++) {
                var plan = Plans.approach(world,entry.min(),kind,seed,rules);
                var room = plan.rooms().getFirst();
                if (plan.rooms().size()!=1 || !room.template().equals(template) ||
                        plan.markers().stream().filter(m -> m.type()==MarkerType.ENEMY).count()!=entry.guards() ||
                        plan.markers().stream().anyMatch(m -> !plan.contains(m.at())))
                    throw new IOException("Unexpected A-R06 plan for "+kind);
                if (turns.add(room.rotation()) && room.rotation()==0)
                    selected.put(entry.key(),new Selection(kind,seed,plan,entry.guards(),sample.stage()));
            }
            if (turns.size()!=4 || selected.get(entry.key()).seed()!=sample.seed()) throw new IOException("Rotation missing for "+kind);
            System.out.println("APPROACH "+entry.key()+" "+kind+" "+turns+" "+sample.seed()+" "+sample.stage());
        }
    }

    public static void frame(ServerPlayer camera, String name, Path root) throws IOException {
        var next = name.contains("guard_") ? "guard" : name.contains("prize_") ? "prize" : "";
        if (next.equals(mode)) return;
        views.forEach(EncounterHandler::cleanup);
        views.clear();
        mode = next;
        if (mode.isEmpty()) return;
        if (selected.isEmpty()) load(root);
        for (var scene : selected.values()) {
            boolean guard = mode.equals("guard");
            if (!guard && !scene.kind().chest()) continue;
            var stage = new Sitting(camera,scene,guard ? NodeType.BATTLE : scene.kind(),new LinkedHashMap<>());
            EncounterHandler view = guard ? Dungeon.select(scene.seed(),stage.rooms().size()) : new Treasure();
            views.add(view);
            view.init(stage);
            int expected = guard ? scene.guards() : 1;
            if (stage.models().size()!=expected || guard && view.snapshot().goal()!=expected)
                throw new IOException("Unexpected model count for "+scene.kind());
            System.out.println("APPROACH "+mode+" "+scene.kind()+" "+stage.models().size()+
                    " "+stage.models().values().stream().map(e -> e instanceof Revenant r ?
                            r.kind().name() : ((Landmark)e).form().name()).toList());
        }
    }

    private record Sitting(ServerPlayer camera, Selection scene, NodeType type, Map<UUID,Entity> models)
            implements RunContext {
        public UUID runId() { return new UUID(0,1); }
        public UUID partyId() { return new UUID(0,2); }
        public UUID leaderId() { return camera.getUUID(); }
        public long seed() { return scene.seed(); }
        public ResourceLocation worldId() { return KINGDOM; }
        public Difficulty difficulty() { return Difficulty.NORMAL; }
        public int stage() { return scene.stage(); }
        public int nodeId() { return 0; }
        public Set<UUID> members() { return Set.of(leaderId()); }
        public boolean alive(UUID player) { return members().contains(player); }
        public ResourceLocation classId(UUID player) { return EMPTY; }
        public List<PlacedRoom> rooms() { return scene.plan().rooms(); }
        public Optional<ServerLevel> level() { return Optional.of(camera.serverLevel()); }
        public Optional<ServerPlayer> player(UUID id) { return Optional.empty(); }
        public boolean bind(Entity entity) {
            if (entity instanceof Revenant mob) {
                mob.setNoAi(true);
                // Face the entrance for a still. Keep the supplied feet position, scale and equipment.
                var spawn = scene.plan().spawn();
                var yaw = (float)Math.toDegrees(Math.atan2(mob.getX()-spawn.x()-.5,spawn.z()+.5-mob.getZ()));
                mob.setYRot(yaw);
                mob.setYHeadRot(yaw);
                mob.setYBodyRot(yaw);
            }
            return models.putIfAbsent(entity.getUUID(),entity)==null;
        }
        public boolean owns(UUID id) { return models.containsKey(id); }
        public boolean active() { return true; }
        public WalletService wallet() { throw new UnsupportedOperationException(); }
        public RewardService rewards() { throw new UnsupportedOperationException(); }
        public RevivalService revivals() { throw new UnsupportedOperationException(); }
        public boolean complete() { throw new UnsupportedOperationException(); }
        public boolean fail(String reason) { throw new IllegalStateException(reason); }
    }

    private ApproachSitting() {}
}
