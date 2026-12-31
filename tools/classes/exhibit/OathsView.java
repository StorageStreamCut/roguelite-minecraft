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
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.*;
import net.minecraft.world.level.block.*;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.*;
import org.joml.Vector3f;

/** Only runs in a new isolated local development world with -Pprobe=oaths. */
@EventBusSubscriber(modid="lastcitadel", value=Dist.CLIENT)
public final class OathsView {
    private static final String SAVE="Oaths-C04";
    private static final int Y=-59;
    private static final String[] IDS={"warrior","ranger","mage","priest"};
    // Same scale and eye height across the four views. Leave room for the
    // blade on the left in front and the open book on the right in reverse.
    private record Shot(String file, boolean rear, boolean pair, float pitch, double[] x) {
        int width(){return pair ? 2560 : 3072;}
        int height(){return pair ? 1440 : 1280;}
        float yaw(int i){return (rear ? 180 : 0) + (pair ? (i==1 ? 11 : -11) : (1.5f-i)*12);}
    }
    private static final Shot[] SHOTS = {
        new Shot("minecraft.png", false, false, 2.45f, new double[]{-2.93, -.61, 1.72, 4.31}),
        new Shot("minecraft-rear.png", true, false, 4, new double[]{-3.77, -1.32, .91, 3.33}),
        new Shot("duo.png", false, true, 8, new double[]{0, -1.33, 0, 1.65}),
        new Shot("reverse.png", true, true, 8, new double[]{0, -1.36, 0, .98})
    };
    private static final String[] SIDES={"north","south","east","west","up","down"};
    private static final int[][] AXES={{-3,1,-2},{3,-1,-2},{1,3,-2},{-1,-3,-2},{2,1,-3},{-2,1,3}};
    private static final Map<String,JsonObject> models=new LinkedHashMap<>();
    private static boolean started,submitted,finished;
    private static volatile boolean ready,failed;
    private static int ticks,frames,view;
    private static Path root;
    private static ResourceLocation id(String path){return ResourceLocation.fromNamespaceAndPath("lastcitadel",path);}
    private static void stage(ServerPlayer player){
        var world=player.serverLevel();
        if (!world.getServer().getWorldData().getLevelName().equals(SAVE)) throw new IllegalStateException();
        world.setDayTime(9000L);world.setWeatherParameters(100000,0,false,false);
        for(int x=-11;x<=11;x++) for(int z=-6;z<=10;z++){
            var base=new BlockPos(x,Y-1,z);
            var floor=(z==2||z==-2)?Blocks.POLISHED_DEEPSLATE:(x+z)%4==0?Blocks.CRACKED_STONE_BRICKS:Blocks.STONE_BRICKS;
            world.setBlock(base,floor.defaultBlockState(),2);
        }
        for(int x=-11;x<=11;x++) for(int h=0;h<7;h++){
            var back=(x+h)%4==0?Blocks.CRACKED_DEEPSLATE_BRICKS:Blocks.DEEPSLATE_BRICKS;
            world.setBlock(new BlockPos(x,Y+h,-5),back.defaultBlockState(),2);
            if(h==0||h==5||Math.abs(x)%4==0){
                world.setBlock(new BlockPos(x,Y+h,-4),(h==0||h==5?Blocks.POLISHED_DEEPSLATE:Blocks.DEEPSLATE_TILES).defaultBlockState(),2);
            }else if(Math.abs(x)%4==2 && h<5){
                world.setBlock(new BlockPos(x,Y+h,-4),Blocks.RED_TERRACOTTA.defaultBlockState(),2);
            }
        }
        for(int x: new int[]{-8,-4,0,4,8}){
            for(int h=0;h<3;h++){
                String piece = h==0 ? "pier_base" : h==2 ? "pier_cap" : "pier_shaft";
                world.setBlock(new BlockPos(x,Y+h,-3),BuiltInRegistries.BLOCK.get(id(piece)).defaultBlockState(),2);
            }
            world.setBlock(new BlockPos(x,Y+3,-3),Blocks.CHISELED_DEEPSLATE.defaultBlockState(),2);
            var lamp=BuiltInRegistries.BLOCK.get(id("sun_cresset")).defaultBlockState()
                    .setValue(BlockStateProperties.HORIZONTAL_FACING,Direction.SOUTH);
            world.setBlock(new BlockPos(x,Y+3,-2),lamp,2);
        }
        player.getAbilities().flying=true;player.onUpdateAbilities();
        player.teleportTo(world,.5,Y+.15,9.15,180,SHOTS[0].pitch());ready=true;
    }
    private static float f(JsonArray a,int i){return a.get(i).getAsFloat();}
    private static void transform(PoseStack p, JsonArray pos,JsonArray rot){
        p.translate(f(pos,0),f(pos,1),f(pos,2));
        p.mulPose(Axis.ZP.rotationDegrees(f(rot,2)));p.mulPose(Axis.YP.rotationDegrees(f(rot,1)));p.mulPose(Axis.XP.rotationDegrees(f(rot,0)));
    }
    private static Vector3f axis(int code,JsonArray size){
        int k=Math.abs(code)-1;return new Vector3f().setComponent(k,Math.signum(code)*f(size,k)*.5f);
    }
    private static void box(PoseStack p,VertexConsumer out,JsonObject box,JsonArray atlas){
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
                    .setOverlay(OverlayTexture.NO_OVERLAY).setLight(15728880).setNormal(p.last(),normal.x,normal.y,normal.z);
            }
        }
        p.popPose();
    }
    private static void part(PoseStack p, VertexConsumer out, JsonObject model,
                             JsonObject pose, JsonObject mounts, String name) {
        var nodes = model.getAsJsonObject("nodes");
        var node = nodes.getAsJsonObject(name);
        var mount = mounts.getAsJsonObject(name);
        p.pushPose();
        transform(p, mount == null ? node.getAsJsonArray("offset") : mount.getAsJsonArray("offset"),
                mount == null ? pose.getAsJsonArray(name) : mount.getAsJsonArray("rotation"));
        for (var b : node.getAsJsonArray("boxes")) {
            box(p, out, b.getAsJsonObject(), model.getAsJsonArray("atlas"));
        }
        for (String child : nodes.keySet()) {
            var link = mounts.has(child) ? mounts.getAsJsonObject(child) : nodes.getAsJsonObject(child);
            var parent = link.get("parent");
            if (!parent.isJsonNull() && name.equals(parent.getAsString())) {
                part(p, out, model, pose, mounts, child);
            }
        }
        p.popPose();
    }

    // The stand uses meshes without entities, so draw the vanilla contact shadow explicitly.
    private static void shadow(PoseStack p, VertexConsumer out) {
        for (int j = 0; j < 4; j++) {
            float u = j >= 2 ? 1 : 0;
            float v = j == 1 || j == 2 ? 1 : 0;
            out.addVertex(p.last().pose(), (u - .5f) * 1.58f, -.007f, (v - .5f) * 1.06f)
                    .setColor(255,255,255,158).setUv(u,v).setOverlay(OverlayTexture.NO_OVERLAY)
                    .setLight(15728880).setNormal(p.last(),0,1,0);
        }
    }
    @SubscribeEvent public static void render(RenderLevelStageEvent event){
        if(!ready||finished||event.getStage()!=RenderLevelStageEvent.Stage.AFTER_ENTITIES)return;
        var mc=Minecraft.getInstance();var cam=event.getCamera().getPosition();var stack=event.getPoseStack();
        var buffers=mc.renderBuffers().bufferSource();
        Shot shot = SHOTS[view];
        var ground = RenderType.entityShadow(ResourceLocation.withDefaultNamespace("textures/misc/shadow.png"));
        for (int i = 0; i < IDS.length; i++) {
            if (shot.pair() && i != 1 && i != 3) continue;
            String key = IDS[i];
            var model = models.get(key);
            var type = RenderType.entityCutoutNoCull(id("textures/entity/classes/" + key + ".png"));
            boolean stowed = shot.rear() && model.has("mounts") && model.getAsJsonObject("mounts").has("stowed");
            var mounts = stowed ? model.getAsJsonObject("mounts").getAsJsonObject("stowed") : new JsonObject();
            var pose = model.getAsJsonObject("poses").getAsJsonObject(
                    stowed || shot.rear() && key.equals("mage") ? "neutral" : "presentation");
            stack.pushPose();
            stack.translate(.5 + shot.x()[i] - cam.x, Y + .01 - cam.y, (shot.pair() ? 4 : .5) - cam.z);
            shadow(stack, buffers.getBuffer(ground));
            buffers.endBatch(ground);
            stack.mulPose(Axis.YP.rotationDegrees(shot.yaw(i)));
            stack.scale(.0625f, .0625f, -.0625f);
            part(stack, buffers.getBuffer(type), model, pose, mounts, "root");
            buffers.endBatch(type);
            stack.popPose();
        }
    }
    @SubscribeEvent public static void tick(ClientTickEvent.Post e){
        if(finished||!"oaths".equals(System.getProperty("lastcitadel.probe")))return;
        var mc=Minecraft.getInstance();
        try{
            if(failed||++ticks>2400)throw new IllegalStateException("Showcase failed or timed out");
            mc.options.pauseOnLostFocus=false;
            if(!started){
                if(mc.getOverlay()!=null||!(mc.screen instanceof TitleScreen)||!mc.isGameLoadFinished())return;
                root=mc.gameDirectory.toPath().toAbsolutePath().normalize();
                if(!root.getParent().endsWith("c-r04")||Files.exists(root.resolve("saves/"+SAVE)))throw new IllegalStateException("Use a new exhibit directory");
                for(String key:IDS)try(var in=mc.getResourceManager().openAsReader(id("figures/classes/"+key+".json"))){models.put(key,JsonParser.parseReader(in).getAsJsonObject());}
                started=true;var rules=new GameRules();
                for(var k:List.of(GameRules.RULE_DAYLIGHT,GameRules.RULE_WEATHER_CYCLE,GameRules.RULE_DOMOBSPAWNING))rules.getRule(k).set(false,null);
                var settings=new LevelSettings(SAVE,GameType.CREATIVE,false,Difficulty.PEACEFUL,true,rules,WorldDataConfiguration.DEFAULT);
                mc.createWorldOpenFlows().createFreshLevel(SAVE,settings,new WorldOptions(31042026L,false,false),ra->ra.registryOrThrow(Registries.WORLD_PRESET).getHolderOrThrow(WorldPresets.FLAT).value().createWorldDimensions(),mc.screen);return;
            }
            var server=mc.getSingleplayerServer();if(server==null||mc.level==null||mc.player==null)return;
            if(!submitted){submitted=true;var id=mc.player.getUUID();server.execute(()->{try{stage(server.getPlayerList().getPlayer(id));}catch(Exception err){failed=true;err.printStackTrace();}});return;}
            if(!ready||mc.screen!=null||mc.getOverlay()!=null)return;
            Shot shot = SHOTS[view];
            mc.options.hideGui=true;mc.options.fov().set(shot.pair()?34:31);mc.player.setYRot(180);mc.player.setXRot(shot.pitch());
            if (mc.getWindow().getHeight()!=shot.height() || mc.getWindow().getWidth()!=shot.width()) {
                mc.getWindow().setWidth(shot.width());
                mc.getWindow().setHeight(shot.height());
                mc.resizeDisplay();
            }
            if(++frames<(view==0?105:24)||(!mc.levelRenderer.hasRenderedAllSections()&&frames<175))return;
            try(var image=Screenshot.takeScreenshot(mc.getMainRenderTarget())){image.writeToFile(root.resolve(shot.file()));}
            if(++view<SHOTS.length){frames=0;return;}
            finished=true;mc.stop();
        }catch(Exception ex){ex.printStackTrace();finished=true;mc.stop();}
    }
}
