package dev.lastcitadel.gameplay;

import com.mojang.logging.LogUtils;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.api.Contract;
import dev.lastcitadel.core.instance.Plans;
import dev.lastcitadel.core.instance.RoomLease;
import dev.lastcitadel.core.run.Platform.Status;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.*;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import static dev.lastcitadel.api.WorldContentManifest.*;

/** Isolated integrated world, created only by -Pprobe=rooms. No outside worlds or saved characters. */
@EventBusSubscriber(modid=Contract.MOD_ID, value=Dist.CLIENT)
public final class RoomCameraProbe {
    private static final boolean ENABLED = "rooms".equals(System.getProperty("lastcitadel.probe"));
    private static final String WORLD = "Kingdom-check-" + UUID.randomUUID();
    private static final ResourceKey<Level> ARENA = ResourceKey.create(Registries.DIMENSION, Contract.id("arena"));
    private static boolean launched, saving;
    private static Shot previous;
    private static int frames;
    private static volatile Shot pending;
    private static volatile boolean saved, done;
    private record Shot(String name, BlockPos feet) {}

    @SubscribeEvent public static void client(ClientTickEvent.Post event) {
        if (!ENABLED) return;
        var mc = Minecraft.getInstance();
        if (done) {
            LogUtils.getLogger().info("LC_CAMERA PASS integrated rooms");
            mc.stop();
            return;
        }
        if (!launched && mc.screen instanceof TitleScreen title && mc.getOverlay()==null) {
            launched = true;
            mc.options.pauseOnLostFocus = false;
            mc.options.renderDistance().set(4);
            mc.options.simulationDistance().set(5);
            mc.options.hideGui = true;
            org.lwjgl.glfw.GLFW.glfwSetWindowSize(mc.getWindow().getWindow(),1280,720);
            mc.resizeDisplay();
            var settings = new LevelSettings(WORLD,GameType.CREATIVE,false,Difficulty.PEACEFUL,false,
                    new GameRules(),WorldDataConfiguration.DEFAULT);
            mc.createWorldOpenFlows().createFreshLevel(WORLD,settings,new WorldOptions(539,false,false),
                    access -> access.registryOrThrow(Registries.WORLD_PRESET).getHolderOrThrow(WorldPresets.FLAT)
                            .value().createWorldDimensions(),title);
        }
        var shot = pending;
        if (shot!=previous) { frames=0; saving=false; previous=shot; }
        if (shot==null) return;
        if (saving || mc.screen!=null || mc.getOverlay()!=null || mc.player==null || mc.level==null
                || mc.level.dimension()!=ARENA || !mc.player.blockPosition().equals(shot.feet())
                || mc.level.isEmptyBlock(shot.feet().below()) || !mc.levelRenderer.isSectionCompiled(shot.feet())) return;
        if (++frames < 55) return;
        var v = ClientBridge.current().orElseThrow();
        if (v.result()!=Contract.Result.OK || v.party().players().stream().noneMatch(m -> m.id().equals(mc.player.getUUID())))
            throw new IllegalStateException("Missing local server snapshot");
        saving = true;
        Screenshot.grab(mc.gameDirectory,shot.name()+".png",mc.getMainRenderTarget(),msg -> {
            LogUtils.getLogger().info("LC_CAMERA {} {}",shot.name(),msg.getString());
            saved=true;
        });
    }

    private static int index;
    private static RoomLease lease;
    private static Plans.Plan plan;
    private static final List<RoomTemplate> rooms = new ArrayList<>();
    @SubscribeEvent public static void server(ServerTickEvent.Post event) {
        var server = event.getServer();
        if (!ENABLED || done || server.isDedicatedServer() || !server.getWorldData().getLevelName().equals(WORLD)
                || server.getPlayerCount()!=1) return;
        var player = server.getPlayerList().getPlayers().getFirst();
        var level = Objects.requireNonNull(server.getLevel(ARENA));
        if (rooms.isEmpty()) {
            rooms.add(Kingdom.manifest().lobby());
            rooms.addAll(Kingdom.manifest().rooms());
        }
        if (lease==null) {
            var r = rooms.get(index);
            var min = new Point(64*(index%2),80,0);
            var placed = new PlacedRoom(r,min,0,r.markers().stream()
                    .map(m -> new Marker(m.type(),min.plus(m.at()),m.tag())).toList());
            plan = new Plans.Plan(min,List.of(placed));
            lease = new RoomLease(level,plan,539);
        }
        for (int batch=0;batch<4;batch++) lease.step();
        if (lease.status()==Status.FAILED) throw new IllegalStateException("Room "+index);
        if (lease.closed()) {
            if (++index==rooms.size()) done=true;
            lease=null;
            pending=null;
            saved=false;
        } else if (pending==null && lease.status()==Status.READY) {
            var r = rooms.get(index);
            var p = plan.spawn();
            var name = r.structure().getPath().substring("kingdom/".length());
            player.setNoGravity(true);
            player.teleportTo(level,p.x()+.5,p.y(),p.z()+.5,r.role()==Role.LOBBY ? 180 : -90,-8);
            pending=new Shot(name,new BlockPos(p.x(),p.y(),p.z()));
        } else if (saved) {
            lease.release();
        }
    }
}
