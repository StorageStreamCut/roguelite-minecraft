package dev.lastcitadel.exhibit;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LanternBlock;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * Isolated dev-only Minecraft 1.21.1 showcase for the 8 LastCitadel cosmetic prototypes.
 * Enabled strictly via -Pprobe=cosmetics and -I tools/cosmetics/exhibit.gradle.
 * Zero hooks are shipped in src/main/java or the main JAR.
 */
@EventBusSubscriber(modid = "lastcitadel", value = Dist.CLIENT)
public final class CosmeticsExhibit {
    private static final boolean ENABLED = "cosmetics".equals(System.getProperty("lastcitadel.probe"));
    private static final String SAVE_NAME = "Cosmetics-Showcase";
    private static final int STAGE_Y = 64;
    private static final int LIGHT = LightTexture.pack(13, 12);
    private static final int FULL_LIGHT = LightTexture.FULL_BRIGHT;
    private static final int FPS = 30;
    private static final String[] SIDES = {"north", "south", "east", "west", "up", "down"};
    private static final Gson GSON = new Gson();

    private record Box(Vector3f center, Vector3f size, Vector3f rot, float[][] uv) {}
    private record Node(String name, String parent, Vector3f offset, Vector3f rot, List<Box> boxes) {}
    private record Keyframe(double t, Vector3f val) {}
    private record Channel(String bone, String target, List<Keyframe> kfs) {}
    private record Clip(double length, boolean loop, List<Channel> channels) {}

    private static final class Rig {
        final String id;
        final float atlasW, atlasH;
        final ResourceLocation texLoc;
        final ResourceLocation emLoc;
        final Map<String, Node> nodes;
        final Map<String, float[]> classOffsets;
        final Clip idle;

        Rig(String id, float aw, float ah, ResourceLocation tex, ResourceLocation em,
            Map<String, Node> nodes, Map<String, float[]> classOffsets, Clip idle) {
            this.id = id;
            this.atlasW = aw;
            this.atlasH = ah;
            this.texLoc = tex;
            this.emLoc = em;
            this.nodes = nodes;
            this.classOffsets = classOffsets;
            this.idle = idle;
        }
    }

    private record Shot(String accId, String hero, String speedTag, double durationSec, double speedScale,
                        double orbitStartDeg, double orbitEndDeg, double distBlocks, double camYOff, double targetY,
                        boolean rearBias) {}

    private static final List<String> ALL_IDS = List.of(
        "ashen_watch_cloak", "glacier_pelage_cape",
        "ashen_moth_wings", "stained_glass_pinions",
        "porcelain_half_mask", "plague_beak_visor",
        "fractured_eclipse_halo", "thorns_of_vespers",
        "vespers_bell_pauldron", "wyrm_ridge_pauldron",
        "reliquary_lantern_pack", "ossuary_censer_belt",
        "shattered_brass_orrery", "astral_quill_tome",
        "frost_abyss_spires", "necrotic_wisp_braziers",
        "hearth_ember_trail", "salt_crystal_wake",
        "clockwork_lantern_raven", "lantern_jelly_drifter",
        "eclipse_chain_wrap", "frostbite_shard_sheath",
        "citadel_kneel_salute", "eclipse_ascension_spawn"
    );

    private static final List<Shot> SHOTS = List.of(
        // Cat 1: Cloaks
        new Shot("ashen_watch_cloak",       "ranger",  "1x",    2.6, 1.0,  155, 205, 3.25, 1.35, 1.15, true),
        new Shot("ashen_watch_cloak",       "ranger",  "025x",  2.4, 0.25, 175, 185, 3.05, 1.30, 1.15, true),
        new Shot("glacier_pelage_cape",     "warrior", "1x",    2.6, 1.0,  150, 210, 3.45, 1.40, 1.15, true),
        new Shot("glacier_pelage_cape",     "warrior", "025x",  2.4, 0.25, 170, 190, 3.25, 1.35, 1.15, true),
        // Cat 2: Wings & Back
        new Shot("ashen_moth_wings",        "warrior", "1x",    2.8, 1.0,  148, 212, 4.15, 1.55, 1.30, true),
        new Shot("ashen_moth_wings",        "warrior", "025x",  2.4, 0.25, 168, 192, 4.00, 1.55, 1.30, true),
        new Shot("stained_glass_pinions",   "priest",  "1x",    2.8, 1.0,  148, 212, 3.95, 1.55, 1.30, true),
        new Shot("stained_glass_pinions",   "priest",  "025x",  2.4, 0.25, 168, 192, 3.80, 1.55, 1.30, true),
        // Cat 3: Masks (static sculptural)
        new Shot("porcelain_half_mask",     "ranger",  "still", 0.1, 1.0,  -12,  12, 2.05, 1.72, 1.66, false),
        new Shot("plague_beak_visor",       "warrior", "still", 0.1, 1.0,  -30,  30, 2.15, 1.80, 1.68, false),
        // Cat 4: Crowns & Halos
        new Shot("fractured_eclipse_halo",  "mage",    "1x",    2.8, 1.0,  -22,  22, 3.45, 2.05, 1.75, false),
        new Shot("fractured_eclipse_halo",  "mage",    "025x",  2.4, 0.25, -10,  10, 3.35, 2.10, 1.80, false),
        new Shot("thorns_of_vespers",       "priest",  "still", 0.1, 1.0,  -25,  25, 2.25, 2.15, 1.92, false),
        // Cat 5: Pauldrons
        new Shot("vespers_bell_pauldron",   "priest",  "still", 0.1, 1.0,   38,  38, 2.75, 1.65, 1.40, false),
        new Shot("wyrm_ridge_pauldron",     "warrior", "1x",    2.6, 1.0,  108, 144, 3.05, 1.88, 1.48, true),
        new Shot("wyrm_ridge_pauldron",     "warrior", "025x",  2.4, 0.25, 118, 134, 2.95, 1.88, 1.48, true),
        // Cat 6: Relics & Belt
        new Shot("reliquary_lantern_pack",  "warrior", "1x",    2.6, 1.0,  140, 220, 3.20, 1.55, 1.25, true),
        new Shot("reliquary_lantern_pack",  "warrior", "025x",  2.4, 0.25, 155, 175, 3.00, 1.50, 1.25, true),
        new Shot("ossuary_censer_belt",     "priest",  "1x",    2.6, 1.0,   45, 115, 2.85, 1.15, 0.85, false),
        new Shot("ossuary_censer_belt",     "priest",  "025x",  2.4, 0.25,  68,  92, 2.70, 1.15, 0.85, false),
        // Cat 7: Orbitals
        new Shot("shattered_brass_orrery",  "mage",    "1x",    3.0, 1.0,  -35,  35, 3.95, 1.55, 1.25, false),
        new Shot("shattered_brass_orrery",  "mage",    "025x",  2.4, 0.25, -15,  15, 3.85, 1.55, 1.25, false),
        new Shot("astral_quill_tome",       "mage",    "1x",    2.8, 1.0,   20,  75, 3.45, 1.90, 1.62, false),
        new Shot("astral_quill_tome",       "mage",    "025x",  2.4, 0.25,  35,  55, 3.30, 1.90, 1.62, false),
        // Cat 8: Auras
        new Shot("frost_abyss_spires",      "ranger",  "1x",    2.8, 1.0,  -30,  30, 3.70, 1.20, 0.85, false),
        new Shot("frost_abyss_spires",      "ranger",  "025x",  2.4, 0.25, -15,  15, 3.55, 1.20, 0.85, false),
        new Shot("necrotic_wisp_braziers",  "priest",  "1x",    2.8, 1.0,  -35,  35, 3.95, 1.55, 1.15, false),
        new Shot("necrotic_wisp_braziers",  "priest",  "025x",  2.4, 0.25, -15,  15, 3.80, 1.55, 1.15, false),
        // Cat 9: Trails
        new Shot("hearth_ember_trail",      "ranger",  "1x",    2.6, 1.0,  135, 165, 3.70, 1.55, 0.55, true),
        new Shot("hearth_ember_trail",      "ranger",  "025x",  2.4, 0.25, 145, 155, 3.55, 1.50, 0.55, true),
        new Shot("salt_crystal_wake",       "warrior", "1x",    2.6, 1.0,  135, 165, 3.80, 1.55, 0.55, true),
        new Shot("salt_crystal_wake",       "warrior", "025x",  2.4, 0.25, 145, 155, 3.65, 1.50, 0.55, true),
        // Cat 10: Pets
        new Shot("clockwork_lantern_raven", "priest",  "1x",    2.8, 1.0,  -40,  10, 3.30, 2.05, 1.75, false),
        new Shot("clockwork_lantern_raven", "priest",  "025x",  2.4, 0.25, -28, -12, 3.10, 2.10, 1.85, false),
        new Shot("lantern_jelly_drifter",   "ranger",  "1x",    2.8, 1.0,   15,  60, 3.30, 1.95, 1.65, false),
        new Shot("lantern_jelly_drifter",   "ranger",  "025x",  2.4, 0.25,  25,  48, 3.15, 1.95, 1.65, false),
        // Cat 11: Weapon FX (standalone showcase blade so hero weapon/staff never collides)
        new Shot("eclipse_chain_wrap",      "NONE",    "1x",    2.6, 1.0,  -42,  22, 2.15, 1.45, 1.25, false),
        new Shot("eclipse_chain_wrap",      "NONE",    "025x",  2.4, 0.25, -24,  -2, 2.05, 1.45, 1.25, false),
        new Shot("frostbite_shard_sheath",  "NONE",    "1x",    2.6, 1.0,  -42,  22, 2.15, 1.45, 1.25, false),
        new Shot("frostbite_shard_sheath",  "NONE",    "025x",  2.4, 0.25, -24,  -2, 2.05, 1.45, 1.25, false),
        // Cat 12: Emotes & Poses (standalone articulated mannequins!)
        new Shot("citadel_kneel_salute",    "NONE",    "1x",    3.2, 1.0,  -38,  28, 3.20, 1.45, 0.95, false),
        new Shot("citadel_kneel_salute",    "NONE",    "025x",  2.4, 0.25, -24,  -6, 3.05, 1.40, 0.95, false),
        new Shot("eclipse_ascension_spawn", "NONE",    "1x",    3.2, 1.0,  -32,  32, 3.55, 1.75, 1.25, false),
        new Shot("eclipse_ascension_spawn", "NONE",    "025x",  2.4, 0.25, -18,  10, 3.40, 1.75, 1.25, false)
    );

    private static final List<Shot> ACTIVE_SHOTS = buildActiveShots();
    private static List<Shot> buildActiveShots() {
        String only = System.getProperty("lastcitadel.only", "").trim();
        if (only.isEmpty()) return SHOTS;
        java.util.Set<String> keep = new java.util.HashSet<>();
        for (String p : only.split(",")) {
            String t = p.trim();
            if (!t.isEmpty()) keep.add(t);
        }
        return SHOTS.stream().filter(s -> keep.contains(s.accId())).toList();
    }

    private static volatile boolean stageReady;
    private static volatile Exception failure;
    private static boolean started, submitted, finished, recording, loadedRigs;
    private static int ticks, warmup, shotIdx, frameIdx;
    private static Path rootDir, outDir, cRefDir;
    private static ArmorStand camera;
    private static final Map<String, Rig> HERO_RIGS = new HashMap<>();
    private static final Map<String, Rig> COSMETIC_RIGS = new HashMap<>();
    private static final List<String> STILL_SAVED = new ArrayList<>();

    private static Vector3f v3(JsonArray a) {
        return a == null ? new Vector3f() : new Vector3f(a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat());
    }

    private static Clip parseClip(JsonObject o) {
        if (o == null) return null;
        double len = o.get("length").getAsDouble();
        boolean loop = o.get("loop").getAsBoolean();
        List<Channel> chs = new ArrayList<>();
        for (JsonElement ce : o.getAsJsonArray("animations")) {
            JsonObject co = ce.getAsJsonObject();
            String bone = co.get("bone").getAsString();
            String target = co.get("target").getAsString();
            List<Keyframe> kfs = new ArrayList<>();
            for (JsonElement ke : co.getAsJsonArray("keyframes")) {
                JsonObject ko = ke.getAsJsonObject();
                kfs.add(new Keyframe(ko.get("timestamp").getAsDouble(), v3(ko.getAsJsonArray("target"))));
            }
            chs.add(new Channel(bone, target, kfs));
        }
        return new Clip(len, loop, chs);
    }

    private static ResourceLocation registerDynamicPng(String name, Path png) throws Exception {
        try (InputStream in = Files.newInputStream(png)) {
            NativeImage ni = NativeImage.read(in);
            DynamicTexture dt = new DynamicTexture(ni);
            dt.setFilter(false, false);
            return Minecraft.getInstance().getTextureManager().register("exhibit_" + name, dt);
        }
    }

    private static ResourceLocation registerDynamicPngStream(String name, InputStream in) throws Exception {
        NativeImage ni = NativeImage.read(in);
        DynamicTexture dt = new DynamicTexture(ni);
        dt.setFilter(false, false);
        return Minecraft.getInstance().getTextureManager().register("exhibit_" + name, dt);
    }

    private static Rig parseRig(String id, JsonObject j, ResourceLocation tex, ResourceLocation em, Clip idle) {
        JsonArray atlas = j.getAsJsonArray("atlas");
        float aw = atlas.get(0).getAsFloat(), ah = atlas.get(1).getAsFloat();
        Map<String, Node> nodes = new LinkedHashMap<>();
        JsonObject jnodes = j.getAsJsonObject("nodes");
        for (String key : jnodes.keySet()) {
            JsonObject no = jnodes.getAsJsonObject(key);
            String parent = no.get("parent").isJsonNull() ? null : no.get("parent").getAsString();
            List<Box> boxes = new ArrayList<>();
            for (JsonElement be : no.getAsJsonArray("boxes")) {
                JsonObject bo = be.getAsJsonObject();
                JsonObject uvo = bo.getAsJsonObject("uv");
                float[][] uv = new float[6][4];
                for (int s = 0; s < 6; s++) {
                    JsonArray ua = uvo.getAsJsonArray(SIDES[s]);
                    for (int k = 0; k < 4; k++) uv[s][k] = ua.get(k).getAsFloat();
                }
                boxes.add(new Box(v3(bo.getAsJsonArray("center")), v3(bo.getAsJsonArray("size")),
                    v3(bo.getAsJsonArray("rotation")), uv));
            }
            nodes.put(key, new Node(key, parent, v3(no.getAsJsonArray("offset")), v3(no.getAsJsonArray("rotation")), boxes));
        }
        Map<String, float[]> offs = new HashMap<>();
        if (j.has("class_offsets")) {
            JsonObject co = j.getAsJsonObject("class_offsets");
            for (String k : co.keySet()) {
                JsonArray a = co.getAsJsonArray(k);
                offs.put(k, new float[]{a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat()});
            }
        }
        return new Rig(id, aw, ah, tex, em, nodes, offs, idle);
    }

    private static void loadAllRigs(Minecraft mc) throws Exception {
        if (loadedRigs) return;
        loadedRigs = true;
        // Load C-R05 approved class rigs from external scratch dir (not committed into branch!)
        String refProp = System.getProperty("lastcitadel.cref", "");
        cRefDir = refProp.isBlank()
            ? rootDir.resolveSibling("c_ref")
            : Path.of(refProp);
        for (String h : List.of("warrior", "ranger", "mage", "priest")) {
            JsonObject j = GSON.fromJson(Files.readString(cRefDir.resolve(h + ".json"), StandardCharsets.UTF_8), JsonObject.class);
            Clip idle = parseClip(GSON.fromJson(Files.readString(cRefDir.resolve(h + "_idle.json"), StandardCharsets.UTF_8), JsonObject.class));
            ResourceLocation tex = registerDynamicPng("hero_" + h, cRefDir.resolve(h + ".png"));
            HERO_RIGS.put(h, parseRig(h, j, tex, null, idle));
        }
        // Load our 24 cosmetic prototypes from actual mod resources
        var rm = mc.getResourceManager();
        for (String id : ALL_IDS) {
            var figRl = ResourceLocation.fromNamespaceAndPath("lastcitadel", "figures/cosmetics/" + id + ".json");
            JsonObject j;
            try (InputStream in = rm.getResourceOrThrow(figRl).open()) {
                j = GSON.fromJson(new String(in.readAllBytes(), StandardCharsets.UTF_8), JsonObject.class);
            }
            ResourceLocation tex;
            var texRl = ResourceLocation.fromNamespaceAndPath("lastcitadel", "textures/entity/cosmetics/" + id + ".png");
            try (InputStream in = rm.getResourceOrThrow(texRl).open()) {
                tex = registerDynamicPngStream("cos_" + id, in);
            }
            ResourceLocation em = null;
            var emRl = ResourceLocation.fromNamespaceAndPath("lastcitadel", "textures/entity/cosmetics/" + id + "_emissive.png");
            var emOpt = rm.getResource(emRl);
            if (emOpt.isPresent()) {
                try (InputStream in = emOpt.get().open()) {
                    em = registerDynamicPngStream("cos_em_" + id, in);
                }
            }
            Clip idle = null;
            var clipRl = ResourceLocation.fromNamespaceAndPath("lastcitadel", "neoforge/animations/entity/cosmetics/" + id + "/idle.json");
            var clipOpt = rm.getResource(clipRl);
            if (clipOpt.isPresent()) {
                try (InputStream in = clipOpt.get().open()) {
                    idle = parseClip(GSON.fromJson(new String(in.readAllBytes(), StandardCharsets.UTF_8), JsonObject.class));
                }
            }
            COSMETIC_RIGS.put(id, parseRig(id, j, tex, em, idle));
        }
    }

    private static Vector3f eval(Channel ch, double t) {
        List<Keyframe> kfs = ch.kfs;
        if (kfs.isEmpty()) return new Vector3f();
        if (t <= kfs.get(0).t) return new Vector3f(kfs.get(0).val);
        for (int i = 0; i < kfs.size() - 1; i++) {
            Keyframe a = kfs.get(i), b = kfs.get(i + 1);
            if (t >= a.t && t <= b.t) {
                float u = (float) ((t - a.t) / Math.max(1e-6, b.t - a.t));
                return new Vector3f(
                    a.val.x + (b.val.x - a.val.x) * u,
                    a.val.y + (b.val.y - a.val.y) * u,
                    a.val.z + (b.val.z - a.val.z) * u);
            }
        }
        return new Vector3f(kfs.get(kfs.size() - 1).val);
    }

    private static void renderRig(PoseStack stack, VertexConsumer out, Rig rig, ResourceLocation overrideLight,
                                  int packedLight, double tSec, float ox, float oy, float oz) {
        Map<String, Vector3f> rotD = new HashMap<>(), posD = new HashMap<>(), scaleV = new HashMap<>();
        if (rig.idle != null && tSec >= 0.0) {
            double wt = rig.idle.loop && rig.idle.length > 0 ? (tSec % rig.idle.length) : tSec;
            for (Channel ch : rig.idle.channels) {
                Vector3f v = eval(ch, wt);
                if (ch.target.endsWith("rotation")) rotD.put(ch.bone, v);
                else if (ch.target.endsWith("position")) posD.put(ch.bone, new Vector3f(v.x, -v.y, v.z));
                else if (ch.target.endsWith("scale")) scaleV.put(ch.bone, v);
            }
        }
        Map<String, Matrix4f> mats = new HashMap<>();
        stack.pushPose();
        stack.translate(ox / 16f, oy / 16f, oz / 16f);
        // Scale 1/16 blocks per unit; note local node transforms are in 1/16 units
        stack.scale(1f / 16f, 1f / 16f, 1f / 16f);
        PoseStack.Pose base = stack.last();
        for (Node n : rig.nodes.values()) {
            Matrix4f pm = n.parent == null ? new Matrix4f(base.pose()) : new Matrix4f(mats.get(n.parent));
            Vector3f pd = posD.getOrDefault(n.name, new Vector3f());
            Vector3f rd = rotD.getOrDefault(n.name, new Vector3f());
            Vector3f sc = scaleV.getOrDefault(n.name, new Vector3f(1f, 1f, 1f));
            pm.translate(n.offset.x + pd.x, n.offset.y + pd.y, n.offset.z + pd.z);
            pm.rotate(Axis.ZP.rotationDegrees(n.rot.z + rd.z));
            pm.rotate(Axis.YP.rotationDegrees(n.rot.y + rd.y));
            pm.rotate(Axis.XP.rotationDegrees(n.rot.x + rd.x));
            pm.scale(sc.x, sc.y, sc.z);
            mats.put(n.name, pm);

            for (Box b : n.boxes) {
                Matrix4f bm = new Matrix4f(pm);
                bm.translate(b.center.x, b.center.y, b.center.z);
                bm.rotate(Axis.ZP.rotationDegrees(b.rot.z));
                bm.rotate(Axis.YP.rotationDegrees(b.rot.y));
                bm.rotate(Axis.XP.rotationDegrees(b.rot.x));
                emitBox(bm, base, out, b, rig.atlasW, rig.atlasH, packedLight);
            }
        }
        stack.popPose();
    }

    private static void emitBox(Matrix4f m, PoseStack.Pose normalRef, VertexConsumer out, Box b, float aw, float ah, int light) {
        float hx = b.size.x * 0.5f, hy = b.size.y * 0.5f, hz = b.size.z * 0.5f;
        Vector3f a = new Vector3f(hx, 0, 0), bb = new Vector3f(0, hy, 0), c = new Vector3f(0, 0, hz);
        Vector3f[] ns = {
            new Vector3f(0, 0, -hz), new Vector3f(0, 0, hz),
            new Vector3f(hx, 0, 0),  new Vector3f(-hx, 0, 0),
            new Vector3f(0, hy, 0),  new Vector3f(0, -hy, 0)
        };
        Vector3f[] us = {a, new Vector3f(-hx, 0, 0), c, new Vector3f(0, 0, -hz), a, a};
        Vector3f[] vs = {new Vector3f(0, -hy, 0), new Vector3f(0, -hy, 0), new Vector3f(0, -hy, 0),
                         new Vector3f(0, -hy, 0), new Vector3f(0, 0, -hz), c};
        float[][] corners = {{-1, -1}, {1, -1}, {1, 1}, {-1, 1}};
        for (int s = 0; s < 6; s++) {
            float[] uv = b.uv[s];
            float u0 = uv[0] / aw, v0 = uv[1] / ah, u1 = uv[2] / aw, v1 = uv[3] / ah;
            float[][] uvc = {{u0, v0}, {u1, v0}, {u1, v1}, {u0, v1}};
            Vector3f nn = new Vector3f(ns[s]).normalize();
            for (int i = 0; i < 4; i++) {
                float sx = corners[i][0], sy = corners[i][1];
                Vector3f p = new Vector3f(ns[s])
                    .add(new Vector3f(us[s]).mul(sx))
                    .add(new Vector3f(vs[s]).mul(sy));
                out.addVertex(m, p.x, p.y, p.z)
                   .setColor(255, 255, 255, 255)
                   .setUv(uvc[i][0], uvc[i][1])
                   .setOverlay(OverlayTexture.NO_OVERLAY)
                   .setLight(light)
                   .setNormal(normalRef, nn.x, nn.y, nn.z);
            }
        }
    }

    private static void buildCourtyard(ServerPlayer player) {
        ServerLevel level = player.serverLevel();
        level.setDayTime(18000L); // Tidewatch permanent night aesthetic
        int cx = 0, cz = 0;
        for (int x = -14; x <= 14; x++) {
            for (int z = -14; z <= 14; z++) {
                int adx = Math.abs(x), adz = Math.abs(z);
                var floor = (adx == 14 || adz == 14) ? Blocks.POLISHED_BASALT
                    : ((x + z) % 2 == 0 ? Blocks.DEEPSLATE_TILES : Blocks.POLISHED_DEEPSLATE);
                if (adx <= 2 && adz <= 2) floor = Blocks.STONE_BRICKS;
                level.setBlockAndUpdate(new BlockPos(cx + x, STAGE_Y - 1, cz + z), floor.defaultBlockState());
                for (int y = 0; y <= 6; y++) {
                    level.setBlockAndUpdate(new BlockPos(cx + x, STAGE_Y + y, cz + z), Blocks.AIR.defaultBlockState());
                }
            }
        }
        // Corner gothic pillars & hanging lanterns framing permanent-night mood
        int[][] corners = {{-5, -5}, {5, -5}, {-5, 5}, {5, 5}};
        for (int[] cr : corners) {
            for (int y = 0; y <= 3; y++) {
                level.setBlockAndUpdate(new BlockPos(cr[0], STAGE_Y + y, cr[1]), Blocks.DEEPSLATE_BRICK_WALL.defaultBlockState());
            }
            level.setBlockAndUpdate(new BlockPos(cr[0], STAGE_Y + 4, cr[1]),
                Blocks.LANTERN.defaultBlockState().setValue(LanternBlock.HANGING, false));
        }
        // Distant low ruined parapet walls for horizon silhouette
        for (int x = -12; x <= 12; x += 2) {
            level.setBlockAndUpdate(new BlockPos(x, STAGE_Y, 12), Blocks.DEEPSLATE_BRICKS.defaultBlockState());
            level.setBlockAndUpdate(new BlockPos(x, STAGE_Y + 1, 12), Blocks.DEEPSLATE_BRICK_WALL.defaultBlockState());
            level.setBlockAndUpdate(new BlockPos(x, STAGE_Y, -12), Blocks.DEEPSLATE_BRICKS.defaultBlockState());
        }
    }

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if (!ENABLED || finished) return;
        var mc = Minecraft.getInstance();
        try {
            if (failure != null) throw failure;
            if (++ticks > 48000) throw new IllegalStateException("Cosmetics exhibit timeout");
            mc.options.pauseOnLostFocus = false;
            if (!started) {
                if (mc.getOverlay() == null && mc.screen instanceof TitleScreen && mc.isGameLoadFinished()) {
                    rootDir = mc.gameDirectory.toPath().toAbsolutePath().normalize();
                    outDir = rootDir.resolve("frames");
                    Files.createDirectories(outDir);
                    started = true;
                    var rules = new GameRules();
                    for (var k : List.of(GameRules.RULE_DAYLIGHT, GameRules.RULE_WEATHER_CYCLE, GameRules.RULE_DOMOBSPAWNING)) {
                        rules.getRule(k).set(false, null);
                    }
                    var settings = new LevelSettings(SAVE_NAME, GameType.CREATIVE, false, Difficulty.PEACEFUL,
                        true, rules, WorldDataConfiguration.DEFAULT);
                    mc.createWorldOpenFlows().createFreshLevel(SAVE_NAME, settings, new WorldOptions(42L, false, false),
                        ra -> ra.registryOrThrow(Registries.WORLD_PRESET).getHolderOrThrow(WorldPresets.FLAT)
                            .value().createWorldDimensions(), mc.screen);
                }
                return;
            }
            var server = mc.getSingleplayerServer();
            if (server == null || mc.level == null || mc.player == null) return;
            if (!submitted) {
                submitted = true;
                var pid = mc.player.getUUID();
                server.execute(() -> {
                    try {
                        buildCourtyard(server.getPlayerList().getPlayer(pid));
                        stageReady = true;
                    } catch (Exception ex) { failure = ex; }
                });
                return;
            }
            if (!stageReady || mc.screen != null || mc.getOverlay() != null) return;
            loadAllRigs(mc);
            if (camera == null) {
                mc.options.hideGui = true;
                mc.options.showAutosaveIndicator().set(false);
                mc.options.fov().set(50);
                mc.options.guiScale().set(2);
                camera = new ArmorStand(mc.level, 0.5, STAGE_Y + 1.5, -3.5);
                mc.setCameraEntity(camera);
            }
            if (++warmup >= 50 && (mc.levelRenderer.hasRenderedAllSections() || warmup > 120)) {
                recording = true;
            }
        } catch (Exception ex) {
            finished = true;
            ex.printStackTrace();
            mc.stop();
        }
    }

    @SubscribeEvent public static void beforeFrame(RenderFrameEvent.Pre event) {
        if (!ENABLED || !recording || finished || shotIdx >= ACTIVE_SHOTS.size()) return;
        var mc = Minecraft.getInstance();
        Shot s = ACTIVE_SHOTS.get(shotIdx);
        int totalFrames = Math.max(1, (int) Math.round(s.durationSec * FPS));
        double frac = totalFrames <= 1 ? 0.0 : (double) frameIdx / (totalFrames - 1);
        double ang = Math.toRadians(s.orbitStartDeg + (s.orbitEndDeg - s.orbitStartDeg) * frac);
        boolean weaponFx = s.accId.equals("eclipse_chain_wrap") || s.accId.equals("frostbite_shard_sheath");
        double tx = weaponFx ? (0.5 - 13.5 / 16.0) : 0.5;
        double ty = STAGE_Y + s.targetY;
        double tz = weaponFx ? (0.5 - 7.5 / 16.0) : (0.5 + ((s.accId.equals("hearth_ember_trail") || s.accId.equals("salt_crystal_wake")) ? 0.9 : 0.0));
        // Model faces -Z in local space; camera orbits around target
        double cx = tx + Math.sin(ang) * s.distBlocks;
        double cz = tz - Math.cos(ang) * s.distBlocks;
        double cy = STAGE_Y + s.camYOff;
        double dx = tx - cx, dy = ty - cy, dz = tz - cz;
        float yaw = (float) Math.toDegrees(Math.atan2(-dx, dz));
        float pitch = (float) (-Math.toDegrees(Math.atan2(dy, Math.hypot(dx, dz))));
        camera.setPos(cx, cy - camera.getEyeHeight(), cz);
        camera.xo = camera.getX(); camera.yo = camera.getY(); camera.zo = camera.getZ();
        camera.yRotO = yaw; camera.xRotO = pitch;
        camera.setYRot(yaw); camera.setYHeadRot(yaw); camera.setXRot(pitch);
        mc.setCameraEntity(camera);
    }

    @SubscribeEvent public static void renderStage(RenderLevelStageEvent event) {
        if (!ENABLED || !recording || finished || shotIdx >= ACTIVE_SHOTS.size()) return;
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        var mc = Minecraft.getInstance();
        Shot s = ACTIVE_SHOTS.get(shotIdx);
        double tSec = ((double) frameIdx / FPS) * s.speedScale;
        PoseStack stack = event.getPoseStack();
        var camPos = event.getCamera().getPosition();
        var buffers = mc.renderBuffers().bufferSource();

        stack.pushPose();
        stack.translate(0.5 - camPos.x, STAGE_Y - camPos.y, 0.5 - camPos.z);

        Rig hero = s.hero.equals("NONE") ? null : HERO_RIGS.get(s.hero);
        if (hero != null) {
            // Static head masks use hero rest pose so un-parented exhibit rendering doesn't drift off the head bone
            double heroTime = s.accId.equals("porcelain_half_mask") ? -1.0 : tSec * 0.65;
            renderRig(stack, buffers.getBuffer(RenderType.entityCutoutNoCull(hero.texLoc)), hero, null, LIGHT, heroTime, 0, 0, 0);
        }
        Rig cos = COSMETIC_RIGS.get(s.accId);
        if (cos != null) {
            float[] off = cos.classOffsets.getOrDefault(s.hero, new float[]{0, 0, 0});
            renderRig(stack, buffers.getBuffer(RenderType.entityCutoutNoCull(cos.texLoc)), cos, null, LIGHT, tSec, off[0], off[1], off[2]);
            if (cos.emLoc != null) {
                renderRig(stack, buffers.getBuffer(RenderType.eyes(cos.emLoc)), cos, cos.emLoc, FULL_LIGHT, tSec, off[0], off[1], off[2]);
            }
        }
        stack.popPose();
        buffers.endBatch();
    }

    @SubscribeEvent public static void afterFrame(RenderFrameEvent.Post event) {
        if (!ENABLED || !recording || finished) return;
        var mc = Minecraft.getInstance();
        if (shotIdx >= ACTIVE_SHOTS.size()) {
            finished = true;
            mc.stop();
            return;
        }
        try {
            Shot s = ACTIVE_SHOTS.get(shotIdx);
            int totalFrames = Math.max(1, (int) Math.round(s.durationSec * FPS));
            Path clipDir = outDir.resolve(s.accId + "_" + s.speedTag);
            Files.createDirectories(clipDir);
            NativeImage img = Screenshot.takeScreenshot(mc.getMainRenderTarget());
            try {
                Path fpath = clipDir.resolve(String.format("f_%04d.png", frameIdx));
                img.writeToFile(fpath);
                if (!STILL_SAVED.contains(s.accId) && (totalFrames <= 3 ? frameIdx == 0 : frameIdx == totalFrames / 3)) {
                    STILL_SAVED.add(s.accId);
                    Path stillDir = outDir.resolve("_stills");
                    Files.createDirectories(stillDir);
                    img.writeToFile(stillDir.resolve("mc_" + s.accId + ".png"));
                }
            } finally {
                img.close();
            }
            frameIdx++;
            if (frameIdx >= totalFrames) {
                System.out.println("MC SHOT DONE: " + s.accId + "_" + s.speedTag + " (" + totalFrames + " frames)");
                frameIdx = 0;
                shotIdx++;
                if (shotIdx >= ACTIVE_SHOTS.size()) {
                    finished = true;
                    mc.stop();
                }
            }
        } catch (Exception ex) {
            finished = true;
            ex.printStackTrace();
            mc.stop();
        }
    }
}
