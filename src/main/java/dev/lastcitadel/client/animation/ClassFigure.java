package dev.lastcitadel.client.animation;

import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.io.IOException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.client.animation.AnimationDefinition;
import net.minecraft.client.animation.KeyframeAnimations;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.client.entity.animation.json.AnimationHolder;
import org.joml.Vector3f;

/**
 * Client render-thread model for C-R04 figures. Load once per class after resource reload.
 * Call pose just before drawing each actor. Clocks, weights and gameplay events belong to the caller.
 * Local origin at the soles, +Y up, +Z forward after the conversion in renderToBuffer.
 */
public final class ClassFigure extends HierarchicalModel<Entity> {
    public record Layer(String clip, long millis, float weight) {
        public Layer {
            if (millis < 0 || !(weight >= 0 && weight <= 1)) {
                throw new IllegalArgumentException("Invalid layer time or weight: " + clip);
            }
        }
    }

    private final String hero;
    private final ResourceLocation texture;
    private final Map<String, AnimationHolder> clips = new HashMap<>();
    private final Map<String, Bone> bones = new LinkedHashMap<>();
    private final Vector3f scratch = new Vector3f();
    private final Bone root;

    public static ClassFigure load(ResourceManager resources, String hero) throws IOException {
        var path = ResourceLocation.fromNamespaceAndPath("lastcitadel", "figures/motion/" + hero + ".json");
        try (var in = resources.openAsReader(path)) {
            return new ClassFigure(hero, JsonParser.parseReader(in).getAsJsonObject());
        }
    }

    private ClassFigure(String hero, JsonObject model) {
        this.hero = hero;
        texture = ResourceLocation.parse(model.get("texture").getAsString());
        var atlas = model.getAsJsonArray("atlas");
        var nodes = model.getAsJsonObject("nodes");
        for (String name : nodes.keySet()) {
            var node = nodes.getAsJsonObject(name);
            var parent = node.get("parent");
            Bone ancestor = parent.isJsonNull() ? null : requireBone(parent.getAsString());
            var bone = new Bone(ancestor, node, FigureMesh.bake(node.getAsJsonArray("boxes"), atlas));
            bones.put(name, bone);
            if (ancestor != null) {
                ancestor.children.add(bone);
                ancestor.parts.put(name, bone.part);
            }
        }
        root = requireBone("root");
    }

    public ResourceLocation texture() {
        return texture;
    }

    public AnimationDefinition clip(String name) {
        AnimationHolder holder = clips.computeIfAbsent(name, key ->
                getAnimation(ResourceLocation.fromNamespaceAndPath("lastcitadel", "classes/" + hero + "/" + key)));
        if (!holder.isBound()) throw new IllegalStateException("Missing animation " + holder.key());
        return holder.get();
    }

    private Bone requireBone(String name) {
        Bone bone = bones.get(name);
        if (bone == null) throw new IllegalArgumentException("Unknown bone " + hero + "/" + name);
        return bone;
    }

    @Override public ModelPart root() {
        return root.part;
    }

    @Override public Optional<ModelPart> getAnyDescendantWithName(String name) {
        return Optional.ofNullable(bones.get(name)).map(bone -> bone.part);
    }

    @Override public void setupAnim(Entity actor, float swing, float amount, float age, float yaw, float pitch) {
        pose(new Layer("idle", Math.max(0, Math.round(age * 50)), 1));
    }

    /** Sum primary weights to one. hurt, hover and turn are independent additive layers. */
    public void pose(Layer... layers) {
        for (Bone bone : bones.values()) bone.part.resetPose();
        for (Layer layer : layers) {
            if (layer.weight() > 0) {
                KeyframeAnimations.animate(this, clip(layer.clip()), layer.millis(), layer.weight(), scratch);
            }
        }
    }

    /** Transform the caller's stack to a grip, page or other named pivot after posing. */
    public void toBone(PoseStack stack, String name) {
        stack.scale(1, 1, -1);
        requireBone(name).transform(stack);
    }

    @Override public void renderToBuffer(PoseStack stack, VertexConsumer out, int light, int overlay, int color) {
        stack.pushPose();
        stack.scale(1, 1, -1);
        root.draw(stack, out, light, overlay, color);
        stack.popPose();
    }

    private static final class Bone {
        final Bone parent;
        final List<Bone> children = new ArrayList<>();
        final Map<String, ModelPart> parts = new LinkedHashMap<>();
        final ModelPart part = new ModelPart(List.of(), parts);
        final FigureMesh mesh;

        Bone(Bone parent, JsonObject node, FigureMesh mesh) {
            this.parent = parent;
            this.mesh = mesh;
            var offset = FigureMesh.vector(node.getAsJsonArray("offset"));
            var angle = FigureMesh.vector(node.getAsJsonArray("rotation")).mul(FigureMesh.RAD);
            part.setInitialPose(PartPose.offsetAndRotation(offset.x, offset.y, offset.z, angle.x, angle.y, angle.z));
            part.resetPose();
        }

        void transform(PoseStack stack) {
            if (parent != null) parent.transform(stack);
            part.translateAndRotate(stack);
        }

        void draw(PoseStack stack, VertexConsumer out, int light, int overlay, int color) {
            if (!part.visible) return;
            stack.pushPose();
            part.translateAndRotate(stack);
            if (!part.skipDraw) mesh.draw(stack.last(), out, light, overlay, color);
            for (Bone child : children) child.draw(stack, out, light, overlay, color);
            stack.popPose();
        }
    }
}
