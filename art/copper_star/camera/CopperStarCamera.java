package dev.lastcitadel.workshop;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Vec3i;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtIo;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/** Dev only. Film the actual saved workshop, with Minecraft's normal lighting and camera. */
@EventBusSubscriber(modid = "lastcitadel", value = Dist.CLIENT)
public final class CopperStarCamera {
    private static final String SAVE = "Copper-Star-BR01";
    private static final BlockPos BOARD = new BlockPos(-8, 88, 26);
    private record Shot(String file, double x, double y, double z, float yaw, float pitch, int fov) {
        boolean cube() { return file.startsWith("table-"); }
    }
    private static Shot side(String name, float yaw, float pitch) {
        return new Shot("table-" + name, -6.52, 87.18, 26.5, yaw, pitch, 90);
    }
    private static final Shot[] SHOTS = {
        new Shot("27-alcove", -4.15, 88.70, 28.25, 114, 26, 48),
        new Shot("28-oaths", -6.57, 87.12, 26.5, 90, 34, 36),
        new Shot("29-chart", -7.5, 87.64, 26.5, 90, 90, 44),
        new Shot("30-candle", -6.45, 87.27, 26.9, 111, 37, 55),
        new Shot("31-dice", -6.475, 87.12, 26.5, 90, 36, 48),
        new Shot("32-seats", -6.41, 87.23, 26.5, 90, 31, 62),
        new Shot("33-library", -6.5, 87.35, 28.7, 145, 19, 60),
        new Shot("34-window", -6.41, 87.5, 24.17, 33, 25, 57),
        new Shot("35-party", -6.36, 87.00, 26.5, 90, 28.5f, 42),
        side("s", 0, 0), side("w", 90, 0), side("n", 180, 0),
        side("e", -90, 0), side("u", 0, -90), side("d", 0, 90)
    };
    private static Path root;
    private static boolean started, submitted, finished;
    private static volatile boolean ready;
    private static volatile Exception failure;
    private static int ticks, frames, view;

    private static String block(ServerPlayer player) {
        return BuiltInRegistries.BLOCK.getKey(player.serverLevel().getBlockState(BOARD).getBlock()).toString();
    }

    private static void stage(ServerPlayer player) throws IOException {
        var level = player.serverLevel();
        var server = level.getServer();
        if (!server.getWorldData().getLevelName().equals(SAVE)) throw new IOException("Wrong workshop");
        // Only the first capture of the old save needs the single tableware replacement.
        if (block(player).equals("lastcitadel:supper_setting")) {
            for (String line : Files.readAllLines(root.resolve("placement.mcfunction"))) {
                if (!line.isBlank() && !line.startsWith("#")) {
                    server.getCommands().performPrefixedCommand(player.createCommandSourceStack(), line);
                }
            }
        }
        if (!block(player).equals("lastcitadel:inn_oaths")) throw new IOException("Check the gallery table");
        var template = new StructureTemplate();
        template.fillFromWorld(level, new BlockPos(-23, 74, 1), new Vec3i(47, 38, 48), false, Blocks.STRUCTURE_VOID);
        NbtIo.writeCompressed(template.save(new CompoundTag()), root.resolve("copper_star.nbt"));
        player.getAbilities().flying = true;
        player.onUpdateAbilities();
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        if (finished || !"copper-star".equals(System.getProperty("lastcitadel.probe"))) return;
        var mc = Minecraft.getInstance();
        try {
            if (failure != null) throw failure;
            if (++ticks > 2400) throw new IOException("Capture timed out at " + mc.screen);
            if (!started) {
                if (mc.getOverlay() != null || !(mc.screen instanceof TitleScreen) || !mc.isGameLoadFinished()) return;
                root = mc.gameDirectory.toPath().toRealPath();
                if (!root.getParent().endsWith("br01-oaths") || !Files.isRegularFile(root.resolve("placement.mcfunction"))) {
                    throw new IOException("Use the camera.gradle copy");
                }
                started = true;
                mc.createWorldOpenFlows().openWorld(SAVE, () -> failure = new IOException("Could not load workshop"));
                return;
            }
            var server = mc.getSingleplayerServer();
            if (server == null || mc.level == null || mc.player == null) return;
            Shot shot = SHOTS[view];
            if (!submitted) {
                submitted = true;
                var id = mc.player.getUUID();
                server.execute(() -> {
                    try {
                        var player = server.getPlayerList().getPlayer(id);
                        if (view == 0) stage(player);
                        player.teleportTo(player.serverLevel(), shot.x, shot.y, shot.z, shot.yaw, shot.pitch);
                        ready = true;
                    } catch (Exception ex) {
                        failure = ex;
                    }
                });
            }
            if (!ready || mc.screen != null || mc.getOverlay() != null) return;
            mc.options.hideGui = true;
            mc.options.fov().set(shot.fov);
            mc.player.setYRot(shot.yaw);
            mc.player.setXRot(shot.pitch);
            int width = shot.cube() ? 1080 : 1920;
            if (mc.getWindow().getHeight() != 1080 || mc.getWindow().getWidth() != width) {
                mc.getWindow().setWidth(width);
                mc.getWindow().setHeight(1080);
                mc.resizeDisplay();
            }
            if (++frames < (view == 0 ? 80 : 16) || (!mc.levelRenderer.hasRenderedAllSections() && frames < 120)) return;
            System.out.println("Copper Star " + shot.file + " at " + mc.player.position());
            try (var image = Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
                image.writeToFile(root.resolve(shot.file + ".png"));
            }
            ready = submitted = false;
            frames = 0;
            if (++view < SHOTS.length) return;
            finished = true;
            mc.stop();
        } catch (Exception ex) {
            ex.printStackTrace();
            finished = true;
            mc.stop();
        }
    }
}
