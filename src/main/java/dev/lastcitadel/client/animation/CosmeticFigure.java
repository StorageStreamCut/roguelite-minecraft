package dev.lastcitadel.client.animation;

import com.google.gson.JsonParser;
import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.client.CitadelUi;
import java.io.IOException;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.animation.AnimationDefinition;
import net.minecraft.client.animation.KeyframeAnimations;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;
import net.minecraft.world.entity.Entity;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterClientReloadListenersEvent;
import org.joml.Vector3f;
import static dev.lastcitadel.api.Contract.*;

/** Read-only fitting room for the six signed-off figures. No world entity or profile state. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class CosmeticFigure extends HierarchicalModel<Entity> {
    private static final Map<ResourceLocation, Optional<CosmeticFigure>> MODELS = new HashMap<>();
    private final Map<String, Node> skeleton = new LinkedHashMap<>();
    private final ResourceLocation texture, glow;
    private final AnimationDefinition idle;
    private final Vector3f scratch = new Vector3f();

    @SubscribeEvent public static void reload(RegisterClientReloadListenersEvent event) {
        event.registerReloadListener((ResourceManagerReloadListener) manager -> MODELS.clear());
    }

    private record Node(Node parent, ModelPart part, FigureMesh mesh) {
        void transform(PoseStack stack) {
            if (parent != null) parent.transform(stack);
            part.translateAndRotate(stack);
        }
    }

    private CosmeticFigure(ResourceLocation key) throws IOException {
        var path = key.withPrefix("figures/cosmetics/").withSuffix(".json");
        try (var reader = Minecraft.getInstance().getResourceManager().openAsReader(path)) {
            var json = JsonParser.parseReader(reader).getAsJsonObject();
            texture = ResourceLocation.parse(json.get("texture").getAsString());
            glow = ResourceLocation.parse(json.get("emissive_texture").getAsString());
            var atlas = json.getAsJsonArray("atlas");
            var nodes = json.getAsJsonObject("nodes");
            for (var name : nodes.keySet()) {
                var node = nodes.getAsJsonObject(name);
                var parent = node.get("parent");
                var offset = FigureMesh.vector(node.getAsJsonArray("offset"));
                var a = FigureMesh.vector(node.getAsJsonArray("rotation")).mul(FigureMesh.RAD);
                var part = new ModelPart(List.of(), Map.of());
                part.setInitialPose(PartPose.offsetAndRotation(offset.x, offset.y, offset.z, a.x, a.y, a.z));
                // The spawn reference includes a mannequin. Fit the actual ring only.
                part.skipDraw = key.equals(id("eclipse_ascension_spawn")) && !name.equals("spawn_ring");
                var ancestor = parent.isJsonNull() ? null : skeleton.get(parent.getAsString());
                if (ancestor == null && !name.equals("root")) throw new IOException("Missing parent of " + name);
                skeleton.put(name, new Node(ancestor, part, FigureMesh.bake(node.getAsJsonArray("boxes"), atlas)));
            }
            idle = json.get("animated").getAsBoolean()
                    ? getAnimation(key.withPrefix("cosmetics/").withSuffix("/idle")).get() : null;
        }
    }

    private static Optional<CosmeticFigure> load(ResourceLocation key) {
        try {
            return Optional.of(new CosmeticFigure(key));
        } catch (IOException | RuntimeException error) {
            LastCitadel.LOG.warn("Cannot load fitting room model {}", key, error);
            return Optional.empty();
        }
    }

    @Override public ModelPart root() { return skeleton.get("root").part; }

    @Override public Optional<ModelPart> getAnyDescendantWithName(String name) {
        return Optional.ofNullable(skeleton.get(name)).map(Node::part);
    }

    @Override public void setupAnim(Entity actor, float swing, float amount, float age, float yaw, float pitch) {
        for (var node : skeleton.values()) node.part.resetPose();
        if (idle != null) KeyframeAnimations.animate(this, idle, Util.getMillis(), 1, scratch);
    }

    @Override public void renderToBuffer(PoseStack stack, VertexConsumer out, int light, int overlay, int tint) {
        for (var node : skeleton.values()) {
            if (node.part.skipDraw) continue;
            stack.pushPose();
            node.transform(stack);
            node.mesh.draw(stack.last(), out, light, overlay, tint);
            stack.popPose();
        }
    }

    /** Same local axes and depth origin as InventoryScreen. The miniature has its own orbit centre. */
    public static void draw(CitadelUi ui, ResourceLocation key, int x, int y, float scale, float yaw, float pitch,
                            float cx, float cy, float cz) {
        var lookup = MODELS.computeIfAbsent(key, CosmeticFigure::load);
        if (lookup.isEmpty()) {
            ui.center("Нет модели", x, y - 10, 98, ui.theme.subtle);
            return;
        }
        var model = lookup.get();
        var g = ui.g;
        var stack = g.pose();
        g.flush();
        stack.pushPose();
        try {
            model.setupAnim(null, 0, 0, 0, 0, 0);
            stack.translate(x, y, 50);
            stack.scale(-scale, -scale, -scale);
            stack.mulPose(Axis.XP.rotationDegrees(pitch));
            stack.mulPose(Axis.YP.rotationDegrees(yaw));
            boolean fitting = cx == 0 && cy == 0 && cz == 0;
            if (fitting && (key.equals(id("plague_beak_visor")) || key.equals(id("wyrm_ridge_pauldron")))) {
                // PlayerRenderer scales the body to 15/16. The mask follows the neck pivot even
                // when the player was looking up or down on approach. Miniatures orbit independently.
                stack.scale(.9375f, .9375f, .9375f);
                var player = Minecraft.getInstance().player;
                if (key.equals(id("plague_beak_visor")) && player != null) {
                    stack.translate(0, 1.5f, 0);
                    stack.mulPose(Axis.XP.rotationDegrees(-player.getXRot()));
                    stack.translate(0, -1.5f, 0);
                }
            }
            stack.translate(-cx / 16f, -cy / 16f, -cz / 16f);
            Lighting.setupForEntityInInventory();
            model.renderToBuffer(stack, g.bufferSource().getBuffer(RenderType.entityCutoutNoCull(model.texture)),
                    LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, -1);
            model.renderToBuffer(stack, g.bufferSource().getBuffer(RenderType.eyes(model.glow)),
                    LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, -1);
            g.flush();
        } finally {
            stack.popPose();
            Lighting.setupFor3DItems();
        }
    }
}
