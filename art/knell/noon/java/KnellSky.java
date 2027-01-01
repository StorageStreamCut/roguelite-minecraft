package dev.lastcitadel.client.combat;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.util.function.BooleanSupplier;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.FogRenderer.FogMode;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.material.FogType;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;

import static dev.lastcitadel.api.Contract.MOD_ID;

/** The fixed eclipse belongs only to the Knell study biome and its local resource pack. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class KnellSky {
    private static final ResourceKey<Biome> ASH = ResourceKey.create(Registries.BIOME,
            ResourceLocation.fromNamespaceAndPath(MOD_ID, "knell_ash"));
    private static final ResourceLocation SKY =
            ResourceLocation.fromNamespaceAndPath(MOD_ID, "textures/environment/knell_overcast.png");
    private static final int COLUMNS = 96, ROWS = 28;
    private static final Point[] DOME = dome();
    private static BooleanSupplier shaders;

    private KnellSky() {}

    // Keep Iris completely optional, including when installed with its pack switched off.
    private static BooleanSupplier shaderCheck() {
        if (!ModList.get().isLoaded("iris")) return () -> false;
        try {
            var api = Class.forName("net.irisshaders.iris.api.v0.IrisApi");
            var instance = api.getMethod("getInstance").invoke(null);
            var active = api.getMethod("isShaderPackInUse");
            return () -> {
                try {
                    return Boolean.TRUE.equals(active.invoke(instance));
                } catch (ReflectiveOperationException ignored) {
                    return true;
                }
            };
        } catch (ReflectiveOperationException | LinkageError ignored) {
            return () -> true; // Leave an unknown shader pipeline in charge of its own sky.
        }
    }

    private static boolean visible(Camera camera) {
        var mc = Minecraft.getInstance();
        if (mc.level == null || camera.getFluidInCamera() != FogType.NONE
                || !mc.level.getBiome(camera.getBlockPosition()).is(ASH)) return false;
        if (camera.getEntity() instanceof LivingEntity eye
                && (eye.hasEffect(MobEffects.BLINDNESS) || eye.hasEffect(MobEffects.DARKNESS))) return false;
        if (shaders == null) shaders = shaderCheck();
        return !shaders.getAsBoolean() && mc.getResourceManager().getResource(SKY).isPresent();
    }

    @SubscribeEvent
    public static void mist(ViewportEvent.RenderFog event) {
        if (event.getMode() != FogMode.FOG_TERRAIN || event.getFarPlaneDistance() < 40
                || !visible(event.getCamera())) return;
        event.setNearPlaneDistance(Math.min(event.getNearPlaneDistance(), 9));
        event.setFarPlaneDistance(Math.min(event.getFarPlaneDistance(), 101));
        event.setCanceled(true);
    }

    @SubscribeEvent
    public static void coldLight(ViewportEvent.ComputeFogColor event) {
        if (!visible(event.getCamera())) return;
        event.setRed(138f / 255);
        event.setGreen(151f / 255);
        event.setBlue(157f / 255);
    }

    private record Point(float x, float y, float z, float u, float v) {}

    private static Point[] dome() {
        var mesh = new Point[(COLUMNS + 1) * (ROWS + 1)];
        for (int j = 0; j <= ROWS; j++) {
            double v = (double) j / ROWS;
            double altitude = Math.toRadians(90 - 100 * v);
            double radius = Math.cos(altitude) * 32;
            for (int i = 0; i <= COLUMNS; i++) {
                double u = (double) i / COLUMNS;
                double longitude = (u - .5) * 2 * Math.PI;
                mesh[j * (COLUMNS + 1) + i] = new Point((float) (Math.sin(longitude) * radius),
                        (float) (Math.sin(altitude) * 32), (float) (-Math.cos(longitude) * radius),
                        (float) u, (float) v);
            }
        }
        return mesh;
    }

    @SubscribeEvent
    public static void eclipse(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_SKY || !visible(event.getCamera())) return;
        var view = event.getModelViewMatrix();
        var previous = RenderSystem.getShader();
        int texture = RenderSystem.getShaderTexture(0);
        RenderSystem.depthMask(false);
        try {
            RenderSystem.setShader(GameRenderer::getPositionTexShader);
            RenderSystem.setShaderTexture(0, SKY);
            var builder = Tesselator.getInstance().begin(VertexFormat.Mode.TRIANGLE_STRIP, DefaultVertexFormat.POSITION_TEX);
            for (int j = 0; j < ROWS; j++) {
                for (int i = 0; i <= COLUMNS; i++) {
                    int k = j * (COLUMNS + 1) + i;
                    Point a = DOME[k], b = DOME[k + COLUMNS + 1];
                    // Double the first and last vertex to separate the strips.
                    if (i == 0) builder.addVertex(view, b.x, b.y, b.z).setUv(b.u, b.v);
                    builder.addVertex(view, b.x, b.y, b.z).setUv(b.u, b.v);
                    builder.addVertex(view, a.x, a.y, a.z).setUv(a.u, a.v);
                    if (i == COLUMNS) builder.addVertex(view, a.x, a.y, a.z).setUv(a.u, a.v);
                }
            }
            BufferUploader.drawWithShader(builder.buildOrThrow());
        } finally {
            RenderSystem.setShaderTexture(0, texture);
            RenderSystem.setShader(() -> previous);
            RenderSystem.depthMask(true);
        }
    }
}
