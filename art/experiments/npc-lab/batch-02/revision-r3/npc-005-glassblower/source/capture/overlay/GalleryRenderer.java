package dev.lastcitadel.client.combat.tavern;
import com.mojang.blaze3d.vertex.*;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.math.Axis;
import dev.lastcitadel.gameplay.lab.*;
import java.nio.file.*; import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.*;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.neoforged.api.distmarker.Dist;import net.neoforged.bus.api.SubscribeEvent;import net.neoforged.fml.common.EventBusSubscriber;import net.neoforged.neoforge.client.event.EntityRenderersEvent;
/** The actual game entity renderer. Uses sampled Blender bind-space skins, native texture & game lighting. */
@EventBusSubscriber(modid="lastcitadel",value=Dist.CLIENT)
public final class GalleryRenderer extends EntityRenderer<GalleryResident>{
 static long draws; static R3Bank.Pose lastPose; static long lastWorldTick; static int lastId;static String lastAsset,lastIdentity; static double lastSec;
 final Map<String,ResourceLocation> textures=new HashMap<>();
 @SubscribeEvent public static void register(EntityRenderersEvent.RegisterRenderers e){e.registerEntityRenderer(GalleryResident.TYPE.get(),GalleryRenderer::new);}
 GalleryRenderer(EntityRendererProvider.Context c){super(c);shadowRadius=.30f;}
 public ResourceLocation getTextureLocation(GalleryResident e){var b=R3Bank.get();return textures.computeIfAbsent(b.asset,k->{try(var in=new java.io.ByteArrayInputStream(b.atlasBytes)){var tex=new DynamicTexture(NativeImage.read(in));tex.setFilter(false,false);return Minecraft.getInstance().getTextureManager().register("npclabr3/"+k.toLowerCase(Locale.ROOT),tex);}catch(Exception ex){throw new IllegalStateException(ex);}});}
 @Override public boolean shouldRender(GalleryResident e,net.minecraft.client.renderer.culling.Frustum f,double x,double y,double z){return e.isR3();}
 @Override public void render(GalleryResident e,float yaw,float pt,PoseStack ps,MultiBufferSource buffers,int light){if(!e.isR3())return;double clock=e.level().getGameTime()+pt;var b=R3Bank.get();double sec=e.seconds(clock);var pose=b.at(sec);var root=pose.root();
 var d=e.feet(clock).subtract(e.getPosition(pt));ps.pushPose();ps.translate(d.x,d.y,d.z);ps.mulPose(Axis.YP.rotationDegrees((float)root[3]));
 var mat=ps.last();var out=buffers.getBuffer(RenderType.entityCutoutNoCull(getTextureLocation(e)));float[][] dst=new float[4][3];float[] tmp=new float[3];
 for(var part:b.raw.parts()){int bone=part.bone();var a=pose.a().skin()[bone];var z=pose.b().skin()[bone];for(var q:part.quads()){for(int i=0;i<4;i++){R3Bank.trans(a,q[i],dst[i]);R3Bank.trans(z,q[i],tmp);for(int j=0;j<3;j++)dst[i][j]+=(tmp[j]-dst[i][j])*pose.u();}
 float ax=dst[1][0]-dst[0][0],ay=dst[1][1]-dst[0][1],az=dst[1][2]-dst[0][2],bx=dst[2][0]-dst[0][0],by=dst[2][1]-dst[0][1],bz=dst[2][2]-dst[0][2];
 float nx=ay*bz-az*by,ny=az*bx-ax*bz,nz=ax*by-ay*bx,n=(float)Math.sqrt(nx*nx+ny*ny+nz*nz);if(n==0)continue;for(int i=0;i<4;i++)out.addVertex(mat.pose(),dst[i][0],dst[i][1],dst[i][2]).setColor(-1).setUv(q[i][3],q[i][4]).setOverlay(OverlayTexture.NO_OVERLAY).setLight(light).setNormal(mat,nx/n,ny/n,nz/n);
 }}ps.popPose();lastPose=pose;lastWorldTick=e.level().getGameTime();lastSec=sec;lastId=e.getId();lastAsset=b.asset;lastIdentity=b.identityCsv();draws++;}
}
