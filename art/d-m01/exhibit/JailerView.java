package dev.lastcitadel.exhibit;

import com.google.gson.*;
import com.mojang.blaze3d.vertex.*;
import com.mojang.math.Axis;
import java.nio.file.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.*;

/** Stand-only. Compile with tools/npc/exhibit; never put this class in a distribution. */
@EventBusSubscriber(modid="lastcitadel", value=Dist.CLIENT)
public final class JailerView {
    private static final String SAVE="LastCitadel-BR02-Streets";
    private static final String[] VIEWS={"front", "right", "rear", "left"};
    private static final double X=55.5, Y=88, Z=11.5, DIST=4.35;
    private static final float PITCH=6.5f;
    private static final boolean ACTIVE="d-m01".equals(System.getProperty("lastcitadel.probe"));
    private static boolean open, done, pending;
    private static volatile boolean ready;
    private static volatile Exception error;
    private static JsonObject model;
    private static JsonArray film;
    private static Path dir;
    private static int ticks, warmup, frame, rendered=-1;

    private static float n(JsonArray a,int index) { return a.get(index).getAsFloat(); }
    private static void translate(PoseStack p,JsonArray v) { p.translate(n(v,0),n(v,1),n(v,2)); }

    private static void joint(PoseStack p,VertexConsumer out,String name,JsonObject pose,int light) {
        var nodes=model.getAsJsonObject("nodes");
        var bone=nodes.getAsJsonObject(name);
        p.pushPose();
        translate(p,bone.getAsJsonArray("offset"));
        if (pose.has(name)) {
            var r=pose.getAsJsonArray(name);
            p.mulPose(Axis.ZP.rotationDegrees(n(r,2)));
            p.mulPose(Axis.YP.rotationDegrees(n(r,1)));
            p.mulPose(Axis.XP.rotationDegrees(n(r,0)));
        }
        for (var b:bone.getAsJsonArray("boxes")) {
            HarbourView.box(p,out,b.getAsJsonObject(),model.getAsJsonArray("atlas"),light);
        }
        for (var e:nodes.entrySet()) {
            var parent=e.getValue().getAsJsonObject().get("parent");
            if (!parent.isJsonNull() && name.equals(parent.getAsString())) joint(p,out,e.getKey(),pose,light);
        }
        p.popPose();
    }

    private static void shadow(PoseStack p,VertexConsumer out) {
        for (int i=0;i<4;i++) {
            float u=i>=2?1:0,v=i==1||i==2?1:0;
            out.addVertex(p.last().pose(),(u-.5f)*1.62f,.001f,(v-.5f)*1.12f)
                .setColor(255,255,255,158).setUv(u,v).setOverlay(OverlayTexture.NO_OVERLAY)
                .setLight(15728880).setNormal(p.last(),0,1,0);
        }
    }

    @SubscribeEvent
    public static void draw(RenderLevelStageEvent event) {
        if (!ready || done || event.getStage()!=RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        var mc=Minecraft.getInstance();
        var cam=event.getCamera().getPosition();
        var p=event.getPoseStack();
        var buffers=mc.renderBuffers().bufferSource();
        var ground=RenderType.entityShadow(ResourceLocation.withDefaultNamespace("textures/misc/shadow.png"));
        boolean still=frame<VIEWS.length;
        var sample=still?null:film.get(frame-VIEWS.length).getAsJsonObject();
        float yaw=still?frame*90:67;
        double start=still?-.67:-.78;
        double advance=still?0:-n(sample.getAsJsonArray("move"),2)/16;
        for (int i=0;i<(still?2:1);i++) {
            double x=X-(i==0?start+advance*Math.sin(Math.toRadians(yaw)):.79);
            double z=Z+DIST-advance*Math.cos(Math.toRadians(yaw))+(still?0:.31);
            int light=LevelRenderer.getLightColor(mc.level,BlockPos.containing(x,Y+1.5,z));
            p.pushPose();
            p.translate(x-cam.x,Y+.002-cam.y,z-cam.z);
            p.mulPose(Axis.YP.rotationDegrees(180));
            shadow(p,buffers.getBuffer(ground));
            buffers.endBatch(ground);
            if (i==1) {
                p.mulPose(Axis.YP.rotationDegrees(mc.player.yBodyRot));
                mc.getEntityRenderDispatcher().getRenderer(mc.player).render(mc.player,mc.player.getYRot(),1,p,buffers,light);
                buffers.endBatch();
            } else {
                p.mulPose(Axis.YP.rotationDegrees(yaw));
                p.scale(1f/16,1f/16,-1f/16);
                var pose=still?model.getAsJsonObject("poses").getAsJsonObject("neutral"):sample.getAsJsonObject("pose");
                if (!still) p.translate(n(sample.getAsJsonArray("move"),0),n(sample.getAsJsonArray("move"),1),0);
                var type=RenderType.entityCutoutNoCull(ResourceLocation.parse(model.get("texture").getAsString()));
                joint(p,buffers.getBuffer(type),"root",pose,light);
                buffers.endBatch(type);
            }
            p.popPose();
        }
        rendered=frame;
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        if (!ACTIVE || done) return;
        var mc=Minecraft.getInstance();
        try {
            if (error!=null) throw error;
            if (++ticks%300==0) System.out.println("D-M01 tick="+ticks+" frame="+frame+" screen="+mc.screen+" pos="+(mc.player==null?"-":mc.player.position()));
            if (ticks>12000) throw new IllegalStateException("Capture timeout");
            if (!open) {
                if (!(mc.screen instanceof TitleScreen) || mc.getOverlay()!=null || !mc.isGameLoadFinished()) return;
                dir=mc.gameDirectory.toPath().toAbsolutePath().normalize();
                if (!dir.getParent().endsWith("d-m01")) throw new IllegalStateException("Private directory required");
                try (var in=mc.getResourceManager().openAsReader(ResourceLocation.parse("lastcitadel:figures/drowned_jailer.json"))) {
                    model=JsonParser.parseReader(in).getAsJsonObject();
                }
                film=JsonParser.parseString(Files.readString(dir.resolve("probe.json"))).getAsJsonArray();
                Files.createDirectory(dir.resolve("frames"));
                open=true;
                mc.createWorldOpenFlows().openWorld(SAVE,()->error=new IllegalStateException("Cannot open stand"));
                return;
            }
            var server=mc.getSingleplayerServer();
            if (server==null || mc.level==null || mc.player==null) return;
            if (!ready) {
                if (pending) return;
                pending=true;
                var id=mc.player.getUUID();
                server.execute(()->{
                    try {
                        var player=server.getPlayerList().getPlayer(id);
                        if (!SAVE.equals(server.getWorldData().getLevelName())) throw new IllegalStateException("Wrong save");
                        player.serverLevel().setDayTime(8400);
                        player.teleportTo(player.serverLevel(),X,Y,Z,0,PITCH);
                        for (int x=54;x<=57;x++) for (int z=15;z<=16;z++) {
                            var floor=new BlockPos(x,87,z);
                            System.out.println("D-M01 floor "+floor+" "+player.serverLevel().getBlockState(floor));
                        }
                        ready=true;
                    } catch (Exception ex) { error=ex; }
                });
                return;
            }
            if (mc.screen!=null || mc.getOverlay()!=null || mc.player.distanceToSqr(X,Y,Z)>.001) return;
            mc.player.setXRot(PITCH);
            mc.player.setYRot(0);
            mc.player.setYHeadRot(0);
            mc.player.yBodyRot=0;
            mc.options.hideGui=true;
            mc.options.fov().set(36);
            boolean still=frame<VIEWS.length;
            int w=960,h=still?800:540;
            if (mc.getWindow().getWidth()!=w || mc.getWindow().getHeight()!=h) {
                mc.getWindow().setWidth(w);
                mc.getWindow().setHeight(h);
                mc.resizeDisplay();
                warmup=0;
            }
            if (++warmup<(still?145:14) || (still && warmup<280 && !mc.levelRenderer.hasRenderedAllSections()) || rendered!=frame) return;
            if (frame==0) {
                System.out.println("D-M01 options fps="+mc.options.framerateLimit().get()+" graphics="+mc.options.graphicsMode().get()+
                    " chunks="+mc.options.renderDistance().get()+" particles="+mc.options.particles().get()+" mip="+mc.options.mipmapLevels().get());
                if (mc.options.framerateLimit().get()!=10 || mc.options.renderDistance().get()!=2) throw new IllegalStateException("Check low-load profile");
            }
            try (var image=Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
                image.writeToFile(dir.resolve(still?VIEWS[frame]+".png":"frames/%04d.png".formatted(frame-VIEWS.length)));
            }
            if (++frame>=VIEWS.length+film.size()) {
                done=true;
                System.out.println("D-M01 complete frames="+frame);
                mc.stop();
            }
        } catch (Exception ex) {
            done=true;
            ex.printStackTrace();
            mc.stop();
        }
    }
}
