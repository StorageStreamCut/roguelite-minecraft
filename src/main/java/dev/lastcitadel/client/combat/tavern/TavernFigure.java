package dev.lastcitadel.client.combat.tavern;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.lastcitadel.gameplay.tavern.Role;
import java.io.IOException;
import java.util.*;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** D-R02 geometry. Expand only the six approved bindings. Bake rotated boxes and UVs once,
 * preserving the local socket hierarchy instead of binding a second copy of held items. */
final class TavernFigure {
    static final float RAD = (float) Math.PI / 180;
    private static final String[] FACES = {"north", "south", "east", "west", "up", "down"};
    private static final int[][] AXES = {{-3,1,-2},{3,-1,-2},{1,3,-2},{-1,-3,-2},{2,1,-3},{-2,1,3}};
    final ResourceLocation texture;
    final float scale, hip;
    final String mug;
    final Set<String> pack = new HashSet<>(), hands = new HashSet<>();
    final Map<String, Vector3f> presentation = new HashMap<>();
    private final Bone root;

    static JsonObject read(ResourceManager resources, String name) throws IOException {
        try (var reader = resources.openAsReader(ResourceLocation.parse(name))) {
            return JsonParser.parseReader(reader).getAsJsonObject();
        }
    }

    static Map<Role, TavernFigure> load(ResourceManager resources, JsonObject catalog) throws IOException {
        var result = new EnumMap<Role, TavernFigure>(Role.class);
        var library = read(resources, catalog.get("library").getAsString());
        var bindings = new HashMap<String, String>();
        for (var b : catalog.getAsJsonArray("bindings")) {
            var entry = b.getAsJsonObject();
            String id = entry.get("npcId").getAsString();
            if (bindings.put(id, entry.get("figureId").getAsString()) != null)
                throw new IllegalArgumentException("Duplicate binding " + id);
        }
        for (Role role : Role.values()) {
            String id = Objects.requireNonNull(bindings.get(role.npcId()), role.tag);
            for (var f : catalog.getAsJsonArray("figures")) {
                var figure = f.getAsJsonObject();
                if (figure.has("geometry")) {
                    if (id.equals(figure.get("id").getAsString()))
                        result.put(role, new TavernFigure(read(resources, figure.get("geometry").getAsString()), null));
                } else for (var v : figure.getAsJsonArray("variants")) {
                    var variant = v.getAsJsonObject();
                    if (id.equals(variant.get("figureId").getAsString())) result.put(role, new TavernFigure(library, variant));
                }
            }
            if (!result.containsKey(role)) throw new IllegalArgumentException("Missing figure " + id);
        }
        return result;
    }

    private TavernFigure(JsonObject geometry, JsonObject look) {
        var nodes = geometry.getAsJsonObject("nodes").deepCopy();
        texture = ResourceLocation.parse(geometry.get("texture").getAsString());
        JsonObject standing;
        if (look == null) {
            scale = geometry.has("scale") ? geometry.get("scale").getAsFloat() : 1;
            standing = geometry.getAsJsonObject("poses").getAsJsonObject("presentation");
        } else {
            scale = look.get("scale").getAsFloat();
            standing = look.getAsJsonObject("presentation");
            for (var part : look.getAsJsonObject("parts").entrySet()) {
                var module = geometry.getAsJsonObject("modules").getAsJsonObject(part.getValue().getAsString());
                module.entrySet().forEach(e -> {
                    if (nodes.has(e.getKey())) throw new IllegalArgumentException("Duplicate bone " + e.getKey());
                    nodes.add(e.getKey(), e.getValue());
                });
            }
        }
        standing.entrySet().forEach(e -> presentation.put(e.getKey(), vector(e.getValue().getAsJsonArray())));
        hip = vector(nodes.getAsJsonObject("torso").getAsJsonArray("offset")).y;
        mug = nodes.has("stein") ? "stein" : nodes.has("tankard") ? "tankard" : null;
        var bones = new HashMap<String, Bone>();
        var atlas = geometry.getAsJsonArray("atlas");
        for (var e : nodes.entrySet()) {
            var node = e.getValue().getAsJsonObject();
            var vertices = new ArrayList<Vertex>();
            for (var box : node.getAsJsonArray("boxes")) bake(vertices, box.getAsJsonObject(), atlas);
            bones.put(e.getKey(), new Bone(e.getKey(), vector(node.getAsJsonArray("offset")),
                    vertices.toArray(Vertex[]::new), new ArrayList<>()));
        }
        root = Objects.requireNonNull(bones.get("root"));
        for (var e : nodes.entrySet()) {
            var link = e.getValue().getAsJsonObject().get("parent");
            if (link.isJsonNull()) continue;
            String parent = link.getAsString();
            bones.get(parent).children.add(bones.get(e.getKey()));
            if (parent.equals("back")) pack.add(e.getKey());
            if (parent.startsWith("grip_")) hands.add(e.getKey());
        }
    }

    static Vector3f vector(JsonArray v) {
        return new Vector3f(v.get(0).getAsFloat(), v.get(1).getAsFloat(), v.get(2).getAsFloat());
    }

    static Quaternionf rotation(Vector3f angle) {
        return new Quaternionf().rotateZYX(RAD * angle.z, RAD * angle.y, RAD * angle.x);
    }

    private static Vector3f axis(int code, Vector3f size) {
        int i = Math.abs(code) - 1;
        return new Vector3f().setComponent(i, Math.signum(code) * size.get(i) * .5f);
    }

    private record Vertex(Vector3f pos, Vector3f normal, float u, float v) {}

    private static void bake(List<Vertex> vertices, JsonObject box, JsonArray atlas) {
        var center = vector(box.getAsJsonArray("center"));
        var q = rotation(vector(box.getAsJsonArray("rotation")));
        var size = vector(box.getAsJsonArray("size"));
        for (int i = 0; i < FACES.length; i++) {
            var uv = box.getAsJsonObject("uv").getAsJsonArray(FACES[i]);
            var n = axis(AXES[i][0], size);
            var u = axis(AXES[i][1], size);
            var v = axis(AXES[i][2], size);
            var normal = new Vector3f(n).normalize().rotate(q);
            for (int k = 0; k < 4; k++) {
                int a = k == 1 || k == 2 ? 1 : -1;
                int b = k >= 2 ? 1 : -1;
                var point = new Vector3f(n).fma(a, u).fma(b, v).rotate(q).add(center);
                vertices.add(new Vertex(point, normal, uv.get(a > 0 ? 2 : 0).getAsFloat() / atlas.get(0).getAsFloat(),
                        uv.get(b > 0 ? 3 : 1).getAsFloat() / atlas.get(1).getAsFloat()));
            }
        }
    }

    void draw(PoseStack stack, VertexConsumer out, int light, Household.Pose pose) {
        float s = scale / 16;
        stack.scale(s, s, -s);
        root.draw(stack, out, light, pose);
    }

    private record Bone(String name, Vector3f offset, Vertex[] vertices, List<Bone> children) {
        void draw(PoseStack stack, VertexConsumer out, int light, Household.Pose pose) {
            if (pose.hidden.contains(name)) return;
            stack.pushPose();
            var delta = pose.channels.get(name.equals("root") ? "move" : "shift_" + name);
            stack.translate(offset.x, offset.y, offset.z);
            if (delta != null) stack.translate(delta.x * pose.h, delta.y * pose.h, delta.z * pose.h);
            var angle = pose.channels.get(name);
            if (angle != null) stack.mulPose(rotation(angle));
            var transform = stack.last();
            for (Vertex v : vertices) {
                out.addVertex(transform.pose(), v.pos.x, v.pos.y, v.pos.z).setColor(255,255,255,255)
                        .setUv(v.u, v.v).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light)
                        .setNormal(transform, v.normal.x, v.normal.y, v.normal.z);
            }
            for (var bone : children) bone.draw(stack, out, light, pose);
            stack.popPose();
        }
    }
}
