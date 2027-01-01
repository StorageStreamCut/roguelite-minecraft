package dev.lastcitadel.exhibit;

import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import dev.lastcitadel.client.animation.ClassFigure;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.decoration.ArmorStand;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import net.neoforged.neoforge.client.event.RenderGuiEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import net.neoforged.neoforge.client.event.ViewportEvent;
import org.joml.Vector3f;

/** Development-only film shoot. No hooks are shipped in the mod. */
@EventBusSubscriber(modid = "lastcitadel", value = Dist.CLIENT)
public final class MotionView {
    private static final boolean ENABLED = "motion".equals(System.getProperty("lastcitadel.probe"));
    private static final Film[] FILMS = Review.CLASSES ? Repertoire.select()
            : Review.ENABLED ? Review.FILMS : Study.FILMS;
    private static final int LIGHT = 15728880;
    private static final RenderType SHADOW = RenderType.entityShadow(ResourceLocation.withDefaultNamespace("textures/misc/shadow.png"));
    private static volatile boolean ready;
    private static volatile Exception failure;
    private static boolean started, submitted, finished, recording, drawn;
    private static int ticks, warmup, index, frame;
    private static Path root;
    private static ArmorStand camera;
    private static Study.Frame shot;
    private static ClassFigure figure;
    private static Movie movie;

    private static void stop(Exception error) {
        finished = true;
        if (error != null) error.printStackTrace();
        if (movie != null) {
            try { movie.close(); } catch (Exception ex) { ex.printStackTrace(); }
            movie = null;
        }
        Minecraft.getInstance().stop();
    }

    private static void open(Minecraft mc) throws Exception {
        root = mc.gameDirectory.toPath().toAbsolutePath().normalize();
        if (!root.getParent().endsWith("c-r05") || Files.exists(root.resolve("saves/" + Gallery.SAVE))) {
            throw new IllegalStateException("Use an unused .tools/c-r05/<take> directory");
        }
        started = true;
        var rules = new GameRules();
        for (var k : List.of(GameRules.RULE_DAYLIGHT, GameRules.RULE_WEATHER_CYCLE, GameRules.RULE_DOMOBSPAWNING)) {
            rules.getRule(k).set(false, null);
        }
        var settings = new LevelSettings(Gallery.SAVE, GameType.CREATIVE, false, Difficulty.PEACEFUL,
                true, rules, WorldDataConfiguration.DEFAULT);
        mc.createWorldOpenFlows().createFreshLevel(Gallery.SAVE, settings, new WorldOptions(31052026L, false, false),
                ra -> ra.registryOrThrow(Registries.WORLD_PRESET).getHolderOrThrow(WorldPresets.FLAT)
                        .value().createWorldDimensions(), mc.screen);
    }

    @SubscribeEvent public static void tick(ClientTickEvent.Post event) {
        if (!ENABLED || finished) return;
        var mc = Minecraft.getInstance();
        try {
            if (failure != null) throw failure;
            if (++ticks > (Review.CLASSES ? 26400 : 13200)) throw new IllegalStateException("Exhibit timeout");
            mc.options.pauseOnLostFocus = false;
            if (!started) {
                if (mc.getOverlay() == null && mc.screen instanceof TitleScreen && mc.isGameLoadFinished()) open(mc);
                return;
            }
            var server = mc.getSingleplayerServer();
            if (server == null || mc.level == null || mc.player == null) return;
            if (!submitted) {
                submitted = true;
                var id = mc.player.getUUID();
                server.execute(() -> {
                    try {
                        Gallery.build(server.getPlayerList().getPlayer(id));
                        ready = true;
                    } catch (Exception ex) {
                        failure = ex;
                    }
                });
                return;
            }
            if (!ready || mc.screen != null || mc.getOverlay() != null) return;
            if (camera == null) {
                mc.options.hideGui = true;
                mc.options.showAutosaveIndicator().set(false);
                mc.options.fov().set(Study.FOV);
                mc.options.guiScale().set(3);
                camera = new ArmorStand(mc.level, .5, Gallery.Y + 1, 7);
                mc.setCameraEntity(camera);
            }
            if (mc.getWindow().getHeight() != Movie.HEIGHT || mc.getWindow().getWidth() != Movie.WIDTH) {
                mc.getWindow().setWidth(Movie.WIDTH);
                mc.getWindow().setHeight(Movie.HEIGHT);
                mc.resizeDisplay();
            }
            if (++warmup >= 96 && (mc.levelRenderer.hasRenderedAllSections() || warmup > 166)) recording = true;
        } catch (Exception ex) {
            stop(ex);
        }
    }

    @SubscribeEvent public static void beforeFrame(RenderFrameEvent.Pre event) {
        if (camera == null || finished) return;
        var mc = Minecraft.getInstance();
        drawn = false;
        if (mc.level == null || mc.screen != null || mc.getOverlay() != null) return;
        try {
            Film study = FILMS[index];
            if (figure == null) figure = ClassFigure.load(mc.getResourceManager(), study.hero());
            shot = study.pose(figure, (double) frame / Movie.FPS);
            camera.setPos(shot.cameraX(), Gallery.Y + shot.cameraY() - camera.getEyeHeight(), shot.cameraZ());
            camera.xo = camera.getX();
            camera.yo = camera.getY();
            camera.zo = camera.getZ();
            camera.yRotO = shot.cameraYaw();
            camera.xRotO = shot.pitch();
            camera.setYRot(shot.cameraYaw());
            camera.setYHeadRot(shot.cameraYaw());
            camera.setXRot(shot.pitch());
            if (mc.getCameraEntity() != camera) mc.setCameraEntity(camera);
        } catch (Exception ex) {
            stop(ex);
        }
    }

    private static void shadow(PoseStack stack, VertexConsumer out, double y, int opacity) {
        for (int j = 0; j < 4; j++) {
            float u = j >= 2 ? 1 : 0;
            float v = j == 1 || j == 2 ? 1 : 0;
            float r = 1 - (float) y * .21f;
            out.addVertex(stack.last().pose(), (u - .5f) * 1.49f * r, .003f, (v - .5f) * 1.1f * r)
                    .setColor(255, 255, 255, (int) (opacity - 76 * y)).setUv(u, v)
                    .setOverlay(OverlayTexture.NO_OVERLAY).setLight(LIGHT).setNormal(stack.last(), 0, 1, 0);
        }
    }

    private static void contactShadows(PoseStack stack, VertexConsumer out) {
        var root = new PoseStack();
        figure.toBone(root, "root");
        var hips = root.last().pose().getTranslation(new Vector3f());
        stack.pushPose();
        stack.translate(hips.x, 0, hips.z);
        shadow(stack, out, 0, (int) (62 - 27 * shot.y()));
        stack.popPose();
        // Project each sole onto the gallery floor. A lifted heel casts less shadow.
        String hero = FILMS[index].hero();
        boolean heavy = hero.equals("warrior");
        float ankle = switch (hero) {
            case "warrior" -> 2.05f;
            case "mage" -> 1.82f;
            case "priest" -> 1.5f;
            default -> 2.54f;
        };
        for (String foot : List.of("foot_r", "foot_l")) {
            var local = new PoseStack();
            figure.toBone(local, foot);
            for (int j = 0; j < 4; j++) {
                float u = j >= 2 ? 1 : 0;
                float v = j == 1 || j == 2 ? 1 : 0;
                var p = new Vector3f((u - .5f) * (heavy ? 8 : 6), -ankle,
                        -1 - (v - .5f) * (heavy ? 11 : 9)).div(16);
                local.last().pose().transformPosition(p);
                int alpha = Math.clamp(Math.round(147 - p.y * 790 - 240 * shot.y()), 24, 147);
                out.addVertex(stack.last().pose(), p.x, .004f, p.z)
                        .setColor(255, 255, 255, (int) (alpha * (1 - shot.y()))).setUv(u, v)
                        .setOverlay(OverlayTexture.NO_OVERLAY).setLight(LIGHT).setNormal(stack.last(), 0, 1, 0);
            }
        }
    }

    @SubscribeEvent public static void render(RenderLevelStageEvent event) {
        if (shot == null || finished || event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        var cam = event.getCamera().getPosition();
        var stack = event.getPoseStack();
        var buffers = Minecraft.getInstance().renderBuffers().bufferSource();
        stack.pushPose();
        stack.translate(shot.x() - cam.x, Gallery.Y - cam.y, shot.z() - cam.z);
        if (Review.ENABLED) contactShadows(stack, buffers.getBuffer(SHADOW));
        else shadow(stack, buffers.getBuffer(SHADOW), shot.y(), 164);
        buffers.endBatch(SHADOW);
        stack.translate(0, .009 + shot.y(), 0);
        stack.mulPose(Axis.YP.rotationDegrees(shot.facing()));
        var type = figure.renderType(figure.texture());
        if (Review.ENABLED) {
            float orbit = (float) Math.toRadians(180 - shot.cameraYaw());
            RenderSystem.setShaderLights(new Vector3f(-.56f, .86f, .76f).normalize().rotateY(orbit),
                    new Vector3f(.86f, .36f, .48f).normalize().rotateY(orbit));
        }
        try {
            figure.renderToBuffer(stack, buffers.getBuffer(type), LIGHT, OverlayTexture.pack(0f, shot.hit()));
            buffers.endBatch(type);
        } finally {
            if (Review.ENABLED) Lighting.setupLevel();
        }
        if (!Review.ENABLED) Accents.draw(figure, stack, buffers, shot);
        stack.popPose();
        drawn = true;
    }

    @SubscribeEvent public static void lens(ViewportEvent.ComputeFov event) {
        if (Review.ENABLED && shot != null && !finished && event.usedConfiguredFov()) {
            event.setFOV(Review.FOV);
        }
    }

    @SubscribeEvent public static void haze(ViewportEvent.RenderFog event) {
        if (shot == null || finished) return;
        float near = (float) Math.hypot(shot.cameraX() - shot.x(), shot.cameraZ() - shot.z()) + 1.1f;
        event.setNearPlaneDistance(near);
        event.setFarPlaneDistance(near + (Review.ENABLED ? 15.5f : 13.6f));
        event.setCanceled(true);
    }

    @SubscribeEvent public static void color(ViewportEvent.ComputeFogColor event) {
        if (shot == null || finished) return;
        event.setRed(Review.ENABLED ? .17f : .24f);
        event.setGreen(Review.ENABLED ? .22f : .285f);
        event.setBlue(Review.ENABLED ? .30f : .37f);
    }

    @SubscribeEvent public static void caption(RenderGuiEvent.Post event) {
        if (!recording || !drawn || finished) return;
        var mc = Minecraft.getInstance();
        var study = FILMS[index];
        var g = event.getGuiGraphics();
        int w = Math.max(mc.font.width(shot.label()), mc.font.width(study.title())) + 17;
        g.fill(12, 12, 12 + w, 44, 0xAD10111A);
        g.fill(12, 12, 13, 44, study.tint());
        g.drawString(mc.font, study.title(), 20, 18, study.tint());
        g.drawString(mc.font, shot.label(), 20, 31, 0xFFFFF6E5);
        g.flush();
    }

    @SubscribeEvent public static void capture(RenderFrameEvent.Post event) {
        if (!recording || !drawn || finished) return;
        var mc = Minecraft.getInstance();
        try {
            if (mc.screen != null || mc.getOverlay() != null) return;
            Film study = FILMS[index];
            if (movie == null) {
                movie = new Movie(root, study.filename());
                System.out.println("C05 recording " + study.filename());
            }
            try (var image = Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
                movie.capture(image);
            }
            if (++frame >= Math.round(study.duration() * Movie.FPS)) {
                movie.close();
                movie = null;
                System.out.println("C05 saved " + study.filename() + " frames=" + frame);
                frame = 0;
                figure = null;
                shot = null;
                if (++index == FILMS.length) stop(null);
            }
        } catch (Exception ex) {
            stop(ex);
        }
    }
}
