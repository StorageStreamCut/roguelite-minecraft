package dev.lastcitadel.exhibit;

import com.google.gson.*;
import com.mojang.blaze3d.vertex.*;
import com.mojang.math.Axis;
import java.nio.file.*;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.core.BlockPos;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.*;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.*;
import org.joml.Vector3f;

/** Local client-only proof. Box conventions from C-R04's OathsView (e86e9d0). */
@EventBusSubscriber(modid="lastcitadel", value=Dist.CLIENT)
public final class HarbourView {
    private static final String SAVE="LastCitadel-BR01";
    private static final String[] IDS={"guard","innkeeper","weaver"};
    record Shot(String name, double x, double y, double z, float yaw, float pitch,
                        int fov, double range, int actor, float turn) {
        boolean group() { return actor < 0; }
    }
    private static final boolean MOTION = "npc-motion".equals(System.getProperty("lastcitadel.probe"));
    private static final int STEP = Math.max(1,Integer.getInteger("lastcitadel.motionStep",1));
    private static LastRound take;
    private static final boolean HARBOUR = "npc-harbour".equals(System.getProperty("lastcitadel.probe"));
    private static HarbourShift shift;
    private static int filmed, drawn = -1;
    private static final boolean EXPANDED = "npc-quay".equals(System.getProperty("lastcitadel.probe"));
    private static final boolean GARRISON = "npc-garrison".equals(System.getProperty("lastcitadel.probe"));
    private static final String[] WATCH = {"garrison_captain", "garrison_recruit", "garrison_instructor"};
    private static final String[] SCALE = {WATCH[0], WATCH[1], WATCH[2], "player"};
    private static final Shot[] SHOTS = GARRISON ? new Shot[]{
        new Shot("front", -37.5,83,-26.5,180,7.2f,30,4.82,-1,0),
        new Shot("rear", -37.5,83,-26.5,180,7.2f,30,4.82,-1,180),
        new Shot("neutral", -37.5,83,-26.5,180,6.6f,31,5.15,-1,0),
        new Shot("captain", -40.5,83,-61.32,180,9.4f,39,3.56,0,24),
        new Shot("recruit", -36.25,83,-31.5,90,10,38,3.62,1,-22),
        new Shot("instructor", -38.5,83,-26.75,0,9.8f,39,3.61,2,23)
    } : HARBOUR ? HarbourShift.SHOTS : MOTION
        ? new Shot[]{new Shot("last-round",1.55,81,30,90,8.0f,33,4.75,-1,0)}
        : EXPANDED ? quayShots() : new Shot[] {
        new Shot("front", .5,83,-39.25,180,5.4f,31,5.10,-1,0),
        new Shot("rear", .5,83,-39.25,180,5.4f,31,5.10,-1,180),
        new Shot("watch", -40.5,83,-61.32,180,7.8f,47,3.38,0,19),
        new Shot("copper-star", .75,81,29.52,90,10,35,3.98,1,12),
        new Shot("looms", 17.4,83,-44.5,-90,8.75f,32,4.32,2,24)
    };
    private static Shot[] quayShots() {
        var shots = new ArrayList<Shot>();
        for (var group : Quay.GROUPS.keySet()) {
            for (int turn : new int[]{0, 180}) {
                boolean panorama = group.equals("all");
                double range = panorama ? 14.5 : 5.10;
                shots.add(new Shot(group + (turn == 0 ? "-front" : "-rear"),
                        .5, 83, -44.35 + range, 180, panorama ? 1.94f : 5.4f, 31, range, -1, turn));
            }
        }
        return shots.toArray(Shot[]::new);
    }

    private static String[] cast(Shot shot) {
        if (GARRISON) return shot.name.equals("neutral") ? SCALE : WATCH;
        return EXPANDED ? Quay.GROUPS.get(shot.name.split("-")[0]) : new String[]{"guard","innkeeper","weaver","player"};
    }

    private static final String[] SIDES={"north","south","east","west","up","down"};
    private static final int[][] AXES={{-3,1,-2},{3,-1,-2},{1,3,-2},{-1,-3,-2},{2,1,-3},{-2,1,3}};
    private static final Map<String,JsonObject> models=new LinkedHashMap<>();
    private static boolean opened,finished;
    private static volatile boolean ready,busy;
    private static volatile Exception failure;
    private static int ticks,frames,view;
    private static Path root;
    private static void openGarrison(Minecraft mc) {
        // Use a new Creative save with the B-R01 regions, without importing another profile's player or registry data.
        var save = root.resolve("saves").resolve(SAVE);
        if (Files.exists(save.resolve("level.dat")) || !Files.isRegularFile(save.resolve("region/r.-1.-1.mca"))) {
            throw new IllegalStateException("Expected a fresh B-R01 region copy");
        }
        var settings = new LevelSettings(SAVE, GameType.CREATIVE, false, Difficulty.PEACEFUL,
                true, new GameRules(), WorldDataConfiguration.DEFAULT);
        mc.createWorldOpenFlows().createFreshLevel(SAVE, settings, new WorldOptions(20270102L, true, false),
                WorldPresets::createNormalWorldDimensions, mc.screen);
    }

    private static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath("lastcitadel",path);
    }
    private static float f(JsonArray a,int i){return a.get(i).getAsFloat();}
    private static void transform(PoseStack p, JsonArray pos,JsonArray rot){
        p.translate(f(pos,0),f(pos,1),f(pos,2));
        p.mulPose(Axis.ZP.rotationDegrees(f(rot,2)));p.mulPose(Axis.YP.rotationDegrees(f(rot,1)));p.mulPose(Axis.XP.rotationDegrees(f(rot,0)));
    }
    private static Vector3f axis(int code,JsonArray size){
        int k=Math.abs(code)-1;return new Vector3f().setComponent(k,Math.signum(code)*f(size,k)*.5f);
    }
    static void box(PoseStack p,VertexConsumer out,JsonObject box,JsonArray atlas,int light){
        p.pushPose();transform(p,box.getAsJsonArray("center"),box.getAsJsonArray("rotation"));
        var size=box.getAsJsonArray("size");
        for(int i=0;i<6;i++){
            var uv=box.getAsJsonObject("uv").getAsJsonArray(SIDES[i]);
            var n=axis(AXES[i][0],size);var u=axis(AXES[i][1],size);var v=axis(AXES[i][2],size);
            var normal=new Vector3f(n).normalize();
            for(int j=0;j<4;j++){
                int a=(j==1||j==2)?1:-1,b=j>=2?1:-1;
                var vertex=new Vector3f(n).fma(a,u).fma(b,v);
                out.addVertex(p.last().pose(),vertex.x,vertex.y,vertex.z).setColor(255,255,255,255)
                    .setUv(f(uv,a>0?2:0)/f(atlas,0),f(uv,b>0?3:1)/f(atlas,1))
                    .setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(p.last(),normal.x,normal.y,normal.z);
            }
        }
        p.popPose();
    }
    private static void part(PoseStack p, VertexConsumer out, JsonObject model,
                             JsonObject pose, Household.Pose motion, int light, String name) {
        if (motion != null && motion.hidden.contains(name)) return;
        var nodes = model.getAsJsonObject("nodes");
        var node = nodes.getAsJsonObject(name);
        p.pushPose();
        var bind = node.getAsJsonArray("offset");
        if (motion == null) transform(p, bind, pose.getAsJsonArray(name));
        else transform(p, motion.offset(name, bind), Household.vector(motion.at(name)));
        for (var b : node.getAsJsonArray("boxes")) {
            box(p, out, b.getAsJsonObject(), model.getAsJsonArray("atlas"), light);
        }
        for (String child : nodes.keySet()) {
            var link = nodes.getAsJsonObject(child);
            var parent = link.get("parent");
            if (!parent.isJsonNull() && name.equals(parent.getAsString())) {
                part(p, out, model, pose, motion, light, child);
            }
        }
        p.popPose();
    }

    // The stand uses meshes without entities, so draw the vanilla contact shadow explicitly.
    private static void shadow(PoseStack p, VertexConsumer out, int alpha) {
        for (int j = 0; j < 4; j++) {
            float u = j >= 2 ? 1 : 0;
            float v = j == 1 || j == 2 ? 1 : 0;
            out.addVertex(p.last().pose(), (u - .5f) * 1.58f, -.007f, (v - .5f) * 1.06f)
                    .setColor(255,255,255,alpha).setUv(u,v).setOverlay(OverlayTexture.NO_OVERLAY)
                    .setLight(15728880).setNormal(p.last(),0,1,0);
        }
    }

    // A longer lens avoids stretching people at the ends of the thirteen-person row.
    @SubscribeEvent
    public static void lens(ViewportEvent.ComputeFov event) {
        if (HARBOUR && !finished && ready && event.usedConfiguredFov()) {
            event.setFOV(HarbourShift.fieldOfView(view,filmed));
        }
        if (MOTION && !finished && ready && event.usedConfiguredFov()) {
            event.setFOV(LastRound.fieldOfView(filmed));
        }
        if (EXPANDED && !finished && ready && event.usedConfiguredFov() && cast(SHOTS[view]) == Quay.ALL) {
            event.setFOV(12.1);
        }
    }

    @SubscribeEvent
    public static void render(RenderLevelStageEvent event) {
        if (!ready || finished || event.getStage()!=RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        var mc=Minecraft.getInstance();
        var cam=event.getCamera().getPosition();
        var stack=event.getPoseStack();
        var buffers=mc.renderBuffers().bufferSource();
        Shot shot=SHOTS[view];
        var ground=RenderType.entityShadow(ResourceLocation.withDefaultNamespace("textures/misc/shadow.png"));
        var company = HARBOUR ? shift.actors(view,filmed) : null;
        var actors = HARBOUR ? Arrays.stream(company).map(HarbourShift.Actor::key).toArray(String[]::new)
                : MOTION ? LastRound.ROLES : cast(shot);
        double[] x={-2.05,-.55,.90,2.25};
        float[] angle={12,6,-9,-18};
        if (EXPANDED || GARRISON) {
            x = new double[actors.length];
            angle = new float[actors.length];
            for (int i = 0; i < actors.length; i++) {
                x[i] = (i - (actors.length - 1) * .5) * (actors == Quay.ALL ? 1.54 : actors == WATCH ? 1.65 : 1.46);
                angle[i] = (float) Math.toDegrees(Math.atan2(-x[i], shot.range)) * .72f;
            }
        }
        stack.pushPose();
        if (!HARBOUR) {
            stack.translate(shot.x-cam.x,shot.y+.01-cam.y,shot.z-cam.z);
            stack.mulPose(Axis.YP.rotationDegrees(180-shot.yaw));
            stack.translate(0,0,-shot.range);
        }
        for (int i=0;i<actors.length;i++) {
            if (!shot.group() && i!=shot.actor) continue;
            stack.pushPose();
            var actor = MOTION ? take.actor(i,filmed) : null;
            var worker = HARBOUR ? company[i] : null;
            double lateral = MOTION ? actor.x() : shot.group() ? x[i] : 0;
            double depth = MOTION ? actor.z() : 0;
            if (HARBOUR) stack.translate(worker.x()-cam.x,worker.y()+.01-cam.y,worker.z()-cam.z);
            else stack.translate(lateral,0,depth);
            shadow(stack,buffers.getBuffer(ground),158);
            if (HARBOUR && worker.pose().channels.containsKey("@cask")) {
                var c = worker.pose().at("@cask");
                float height = Math.clamp((c.y - 7.65f) / 7.4f, 0, 1);
                float unit = worker.pose().scale / 16;
                stack.pushPose();
                stack.mulPose(Axis.YP.rotationDegrees(worker.facing()));
                stack.translate(c.x * unit, .0005f, -c.z * unit);
                stack.scale(.62f + .13f * height, 1, .77f + .14f * height);
                shadow(stack,buffers.getBuffer(ground),Math.round(194 - 107 * height));
                stack.popPose();
            }
            buffers.endBatch(ground);
            if (HARBOUR) stack.translate(0,-.008,0);
            stack.mulPose(Axis.YP.rotationDegrees(HARBOUR ? worker.facing() : MOTION ? actor.facing() : shot.turn+(shot.group()?angle[i]:0)));
            double yaw=Math.toRadians(shot.yaw);
            double range=shot.range-depth;
            int light=LevelRenderer.getLightColor(mc.level,HARBOUR
                ? BlockPos.containing(worker.x(),worker.y()+1.55,worker.z()) : BlockPos.containing(
                shot.x-range*Math.sin(yaw)-lateral*Math.cos(yaw), shot.y+1.55,
                shot.z+range*Math.cos(yaw)-lateral*Math.sin(yaw)));
            if (actors[i].equals("player")) {
                // Render the live local player at native scale. No skin or player model in the pack.
                stack.mulPose(Axis.YP.rotationDegrees(mc.player.yBodyRot));
                mc.getEntityRenderDispatcher().getRenderer(mc.player)
                    .render(mc.player,mc.player.getYRot(),1,stack,buffers,light);
                buffers.endBatch();
            } else {
                var model=models.get(MOTION ? actor.key() : actors[i]);
                var type=RenderType.entityCutoutNoCull(ResourceLocation.parse(model.get("texture").getAsString()));
                float unit = (model.has("scale") ? model.get("scale").getAsFloat() : 1f) / 16;
                stack.scale(unit, unit, -unit);
                var pose = HARBOUR ? worker.pose() : MOTION ? actor.pose() : null;
                // The reference sampler starts in bind pose with all hand props hidden.
                if (GARRISON && shot.name.equals("neutral")) pose = new Household.Pose(model,12.35f,0,1);
                part(stack,buffers.getBuffer(type),model,
                    model.getAsJsonObject("poses").getAsJsonObject("presentation"),pose,light,"root");
                buffers.endBatch(type);
                if (HARBOUR) shift.goods.draw(stack,buffers,worker.pose(),light);
            }
            stack.popPose();
        }
        stack.popPose();
        if (HARBOUR || MOTION) drawn = filmed;
    }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        if (finished || (!GARRISON && !HARBOUR && !MOTION && !EXPANDED && !"npc-art".equals(System.getProperty("lastcitadel.probe")))) return;
        var mc=Minecraft.getInstance();
        try {
            if (failure!=null) throw failure;
            if (++ticks>(HARBOUR || MOTION ? 72000 : 12000)) throw new IllegalStateException("Frame timeout: "+view);
            if (!opened) {
                if (mc.getOverlay()!=null || !(mc.screen instanceof TitleScreen) || !mc.isGameLoadFinished()) return;
                root=mc.gameDirectory.toPath().toAbsolutePath().normalize();
                if (!root.getParent().endsWith(GARRISON ? "d-r05" : HARBOUR ? "d-r04" : MOTION ? "d-r03" : EXPANDED ? "d-r02" : "d-r01")) throw new IllegalStateException("Use private profile");
                if (GARRISON || HARBOUR || EXPANDED || MOTION) Quay.load(models);
                else for (String key: IDS) {
                    try (var in=mc.getResourceManager().openAsReader(id("figures/npc/"+key+".json"))) {
                        models.put(key,JsonParser.parseReader(in).getAsJsonObject());
                    }
                }
                if (MOTION) {
                    take = new LastRound(models);
                    Files.createDirectory(root.resolve("frames"));
                    take.saveKeys(root.resolve("frames/last-round.jsonl"));
                }
                if (HARBOUR) {
                    shift = new HarbourShift(models);
                    Files.createDirectory(root.resolve("frames"));
                }
                opened=true;
                if (GARRISON) openGarrison(mc);
                else mc.createWorldOpenFlows().openWorld(SAVE,()->failure=new IllegalStateException("Open failed"));
                return;
            }
            var server=mc.getSingleplayerServer();
            if (server==null || mc.level==null || mc.player==null || busy) return;
            var shot=SHOTS[view];
            if (!ready) {
                busy=true;
                var playerId=mc.player.getUUID();
                server.execute(()->{
                    try {
                        var player=server.getPlayerList().getPlayer(playerId);
                        if (!SAVE.equals(server.getWorldData().getLevelName())) throw new IllegalStateException("Wrong save");
                        if (HARBOUR) player.setGameMode(net.minecraft.world.level.GameType.SPECTATOR);
                        player.serverLevel().setDayTime(HARBOUR || MOTION ? 18000 : 5400);
                        player.teleportTo(player.serverLevel(),shot.x,shot.y,shot.z,shot.yaw,shot.pitch);
                        ready=true;
                    } catch (Exception ex) { failure=ex; }
                    finally { busy=false; }
                });
                return;
            }
            if (mc.screen!=null || mc.getOverlay()!=null || mc.player.distanceToSqr(shot.x,shot.y,shot.z)>.001) return;
            mc.options.hideGui=true;
            mc.options.fov().set(shot.fov);
            mc.player.setXRot(shot.pitch);
            mc.player.setYRot(shot.yaw);
            mc.player.setYHeadRot(shot.yaw);
            mc.player.yBodyRot=shot.yaw;
            int w=shot.group()?3072:1600, h=shot.group()?1344:1440;
            if (GARRISON) {
                w = shot.group() ? (cast(shot) == WATCH ? 2048 : 2400) : 1024;
                h = shot.group() ? 1000 : 1152;
            }
            if (HARBOUR || MOTION) {
                w = STEP == 1 ? (HARBOUR ? 1280 : 1440) : 960;
                h = w*9/16;
            }
            if (EXPANDED && cast(shot) == Quay.ALL) {
                w = 7168;
                h = 1040;
            }
            if (mc.getWindow().getHeight()!=h || mc.getWindow().getWidth()!=w) {
                mc.getWindow().setWidth(w);
                mc.getWindow().setHeight(h);
                mc.resizeDisplay();
            }
            if (HARBOUR) {
                if (++frames<(view==0?130:38) || (frames<245 && !mc.levelRenderer.hasRenderedAllSections())) return;
                if (drawn!=filmed) return;
                try (var image=Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
                    image.writeToFile(root.resolve("frames/%05d.png".formatted(filmed)));
                }
                if (filmed%HarbourShift.HZ==0) System.out.println("D-R04 frame "+filmed+" "+shot.name);
                filmed+=STEP;
                if (filmed>=HarbourShift.CUT[view+1]) {
                    ready=false;
                    frames=0;
                    if (++view==SHOTS.length) {
                        finished=true;
                        System.out.println("D-R04 complete, "+HarbourShift.HZ+" samples/s, step "+STEP);
                        mc.stop();
                    }
                }
                return;
            }
            if (MOTION) {
                if (++frames < 145 || (frames < 280 && !mc.levelRenderer.hasRenderedAllSections())) return;
                // The client may execute several ticks per render. Accept one completed draw per frame.
                if (drawn != filmed) return;
                try (var image=Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
                    image.writeToFile(root.resolve("frames/%05d.png".formatted(filmed)));
                }
                if (filmed % LastRound.HZ == 0) System.out.println("D-R03 frame "+filmed);
                filmed += STEP;
                if (filmed >= LastRound.COUNT) {
                    finished=true;
                    System.out.println("D-R03 complete, "+LastRound.HZ+" samples/s, step "+STEP);
                    mc.stop();
                }
                return;
            }
            if (++frames<(view==0?300:22) || (!mc.levelRenderer.hasRenderedAllSections() && frames<175)) return;
            try (var image=Screenshot.takeScreenshot(mc.getMainRenderTarget())) {
                image.writeToFile(root.resolve(shot.name+".png"));
            }
            System.out.println((GARRISON ? "D-R05 " : EXPANDED ? "D-R02 " : "D-R01 ")+shot.name+" "+mc.player.position());
            ready=false;
            frames=0;
            if (++view==SHOTS.length) {
                finished=true;
                mc.stop();
            }
        } catch (Exception ex) {
            ex.printStackTrace();
            finished=true;
            mc.stop();
        }
    }
}
