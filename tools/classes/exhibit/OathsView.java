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
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.level.*;
import net.minecraft.world.level.block.*;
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
    private static final String[] SIDES={"north","south","east","west","up","down"};
    private static final int[][] AXES={{-3,1,-2},{3,-1,-2},{1,3,-2},{-1,-3,-2},{2,1,-3},{-2,1,3}};
    private static final Map<String,JsonObject> models=new LinkedHashMap<>();
    private static boolean started,submitted,finished;
    private static volatile boolean ready,failed;
    private static int ticks,frames;
    private static Path root;
    private static ResourceLocation id(String path){return ResourceLocation.fromNamespaceAndPath("lastcitadel",path);}
    private static void stage(ServerPlayer player){
        var world=player.serverLevel();
        if (!world.getServer().getWorldData().getLevelName().equals(SAVE)) throw new IllegalStateException();
        world.setDayTime(9000L);world.setWeatherParameters(100000,0,false,false);
        for(int x=-11;x<=11;x++) for(int z=-6;z<=10;z++){
            var base=new BlockPos(x,Y-1,z);
            var floor=(z==1||z==-2)?Blocks.POLISHED_ANDESITE:(x+z)%4==0?Blocks.CRACKED_STONE_BRICKS:Blocks.STONE_BRICKS;
            world.setBlock(base,floor.defaultBlockState(),2);
        }
        for(int x=-11;x<=11;x++) for(int h=0;h<7;h++){
            var back=(x+h)%4==0?Blocks.CRACKED_DEEPSLATE_BRICKS:Blocks.DEEPSLATE_BRICKS;
            world.setBlock(new BlockPos(x,Y+h,-5),back.defaultBlockState(),2);
            if(h==0||h==5||Math.abs(x)%4==0){
                world.setBlock(new BlockPos(x,Y+h,-4),(h==0||h==5?Blocks.POLISHED_DEEPSLATE:Blocks.DEEPSLATE_TILES).defaultBlockState(),2);
            }else if(Math.abs(x)%4==2 && h<5){
                world.setBlock(new BlockPos(x,Y+h,-4),Blocks.RED_WOOL.defaultBlockState(),2);
            }
        }
        for(int x: new int[]{-8,-4,0,4,8}){
            for(int h=0;h<3;h++) world.setBlock(new BlockPos(x,Y+h,-3),(h==1?Blocks.DEEPSLATE_BRICK_WALL:Blocks.CHISELED_DEEPSLATE).defaultBlockState(),2);
            world.setBlock(new BlockPos(x,Y+3,-3),Blocks.LANTERN.defaultBlockState(),2);
        }
        player.getAbilities().flying=true;player.onUpdateAbilities();
        player.teleportTo(world,-.05,Y+.15,8.95,180,3);ready=true;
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
    private static void part(PoseStack p,VertexConsumer out,JsonObject model,String name){
        var nodes=model.getAsJsonObject("nodes");var node=nodes.getAsJsonObject(name);p.pushPose();
        transform(p,node.getAsJsonArray("offset"),model.getAsJsonObject("poses").getAsJsonObject("presentation").getAsJsonArray(name));
        for(var b:node.getAsJsonArray("boxes"))box(p,out,b.getAsJsonObject(),model.getAsJsonArray("atlas"));
        for(String child:nodes.keySet()){
            var parent=nodes.getAsJsonObject(child).get("parent");
            if(!parent.isJsonNull()&&name.equals(parent.getAsString()))part(p,out,model,child);
        }
        p.popPose();
    }
    @SubscribeEvent public static void render(RenderLevelStageEvent event){
        if(!ready||finished||event.getStage()!=RenderLevelStageEvent.Stage.AFTER_ENTITIES)return;
        var mc=Minecraft.getInstance();var cam=event.getCamera().getPosition();var stack=event.getPoseStack();
        var buffers=mc.renderBuffers().bufferSource();
        for(int i=0;i<IDS.length;i++){
            String key=IDS[i];var type=RenderType.entityCutoutNoCull(id("textures/entity/classes/"+key+".png"));
            stack.pushPose();stack.translate(.5+(i-1.5)*2.37-cam.x,Y+.01-cam.y,.5-cam.z);
            stack.mulPose(Axis.YP.rotationDegrees((1.5f-i)*12));stack.scale(.0625f,.0625f,-.0625f);
            part(stack,buffers.getBuffer(type),models.get(key),"root");buffers.endBatch(type);stack.popPose();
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
            mc.options.hideGui=true;mc.options.fov().set(41);mc.player.setYRot(180);mc.player.setXRot(3);
            if(mc.getWindow().getHeight()!=1440||mc.getWindow().getWidth()!=2560){mc.getWindow().setWidth(2560);mc.getWindow().setHeight(1440);mc.resizeDisplay();}
            if(++frames<105||(!mc.levelRenderer.hasRenderedAllSections()&&frames<175))return;
            try(var image=Screenshot.takeScreenshot(mc.getMainRenderTarget())){image.writeToFile(root.resolve("minecraft.png"));}
            finished=true;mc.stop();
        }catch(Exception ex){ex.printStackTrace();finished=true;mc.stop();}
    }
}
