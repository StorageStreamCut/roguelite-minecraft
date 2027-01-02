package dev.lastcitadel.client.classselect;

import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.client.CitadelUi;
import dev.lastcitadel.client.animation.ClassFigure;
import dev.lastcitadel.client.animation.ClassFigure.Layer;
import dev.lastcitadel.gameplay.Hero;
import java.io.IOException;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Optional;
import net.minecraft.Util;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterClientReloadListenersEvent;
import org.joml.Matrix4f;
import static dev.lastcitadel.api.Contract.*;

/** UI-only C-R04 figures and C-R05 poses. Nothing is bound to the level or a gameplay event. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class WeaponPreview {
    private WeaponPreview() {}
    private record Display(Hero hero, String bone) {}
    private static final Map<Display, Optional<ClassFigure>> MODELS = new HashMap<>();

    @SubscribeEvent public static void reload(RegisterClientReloadListenersEvent event) {
        event.registerReloadListener((ResourceManagerReloadListener) manager -> MODELS.clear());
    }

    private static Optional<ClassFigure> load(Display display) {
        try {
            var figure = ClassFigure.load(Minecraft.getInstance().getResourceManager(), display.hero.key.getPath());
            if (display.bone != null) {
                // A separate display instance masks the body, keeping the complete approved subtree.
                var visible = new HashSet<>(figure.getAnyDescendantWithName(display.bone)
                        .orElseThrow().getAllParts().toList());
                figure.root().getAllParts().forEach(part -> part.skipDraw = !visible.contains(part));
            }
            return Optional.of(figure);
        } catch (IOException | RuntimeException error) {
            LastCitadel.LOG.warn("Cannot load preview {}", display, error);
            return Optional.empty();
        }
    }

    public static void character(CitadelUi ui, Hero hero, int x, int feet, float scale, float yaw,
                                 boolean dagger, long sinceSwap) {
        long time = Util.getMillis();
        Layer action = new Layer("idle", time, 1);
        if (hero == Hero.RANGER) {
            if (sinceSwap < 1180) action = new Layer("stab", (dagger ? 0 : 2120) + sinceSwap, 1);
            else if (dagger) action = new Layer("dagger_idle", time, 1);
        }
        draw(ui, new Display(hero, null), x, feet, scale, yaw, 0, 0, 0, 0, action);
    }

    /** Allow future sculpted item assets, but never promote generated handhelds to 3D previews. */
    public static boolean available(ResourceLocation item) {
        if (fromFigure(item)) return true;
        var stack = new ItemStack(BuiltInRegistries.ITEM.get(item));
        if (stack.isEmpty()) return false;
        var mc = Minecraft.getInstance();
        var model = mc.getItemRenderer().getModel(stack, mc.level, null, 0);
        return model.isGui3d() && model != mc.getModelManager().getMissingModel();
    }

    private static boolean fromFigure(ResourceLocation item) {
        return MOD_ID.equals(item.getNamespace()) && switch (item.getPath()) {
            case "sword_shield", "citadel_shield", "short_bow", "dagger", "staff", "wand" -> true;
            default -> false;
        };
    }

    /** Size is the bounding height on the local menu grid, centred at x,y. */
    public static void equipment(CitadelUi ui, ResourceLocation item, int x, int y, int size, float angle) {
        if (!fromFigure(item)) {
            if (available(item)) {
                var mc = Minecraft.getInstance();
                var stack = ui.g.pose();
                stack.pushPose();
                try {
                    stack.translate(x, y, 190);
                    stack.scale(size, -size, size);
                    stack.mulPose(Axis.YP.rotationDegrees(angle - 22));
                    stack.mulPose(Axis.XP.rotationDegrees(12));
                    mc.getItemRenderer().renderStatic(new ItemStack(BuiltInRegistries.ITEM.get(item)),
                            ItemDisplayContext.GUI, LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY,
                            stack, ui.g.bufferSource(), mc.level, 0);
                    ui.g.flush();
                } finally {
                    stack.popPose();
                }
            }
            return;
        }
        float unit = size / 208f;
        long clock = Util.getMillis();
        y += Math.round((float)Math.sin((clock % 4200) * Math.PI / 2100) * 2 * unit);
        var idle = new Layer("idle", clock, 1);
        switch (item.getPath()) {
            case "sword_shield" -> {
                draw(ui, new Display(Hero.WARRIOR, "shield"), x + 40 * unit, y + 24 * unit, 94 * unit,
                        angle - 27, -7, -6, 0, 1, idle);
                draw(ui, new Display(Hero.WARRIOR, "sword_shield"), x - 48 * unit, y, 67 * unit,
                        angle + 17, -8, -14, 0, 16, idle);
            }
            case "citadel_shield" -> draw(ui, new Display(Hero.WARRIOR, "shield"), x, y, 145 * unit,
                    angle - 27, -7, -6, 0, 1, idle);
            case "short_bow" -> draw(ui, new Display(Hero.RANGER, "short_bow"), x, y, 110 * unit,
                    angle - 31, 9, -23, -2, 0, idle);
            case "dagger" -> draw(ui, new Display(Hero.RANGER, "dagger"), x, y, 181 * unit,
                    angle + 23, 8, -38, 0, 4, idle);
            case "staff" -> draw(ui, new Display(Hero.MAGE, "staff"), x, y, 88 * unit,
                    angle + 23, -7, -19, 0, 9, idle);
            case "wand" -> draw(ui, new Display(Hero.PRIEST, "book_spine"), x, y, 222 * unit,
                    angle - 15, 17, -8, 0, 0, idle);
            default -> { }
        }
    }

    private static void draw(CitadelUi ui, Display display, float x, float y, float scale, float yaw,
                             float pitch, float roll, float cx, float cy, Layer pose) {
        var model = MODELS.computeIfAbsent(display, WeaponPreview::load);
        if (model.isEmpty()) {
            ui.center("Модель недоступна", (int)x, (int)y - 12, 144, ui.theme.subtle);
            return;
        }
        var figure = model.get();
        var g = ui.g;
        var stack = g.pose();
        g.flush();
        stack.pushPose();
        try {
            if (display.hero == Hero.PRIEST)
                figure.pose(pose, new Layer("hover", Util.getMillis(), 1));
            else figure.pose(pose);
            if (display.bone == null) {
                // A long sword can sweep outside the panel at some angles. Fit the posed vertices
                // before submitting them. Keep the feet fixed and pan only as far as necessary.
                var bounds = new Extent();
                var test = new PoseStack();
                test.mulPose(Axis.YP.rotationDegrees(yaw));
                figure.renderToBuffer(test, bounds, 0, 0, -1);
                scale = Math.min(scale, Math.min(222f / (bounds.right - bounds.left),
                        224f / (bounds.top - bounds.bottom)));
                float leftLimit = -111 - bounds.left * scale;
                float rightLimit = 111 - bounds.right * scale;
                x += Math.max(leftLimit, Math.min(rightLimit, 0));
                y += scale * bounds.bottom;
            }
            stack.translate(x, y, 190);
            stack.scale(scale, -scale, scale);
            stack.mulPose(Axis.ZP.rotationDegrees(roll));
            stack.mulPose(Axis.XP.rotationDegrees(pitch));
            stack.mulPose(Axis.YP.rotationDegrees(yaw));
            if (display.bone != null) {
                // Undo the animated grip, not the book pages, limbs or string below it.
                var grip = new PoseStack();
                figure.toBone(grip, display.bone);
                stack.translate(-cx / 16f, -cy / 16f, 0);
                stack.scale(1, 1, -1);
                stack.mulPose(new Matrix4f(grip.last().pose()).invert());
            }
            Lighting.setupForEntityInInventory();
            var out = g.bufferSource().getBuffer(RenderType.entityCutoutNoCull(figure.texture()));
            figure.renderToBuffer(stack, out, LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, -1);
            g.flush();
        } catch (RuntimeException error) {
            MODELS.put(display, Optional.empty());
            LastCitadel.LOG.warn("Preview unavailable until next reload {}", display, error);
        } finally {
            stack.popPose();
            Lighting.setupFor3DItems();
        }
    }

    private static final class Extent implements VertexConsumer {
        float left = Float.POSITIVE_INFINITY, bottom = left, right = -left, top = right;
        public VertexConsumer addVertex(float x, float y, float z) {
            left = Math.min(left, x);
            right = Math.max(right, x);
            bottom = Math.min(bottom, y);
            top = Math.max(top, y);
            return this;
        }
        public VertexConsumer setColor(int r, int g, int b, int a) { return this; }
        public VertexConsumer setUv(float u, float v) { return this; }
        public VertexConsumer setUv1(int u, int v) { return this; }
        public VertexConsumer setUv2(int u, int v) { return this; }
        public VertexConsumer setNormal(float x, float y, float z) { return this; }
    }
}
