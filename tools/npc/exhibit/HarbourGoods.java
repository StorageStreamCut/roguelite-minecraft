package dev.lastcitadel.exhibit;

import com.google.gson.*;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Loose objects in the same model frame as HarbourView.part. No entities or item swaps. */
final class HarbourGoods {
    static final int HAUL = 60;
    private static final String INN="lastcitadel:textures/block/inn/";
    private static final String ROPE="lastcitadel:textures/block/tide/sea_rope.png";
    private static final String COIN="minecraft:textures/block/gold_block.png";
    private static final String TEA="minecraft:textures/block/orange_concrete.png";
    private final JsonObject cube, stein, library;
    private final JsonArray atlas = JsonParser.parseString("[1,1]").getAsJsonArray();

    HarbourGoods(JsonObject library) {
        this.library=library;
        stein=library.getAsJsonObject("modules").getAsJsonObject("grip_l/stein").getAsJsonObject("stein");
        cube=JsonParser.parseString("{center:[0,0,0],rotation:[0,0,0],size:[1,1,1],uv:{}}").getAsJsonObject();
        for (String face:new String[]{"north","south","west","east","up","down"})
            cube.getAsJsonObject("uv").add(face,JsonParser.parseString("[0,0,1,1]"));
    }

    private record Scene(PoseStack stack, MultiBufferSource.BufferSource buffers, int light,
                         JsonObject cube, JsonArray atlas) {
        void box(String path, double x,double y,double z, double w,double h,double d) {
            var type=RenderType.entityCutoutNoCull(ResourceLocation.parse(path));
            stack.pushPose();
            stack.translate(x,y,z);
            stack.scale((float)w,(float)h,(float)d);
            HarbourView.box(stack,buffers.getBuffer(type),cube,atlas,light);
            stack.popPose();
            buffers.endBatch(type);
        }
        void strand(String texture, Vector3f a,Vector3f b,double width) {
            var dir=new Vector3f(b).sub(a);
            float len=dir.length();
            if (len<.001f) return;
            stack.pushPose();
            stack.translate(a.x,a.y,a.z);
            stack.mulPose(new Quaternionf().rotationTo(new Vector3f(0,1,0),dir.normalize()));
            box(texture,0,len*.5,0,width,len+.10,width);
            stack.popPose();
        }
        void rope(Vector3f a, Vector3f b, double sag) {
            var last=a;
            for (int i=1;i<=6;i++) {
                float t=i/6f;
                var point=new Vector3f(a).lerp(b,t).add(0,(float)(-4*t*(1-t)*sag),0);
                strand(ROPE,last,point,1.04);
                last=point;
            }
        }
        void barrel(Vector3f c) {
            stack.pushPose();
            stack.translate(c.x,c.y,c.z);
            box(INN+"strap.png",0,-1.42,0,9.52,12.46,7.60);
            box(INN+"cask.png",0,4.82,0,9.24,.12,7.38);
            for (int side : new int[]{-1,1}) {
                for (double y : new double[]{-.71,3.55})
                    box(INN+"boards2.png",side*6.02,y,2.18,3.8,.87,1.05);
                box(INN+"boards2.png",side*7.66,1.42,2.18,1.05,4.6,1.05);
            }
            stack.popPose();
        }
        void teaSurface(float fill) {
            // In the grip frame of the approved stein. Leave its handle, wood and hoops intact.
            stack.pushPose();
            stack.translate(3.89, 0, -.45);
            for (int side : new int[]{-1, 1}) {
                box(INN+"boards2.png", side*1.98, 2.735, 0, .35, .31, 4.25);
                box(INN+"boards2.png", 0, 2.735, side*1.955, 3.61, .31, .34);
            }
            box("minecraft:textures/block/brown_concrete.png", 0, 2.601, 0, 3.62, .022, 3.58);
            if (fill > 0) {
                double spread = Math.min(1, Math.sqrt(15*fill));
                box(TEA, 0, 2.614 + .18*fill, 0, 3.62*spread, .02, 3.58*spread);
            }
            stack.popPose();
        }
        void moor(Household.Pose p) {
            var r=p.at("@line_r");
            var l=p.at("@line_l");
            float slack=1-p.at("@tension").x;
            // Existing post at X=52..53, Z=-6..-5. The wraps never follow the hands.
            // Keep the post fixed when Vald turns his right shoulder towards it.
            float angle=(float)Math.toRadians(-HAUL);
            var start=p.at("@post");
            rope(r,start,.26+1.6*slack);
            var point=start;
            for (int j=0;j<2;j++) {
                float h=21+j*1.35f;
                for (var end:new Vector3f[]{new Vector3f(-24.9f,h,28),
                        new Vector3f(-7.24f,h+.7f,28),new Vector3f(-7.24f,h+.7f,10.38f),
                        new Vector3f(-24.9f,h+1.35f,10.38f)}) {
                    end.rotateY(angle);
                    strand(ROPE,point,end,1.04);
                    point=end;
                }
            }
            rope(r,l,.58+1.25*slack);
            rope(l,p.at("@deck"),1.2);
            strand(ROPE,p.at("@deck"),p.at("@tail"),1.04);
        }
    }

    void draw(PoseStack stack, MultiBufferSource.BufferSource buffers, Household.Pose p, int light) {
        var scene=new Scene(stack,buffers,light,cube,atlas);
        if (p.channels.containsKey("@cask")) scene.barrel(p.at("@cask"));
        if (p.channels.containsKey("@line_r")) scene.moor(p);
        if (p.channels.containsKey("@copper")) {
            var c=p.at("@copper");
            stack.pushPose();
            stack.translate(c.x,c.y,c.z);
            for (int i=0;i<2;i++) {
                scene.box(COIN,0,0,0,2.65,.62-i*.02,2.65);
                stack.mulPose(Axis.YP.rotationDegrees(45));
            }
            stack.popPose();
        }
        if (p.channels.containsKey("@cup")) {
            var c=p.at("@cup");
            stack.pushPose();
            stack.translate(c.x,c.y,c.z);
            stack.mulPose(Axis.YP.rotationDegrees(p.at("@cup_yaw").y));
            var type=RenderType.entityCutoutNoCull(ResourceLocation.parse(library.get("texture").getAsString()));
            for (var box : stein.getAsJsonArray("boxes")) {
                var part = box.getAsJsonObject();
                // Only the two tavern foam pieces are above the upper hoop.
                if (part.getAsJsonArray("center").get(1).getAsFloat() > 2) continue;
                HarbourView.box(stack,buffers.getBuffer(type),part,library.getAsJsonArray("atlas"),light);
            }
            buffers.endBatch(type);
            var flow=p.at("@flow");
            scene.teaSurface(flow.z);
            stack.popPose();
            if (flow.x>flow.y) {
                var a=p.at("@spout");
                var b=p.at("@tea");
                scene.strand(TEA,new Vector3f(a).lerp(b,flow.y),new Vector3f(a).lerp(b,flow.x),.39);
            }
        }
    }
}
