package dev.lastcitadel.workshop;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.CloudStatus;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Vec3i;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtIo;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.structure.templatesystem.StructureTemplate;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/** Optional development client for applying hand-written Creative edits to a copy and taking photographs. */
@EventBusSubscriber(modid="lastcitadel", value=Dist.CLIENT)
public final class KnellDesk {
    private static final String SAVE = "LastCitadel-BR02-Streets";
    private static final List<Shot> SHOTS = new ArrayList<>();
    private static List<String> commands;
    private static List<String> tiles;
    private static Path root;
    private static int cursor, stage, tile, view, ticks, frames, waiting, captured;
    private static boolean opened, finished;
    private static volatile boolean busy, ready;
    private static volatile String skipped;
    private static volatile Exception failure;

    private record Shot(String id, int time, double x, double y, double z, float yaw, float pitch, int fov) {
        static Shot parse(String line) {
            String[] t = line.trim().split("\\s+");
            if (t.length != 8 || !t[0].matches("[a-z0-9_-]+")) throw new IllegalArgumentException(line);
            return new Shot(t[0], Integer.parseInt(t[1]), Double.parseDouble(t[2]), Double.parseDouble(t[3]),
                    Double.parseDouble(t[4]), Float.parseFloat(t[5]), Float.parseFloat(t[6]), Integer.parseInt(t[7]));
        }
    }

    private static void readDesk(Minecraft game) throws IOException {
        root = game.gameDirectory.toPath().toRealPath();
        if (!root.getParent().endsWith("br02")) throw new IOException("Wrong game directory");
        if (Files.isRegularFile(root.resolve("resourcepacks/LastCitadel-BR02-Streets-1.0.zip"))) {
            var sample = ResourceLocation.fromNamespaceAndPath("lastcitadel", "textures/block/knell/rift0.png");
            var selected = game.getResourceManager().getResourceOrThrow(sample).sourcePackId();
            System.out.println("KNELL rift animation " + selected);
        }
        commands = Files.readAllLines(root.resolve("paper.mcfunction")).stream()
                .filter(s -> !s.isBlank() && !s.startsWith("#")).toList();
        for (String line : commands) {
            if (!(line.startsWith("fill ") || line.startsWith("setblock ") ||
                    line.startsWith("place template lastcitadel:"))) throw new IOException("Unknown stroke: "+line);
        }
        for (String s : Files.readAllLines(root.resolve("views.shots"))) {
            if (!s.isBlank() && !s.startsWith("#")) SHOTS.add(Shot.parse(s));
        }
        if (SHOTS.isEmpty()) throw new IOException("At least one view is required");
        tiles = Files.readAllLines(root.resolve("exports.txt"));
        Files.createDirectory(root.resolve("tiles"));
    }

    // Only the integrated server thread touches level state, including lighting, chunks and exports.
    private static void edit(ServerPlayer player) throws IOException {
        var level = player.serverLevel();
        var server = level.getServer();
        if (stage == 0) {
            String title = server.getWorldData().getLevelName();
            if (!title.equals(SAVE)) throw new IOException("Wrong save");
            player.getAbilities().flying = true;
            player.onUpdateAbilities();
            player.teleportTo(level, .5, 146, .5, 180, 34);
            for (int z=-4; z<=3; z++) for (int x=-6; x<=5; x++) level.setChunkForced(x,z,true);
            stage = 1;
            return;
        }
        if (stage == 1) {
            for (int z=-4; z<=3; z++) for (int x=-6; x<=5; x++) {
                if (!level.hasChunk(x,z)) return;
            }
            stage = 2;
            System.out.println("KNELL loaded, strokes="+commands.size());
        }
        if (stage == 2) {
            var source = player.createCommandSourceStack().withPermission(4).withSuppressedOutput();
            var dispatcher = server.getCommands().getDispatcher();
            int end = Math.min(cursor+135, commands.size());
            while (cursor<end) {
                String line = commands.get(cursor++);
                var parsed = dispatcher.parse(line,source);
                if (parsed.getReader().canRead()) throw new IOException("Check command "+cursor+" "+line);
                server.getCommands().performCommand(parsed,line);
            }
            if (cursor<commands.size()) return;
            level.setDefaultSpawnPos(new BlockPos(-55,84,47),180);
            stage = 3;
            return;
        }
        if (stage < 22) {
            stage++;
            return;
        }
        if (tile < tiles.size()) {
            String[] t = tiles.get(tile).split(" ");
            if (!t[0].matches("knell_[a-z]+")) throw new IOException("Unknown tile");
            BlockPos start = new BlockPos(Integer.parseInt(t[1]), Integer.parseInt(t[2]), Integer.parseInt(t[3]));
            var model = new StructureTemplate();
            model.fillFromWorld(level, start, new Vec3i(55, 48, 55), false, Blocks.AIR);
            NbtIo.writeCompressed(model.save(new CompoundTag()), root.resolve("tiles/"+t[0]+".nbt"));
            tile++;
            return;
        }
        if (stage == 22) {
            // Keep the edits even if the user later closes the client during a long photo session.
            player.teleportTo(level,-54.5,84,47.5,180,-6);
            server.saveEverything(true,true,true);
            stage++;
            return;
        }
        if (view == SHOTS.size()) {
            level.setDayTime(11950);
            player.teleportTo(level,-54.5,84,47.5,180,-6);
            for (int z=-4; z<=3; z++) for (int x=-6; x<=5; x++) level.setChunkForced(x,z,false);
            server.saveEverything(true,true,true);
            System.out.println("KNELL saved. Views="+captured+" tiles="+tile);
        } else {
            var shot = SHOTS.get(view);
            level.setDayTime(shot.time);
            var at = player.getBoundingBox().move(shot.x-player.getX(),shot.y-player.getY(),shot.z-player.getZ());
            if (!level.noCollision(player, at)) skipped = "blocked camera at "+shot.x+" "+shot.y+" "+shot.z;
            else {
                player.teleportTo(level,shot.x,shot.y,shot.z,shot.yaw,shot.pitch);
                // Touching the street cancels Creative flight. Re-arm it for the next rooftop shot.
                player.getAbilities().flying = true;
                player.onUpdateAbilities();
            }
        }
        ready = true;
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        if (finished || !"knell".equals(System.getProperty("lastcitadel.probe"))) return;
        var game = Minecraft.getInstance();
        try {
            if (failure != null) throw failure;
            if (++ticks>22000) throw new IOException("Timeout at stage "+stage+" stroke "+cursor+" view "+view);
            if (!opened) {
                if (game.getOverlay()!=null || !(game.screen instanceof TitleScreen) || !game.isGameLoadFinished()) return;
                readDesk(game);
                opened=true;
                game.createWorldOpenFlows().openWorld(SAVE,()->failure=new IOException("Open failed"));
                return;
            }
            var server=game.getSingleplayerServer();
            if (server==null || game.level==null || game.player==null || busy) return;
            if (!ready) {
                busy=true;
                var id=game.player.getUUID();
                server.execute(()->{
                    try { edit(server.getPlayerList().getPlayer(id)); }
                    catch (Exception ex) { failure=ex; }
                    finally { busy=false; }
                });
                return;
            }
            if (view==SHOTS.size()) {
                finished=true;
                game.stop();
                return;
            }
            if (game.screen!=null || game.getOverlay()!=null) return;
            var shot=SHOTS.get(view);
            if (skipped!=null || ++waiting>600) {
                System.out.println("KNELL skipped "+shot.id+" "+(skipped!=null ? skipped : "sync timeout"));
                ready=false;
                skipped=null;
                frames=waiting=0;
                view++;
                return;
            }
            // The integrated server syncs its clock periodically. A busy client can render
            // the new pose while it still has the previous shot's sky and light map.
            if (game.player.distanceToSqr(shot.x, shot.y, shot.z) > .0001) {
                frames=0;
                if (waiting%60==0) ready=false;
                return;
            }
            if (Math.floorMod(game.level.getDayTime(), 24000L) != shot.time) {
                frames=0;
                return;
            }
            game.options.hideGui=true;
            game.options.fov().set(shot.fov);
            game.player.setXRot(shot.pitch);
            game.player.setYRot(shot.yaw);
            boolean overhead=shot.id.startsWith("atlas_");
            boolean large=shot.id.startsWith("wide_");
            boolean distant=overhead || large || shot.id.startsWith("roof_");
            // From high above the walls, aggressive occlusion can skip entire sections of the district.
            if (game.smartCull == distant) {
                game.smartCull = !distant;
                game.levelRenderer.allChanged();
            }
            game.options.cloudStatus().set(CloudStatus.OFF);
            int height=overhead ? 2048 : large ? 1440 : 1080;
            int width=overhead ? 3072 : large ? 2560 : 1920;
            if (game.getWindow().getHeight()!=height || game.getWindow().getWidth()!=width) {
                game.getWindow().setWidth(width);
                game.getWindow().setHeight(height);
                game.resizeDisplay();
            }
            // Let the client receive the new chunk ring after long moves above the water.
            int settle=overhead ? 125 : view==0 ? 110 : distant ? 85 : 28;
            if (++frames<settle || (!game.levelRenderer.hasRenderedAllSections() && frames<210)) return;
            try (var image=Screenshot.takeScreenshot(game.getMainRenderTarget())) {
                image.writeToFile(root.resolve(shot.id+".png"));
            }
            captured++;
            System.out.println("KNELL frame "+shot.id+" "+game.player.position()+" time="+game.level.getDayTime());
            ready=false;
            frames=waiting=0;
            view++;
        } catch (Exception ex) {
            ex.printStackTrace();
            finished=true;
            game.stop();
        }
    }
}
