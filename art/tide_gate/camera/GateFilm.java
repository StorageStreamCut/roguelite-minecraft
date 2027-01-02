package dev.lastcitadel.workshop;

import com.mojang.authlib.GameProfile;
import com.mojang.blaze3d.systems.RenderSystem;
import java.io.IOException;
import java.io.OutputStream;
import java.nio.ByteBuffer;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CompletionException;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.RemotePlayer;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.Vec3;
import dev.lastcitadel.gameplay.TideGate;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderFrameEvent;
import org.lwjgl.BufferUtils;
import org.lwjgl.opengl.GL11;

import static java.lang.Math.*;

/** Local test copy only. Record the actual colour attachment, not the desktop or a synthetic render. */
@EventBusSubscriber(modid="lastcitadel",value=Dist.CLIENT)
public final class GateFilm {
    private static final int WIDTH=1280, HEIGHT=720, FPS=30, SECONDS=16;
    private static RemotePlayer dolly;
    private static ByteBuffer pixels;
    private static final ArrayBlockingQueue<byte[]> free=new ArrayBlockingQueue<>(5);
    private static final ArrayBlockingQueue<byte[]> samples=new ArrayBlockingQueue<>(6);
    private static Process encoder;
    private static CompletableFuture<Void> writer;
    private static int scale,warmup,frame,written,late,largestLag;
    private static double firstTick=-1,lastTick=-1,maxGap;
    private static long wall;

    static boolean active() { return dolly!=null; }

    static void begin(Minecraft mc,int factor) throws IOException {
        scale=factor;
        if(scale!=1 && scale!=4)throw new IOException("Wrong timebase");
        var target=mc.getMainRenderTarget();
        if(target.width!=WIDTH || target.height!=HEIGHT)
            throw new IOException("Unexpected viewport "+target.width+"x"+target.height);
        pixels=BufferUtils.createByteBuffer(WIDTH*HEIGHT*4);
        for(int i=0;i<5;i++)free.add(new byte[pixels.capacity()]);
        encoder=new ProcessBuilder(System.getProperty("gate.encoder"),"-nostdin","-hide_banner","-loglevel","error",
                "-f","rawvideo","-pix_fmt","rgba","-s:v",WIDTH+"x"+HEIGHT,"-framerate",""+FPS,"-i","pipe:0",
                "-vf","vflip,format=yuv420p","-c:v","libx264","-threads","3","-preset","veryfast",
                "-crf","14","-an","-n",GateCamera.root.resolve("source.mp4").toString())
                .redirectError(ProcessBuilder.Redirect.INHERIT).start();
        // A bounded queue keeps pipe writes off the GL thread, without retaining a raw frame dump.
        writer=CompletableFuture.runAsync(()->{
            try(OutputStream pipe=encoder.getOutputStream()) {
                for(;;) {
                    var sample=samples.take();
                    if(sample.length==0)return;
                    pipe.write(sample);
                    free.add(sample);
                }
            } catch(Exception ex) {
                throw new CompletionException(ex);
            }
        });
        var server=mc.getSingleplayerServer();
        server.execute(()->server.tickRateManager().setTickRate(20f/scale));
        dolly=new RemotePlayer(mc.level,new GameProfile(UUID.randomUUID(),"TideLens"));
        dolly.noPhysics=true;
        path(0);
        mc.setCameraEntity(dolly);
    }

    private static double ease(double t) {
        t=clamp(t,0,1);
        return (3-2*t)*t*t;
    }

    private static void path(double t) {
        // Glide over the last steps, lock off to read the current, then orbit and advance to the sill.
        double a=ease(t/4.0), b=ease((t-6.5)/4.3), c=ease((t-11)/4.0);
        double angle=toRadians(-15*(1-a)+46*(b-c));
        double r=11.6-4.15*a-1.6*b-2.42*c;
        double x=.5+r*sin(angle),y=88.3+1.7*a+.94*(b-c),z=-106+r*cos(angle);
        double targetY=93.07-.38*c;
        float yaw=(float)(180-toDegrees(angle));
        float pitch=(float)-toDegrees(atan2(targetY-y-1.62,r));
        dolly.setPos(x,y,z);
        dolly.xo=dolly.xOld=x;
        dolly.yo=dolly.yOld=y;
        dolly.zo=dolly.zOld=z;
        dolly.setYRot(yaw);
        dolly.setXRot(pitch);
        dolly.yRotO=yaw;
        dolly.yHeadRotO=dolly.yHeadRot=yaw;
        dolly.xRotO=pitch;
    }

    @SubscribeEvent public static void pre(RenderFrameEvent.Pre event) {
        if(!active() || GateCamera.finished)return;
        var mc=Minecraft.getInstance();
        if(mc.level==null || mc.level.tickRateManager().tickrate()!=20f/scale || ++warmup<110)return;
        double tick=mc.level.getGameTime()+(double)event.getPartialTick().getGameTimeDeltaPartialTick(false);
        if(firstTick<0) {
            firstTick=tick;
            wall=System.nanoTime();
            System.out.printf(java.util.Locale.ROOT,"QAB02 FILM tps=%.1f tick=%.3f%n",20./scale,firstTick);
        }
        double t=(tick-firstTick)/20.;
        path(t);
        frame=min(SECONDS*FPS*scale,(int)round(t*FPS*scale)+1);
    }

    @SubscribeEvent public static void post(RenderFrameEvent.Post event) {
        if(!active() || GateCamera.finished || frame<=written)return;
        var mc=Minecraft.getInstance();
        try {
            var target=mc.getMainRenderTarget();
            if(mc.screen!=null || mc.getOverlay()!=null || mc.getCameraEntity()!=dolly
                    || target.width!=WIDTH || target.height!=HEIGHT)throw new IOException("Interrupted shot");
            var eye=mc.gameRenderer.getMainCamera();
            var targetPoint=new Vec3(.5,93,-106);
            if(eye.getLookVector().dot(targetPoint.subtract(eye.getPosition()).normalize().toVector3f())<.988)
                throw new IOException("Wrong heading");
            var ray=mc.level.clip(new ClipContext(eye.getPosition(),targetPoint.add(0,0,-.4),
                    ClipContext.Block.OUTLINE,ClipContext.Fluid.NONE,dolly));
            if(!TideGate.targets(mc.level,GateCamera.MARKER,ray))
                throw new IOException("Obstructed shot at frame "+frame+" by "+ray.getBlockPos());
            RenderSystem.bindTexture(target.getColorTextureId());
            pixels.clear();
            GL11.glGetTexImage(GL11.GL_TEXTURE_2D,0,GL11.GL_RGBA,GL11.GL_UNSIGNED_BYTE,pixels);
            if(writer.isDone())writer.join();
            byte[] rgba=free.poll(3,TimeUnit.SECONDS);
            if(rgba==null)throw new IOException("Video encoder stalled");
            pixels.get(rgba);
            // If late, take the next real draw on the following callback. Never pad with a copied frame.
            if(frame>written+1)late++;
            largestLag=max(largestLag,frame-written-1);
            double tick=mc.level.getGameTime()+(double)event.getPartialTick().getGameTimeDeltaPartialTick(false);
            if(lastTick>=0)maxGap=max(maxGap,(tick-lastTick)*50*scale);
            lastTick=tick;
            samples.add(rgba);
            written++;
            if(written<SECONDS*FPS*scale)return;
            double seconds=(System.nanoTime()-wall)/1.e9;
            samples.add(new byte[0]);
            writer.get(20,TimeUnit.SECONDS);
            if(!encoder.waitFor(20,TimeUnit.SECONDS) || encoder.exitValue()!=0)
                throw new IOException("Encoder failure");
            double span=(lastTick-firstTick)*.05;
            if(abs(span-SECONDS)>.13 || abs(seconds-SECONDS*scale)>.65)
                throw new IOException("Clock drift: "+span+" ticks/20, "+seconds+" wall seconds");
            System.out.printf(java.util.Locale.ROOT,
                    "QAB02 PASS film tps=%.1f frames=%d wall=%.3f game=%.3f late=%d maxLag=%d maxIntervalMs=%.1f%n",
                    20./scale,written,seconds,span,late,largestLag,maxGap);
        } catch(Exception ex) {
            encoder.destroy();
            ex.printStackTrace();
        }
        GateCamera.stop(mc);
    }
}
