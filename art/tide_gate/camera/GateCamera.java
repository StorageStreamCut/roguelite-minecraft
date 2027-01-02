package dev.lastcitadel.workshop;

import dev.lastcitadel.gameplay.TideGate;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.BackupConfirmScreen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.phys.AABB;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;

/** Test-only. The main mod has no screenshot path, custom clock or forced camera. */
@EventBusSubscriber(modid="lastcitadel",value=Dist.CLIENT)
public final class GateCamera {
    static final BlockPos MARKER = new BlockPos(0,90,-104);
    private record Shot(String name, double x, double y, double z, float yaw,float pitch,int fov) {}
    private static final Shot PARK = new Shot("park",.5,88,-86.5,180,-12,64);
    private static final Shot[] SHOTS = {
        new Shot("stairs",.5,88,-97.3,180,-19,68),
        new Shot("front",.5,90,-97.40,180,-11,60),
        new Shot("deck",.5,90,-99.12,180,-10,64),
        new Shot("west",-4.2,90,-99.9,218,-8,64),
        new Shot("east",5.2,90,-99.9,142,-9,66),
        new Shot("relief",4.3,91.4,-102.3,129,0,72),
        new Shot("sill",.5,90,-101.45,180,-11,75),
        new Shot("hall",.5,88,-86.5,180,-12,64),
        new Shot("high",-3.7,94,-99.3,213,19,64),
        new Shot("marker",.5,90,-103.5,180,-19,80),
        new Shot("approach",.5,90,-102.1,180,-14,68),
        new Shot("side",-7.35,89.3,-99.7,228,-12,77),
        new Shot("return",.5,90,-103.5,0,8,74)
    };
    static Path root;
    static boolean started,submitted,backup,finished;
    static volatile boolean ready;
    static volatile Exception failure;
    static int ticks,frames,view;
    static final String MOVIE = System.getProperty("gate.movie","off");

    private static void validate(ServerPlayer player) throws IOException {
        var world = player.serverLevel();
        if (world.dimension()!=Level.OVERWORLD || !(world.getBlockEntity(TideGate.anchor(MARKER)) instanceof TideGate.Heart))
            throw new IOException("No Tidewatch keystone");
        for (int z=-105;z<=-104;z++) for (int x=-1;x<=1;x++){
            BlockPos p = new BlockPos(x,90,z);
            if (!world.getBlockState(p).getCollisionShape(world,p).isEmpty()
                    || !world.getBlockState(p.above()).getCollisionShape(world,p.above()).isEmpty()
                    || world.getBlockState(p.below()).getCollisionShape(world,p.below()).isEmpty())
                throw new IOException("Blocked approach " + p);
        }
        int yes=0,no=0;
        for(int i=-6;i<=6;i++) for(int j=0;j<=13;j++){
            Vec3 from = new Vec3(.5,91.62,-103.5);
            Vec3 at = new Vec3(.5+i*.48,90.23+j*.5,-106);
            var ray = world.clip(new ClipContext(from,at.add(at.subtract(from).scale(.17)),
                    ClipContext.Block.OUTLINE,ClipContext.Fluid.NONE,player));
            boolean hit = TideGate.targets(world,MARKER,ray);
            if(hit != TideGate.inside(MARKER,at)) throw new IOException("Pick mismatch " + at + " " + ray);
            if(hit) yes++; else no++;
        }
        if(TideGate.targets(world,MARKER,new BlockHitResult(new Vec3(.5,92,-106),
                Direction.NORTH,new BlockPos(0,92,-107),false))) throw new IOException("Reverse hit");
        BlockPos key=TideGate.anchor(MARKER);
        int cells=0;
        for(int x=-3;x<=3;x++)for(int y=-3;y<=3;y++) {
            BlockPos pos=key.offset(x,y,0);
            if(!world.getBlockState(pos).isCollisionShapeFullBlock(world,pos))
                throw new IOException("Broken backing at " + pos);
            if(world.getBlockEntity(pos)!=null)cells++;
        }
        if(cells!=1 || !world.noCollision(new AABB(-1,90,-105,2,92,-103)))
            throw new IOException("Wrong anchor count or obstructed approach");
        System.out.println("QAB02 HIT pass=" + yes + " misses=" + no + " clear=3x2 reverse=false wall=49 anchors=" + cells);
    }

    private static void move(ServerPlayer player, Shot shot) throws IOException {
        if (view==0) validate(player);
        player.getAbilities().flying=true;
        player.onUpdateAbilities();
        player.teleportTo(player.serverLevel(),shot.x,shot.y,shot.z,shot.yaw,shot.pitch);
        player.connection.resetPosition();
        ready = true;
    }

    static void stop(Minecraft mc) {
        finished=true;
        mc.stop();
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        if (finished || !"tide-gate".equals(System.getProperty("lastcitadel.probe"))) return;
        var mc=Minecraft.getInstance();
        try {
            if(failure!=null)throw failure;
            if(++ticks>3000)throw new IOException("Timeout " + mc.screen);
            if(ticks%400==0)System.out.println("QAB02 WAIT " + ticks + " screen=" + mc.screen);
            if(!started){
                if(mc.getOverlay()!=null || !(mc.screen instanceof TitleScreen) || !mc.isGameLoadFinished())return;
                root=mc.gameDirectory.toPath().toRealPath();
                if(!root.getParent().endsWith("QA-B02") || !root.getFileName().toString().startsWith("view-"))
                    throw new IOException("Not a gate test copy");
                started=true;
                mc.createWorldOpenFlows().openWorld("Tidewatch",()->failure=new IOException("Cannot open copy"));
                return;
            }
            if(!backup && mc.screen instanceof BackupConfirmScreen screen
                    && screen.getTitle().getString().equals(Component.translatable("selectWorld.backupQuestion.experimental").getString())){
                String label=Component.translatable("selectWorld.backupJoinConfirmButton").getString();
                for(var w:screen.children()) if(w instanceof Button b && b.getMessage().getString().equals(label)){
                    backup=true;
                    b.onPress();
                    return;
                }
            }
            var server=mc.getSingleplayerServer();
            if(server==null || mc.level==null || mc.player==null)return;
            if(!server.getWorldData().getLevelName().equals("Tidewatch"))throw new IOException("Wrong world");
            boolean film=!"off".equals(MOVIE);
            if(GateFilm.active())return;
            Shot shot=film ? PARK : SHOTS[view];
            if(!submitted){
                submitted=true;
                var uuid=mc.player.getUUID();
                server.execute(()->{
                    try {move(server.getPlayerList().getPlayer(uuid),shot);}
                    catch(Exception ex){failure=ex;}
                });
            }
            if(!ready || mc.screen!=null || mc.getOverlay()!=null)return;
            int width=film?1280:1600,height=film?720:900;
            var target=mc.getMainRenderTarget();
            if(target.width!=width || target.height!=height) {
                // Some launchers start with a 1x1 framebuffer. Size only this test client's targets.
                mc.getWindow().setWidth(width);
                mc.getWindow().setHeight(height);
                mc.resizeDisplay();
                System.out.println("QAB02 FBO resized to "+target.width+"x"+target.height);
                frames=0;
                return;
            }
            mc.options.hideGui=true;
            mc.options.fov().set(shot.fov);
            mc.player.setYRot(shot.yaw);
            mc.player.setXRot(shot.pitch);
            if(++frames<(view==0?105:25) || !mc.levelRenderer.hasRenderedAllSections() && frames<90)return;
            if(!(mc.level.getBlockEntity(TideGate.anchor(MARKER)) instanceof TideGate.Heart))
                throw new IOException("Keystone not loaded");
            if(mc.player.distanceToSqr(shot.x,shot.y,shot.z)>.1)
                throw new IOException("Unexpected position " + shot.name + " " + mc.player.position());
            if(film){
                GateFilm.begin(mc,Integer.parseInt(MOVIE));
                return;
            }
            try(var image=Screenshot.takeScreenshot(mc.getMainRenderTarget())){
                if(image.getWidth()!=width || image.getHeight()!=height)
                    throw new IOException("Wrong screenshot size");
                image.writeToFile(root.resolve(shot.name+".png"));
            }
            System.out.println("QAB02 SHOT " + shot.name + " " + mc.player.position() + " yaw=" + shot.yaw
                    + " pitch=" + shot.pitch + " fov=" + shot.fov + " tick=" + mc.level.getGameTime());
            submitted=ready=false;
            frames=0;
            if(++view==SHOTS.length){
                System.out.println("QAB02 PASS stills " + view);
                stop(mc);
            }
        } catch(Exception ex){
            ex.printStackTrace();
            stop(mc);
        }
    }
}
