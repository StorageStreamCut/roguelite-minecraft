package dev.lastcitadel.client.combat.gate;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.phys.Vec3;

import static java.lang.Math.*;

/** All coordinates are in blocks from the centre of the sill. +Z points into the hall. */
final class GateMesh {
    static final int SHALE = 0, STEEL = 1, VERDIGRIS = 2, COPPER = 3, EDGE = 4,
            ONYX = 5, WHITE = 7, MIST = 12, STAR = 13, CHIP = 14;
    static final int FULL = 0xf000f0;
    private static final Vec3 LIT_NORMAL = new Vec3(0,.64,.768);
    private static final float PAD = .5f / 256;
    private record Vertex(float x, float y, float z, float u, float v, int argb, int light,
                          float nx, float ny, float nz) {
        void emit(VertexConsumer out, PoseStack.Pose pose, int levelLight) {
            out.addVertex(pose.pose(), x,y,z).setColor(argb).setUv(u,v)
                    .setOverlay(OverlayTexture.NO_OVERLAY).setLight(light == 0 ? levelLight : light)
                    .setNormal(pose,nx,ny,nz);
        }
    }

    private final List<Vertex> model;
    private final PoseStack.Pose pose;
    private final int light;
    private VertexConsumer out;
    GateMesh() { model = new ArrayList<>(); pose = null; light = 0; }
    GateMesh(PoseStack.Pose pose, int light) { model = null; this.pose = pose; this.light = light; }
    void use(VertexConsumer consumer) { out = consumer; }
    void draw(GateMesh mesh) {
        for (Vertex v : mesh.model) v.emit(out, pose, light);
    }

    static int tint(int rgb, double alpha) {
        return (rgb & 0xffffff) | ((int)(clamp(alpha,0,1)*255+.5) << 24);
    }
    static int shade(int rgb, double amount) {
        return ((int)min(255, ((rgb>>16)&255)*amount) << 16)
                | ((int)min(255, ((rgb>>8)&255)*amount) << 8) | (int)min(255,(rgb&255)*amount);
    }
    static int blend(int a, int b, double t) {
        t = clamp(t,0,1);
        int color = 0;
        for (int i=0;i<24;i+=8)
            color |= (int)rint(((a>>i)&255)*(1-t) + ((b>>i)&255)*t) << i;
        return color;
    }
    static Vec3 p(double x, double y, double z) { return new Vec3(x,y,z); }

    private void vertex(Vec3 point, double u, double v, int argb, int lit, Vec3 n) {
        if (model != null) {
            model.add(new Vertex((float)point.x,(float)point.y,(float)point.z,(float)u,(float)v,argb,lit,
                    (float)n.x,(float)n.y,(float)n.z));
            return;
        }
        // Streaming waves write straight into the current buffer, never rebuild the static vertex list.
        out.addVertex(pose.pose(),(float)point.x,(float)point.y,(float)point.z)
                .setColor(argb).setUv((float)u,(float)v).setOverlay(OverlayTexture.NO_OVERLAY)
                .setLight(lit==0?light:lit).setNormal(pose,(float)n.x,(float)n.y,(float)n.z);
    }

    /** Continuous UV across a strip. The current and spray materials are periodic on U. */
    void strip(Vec3 a, Vec3 b, Vec3 c, Vec3 d, double u, double v, double u1, double v1,
               int near, int far) {
        Vec3 n = LIT_NORMAL;
        vertex(a,u,v,near,FULL,n);
        vertex(b,u1,v,near,FULL,n);
        vertex(c,u1,v1,far,FULL,n);
        vertex(d,u,v1,far,FULL,n);
    }

    void fade(Vec3 a, Vec3 b, Vec3 c, Vec3 d, int near, int far) {
        double u = (WHITE%4+.5)*.25, v = (WHITE/4+.5)*.25;
        strip(a,b,c,d,u,v,u,v,near,far);
    }

    void face(int tile, Vec3 a, Vec3 b, Vec3 c, Vec3 d, int color, int lit) {
        double u = (tile%4)*.25+PAD, v = (tile/4)*.25+PAD, edge = .25-2*PAD;
        Vec3 n = lit == FULL ? LIT_NORMAL : b.subtract(a).cross(d.subtract(a)).normalize();
        if (n.z < 0) n = n.scale(-1);
        vertex(a,u,v,color,lit,n);
        vertex(b,u+edge,v,color,lit,n);
        vertex(c,u+edge,v+edge,color,lit,n);
        vertex(d,u,v+edge,color,lit,n);
    }

    void panel(int tile, Vec3 a, Vec3 b, Vec3 c, Vec3 d, double strength) {
        face(tile,a,b,c,d,0xff000000|shade(0xffffff,strength),0);
    }

    void box(int tile, double x,double y,double z, double w,double h,double depth,double gain) {
        double l=x-w*.5,r=x+w*.5,t=y+h,b=y,f=z+depth;
        Vec3 a=p(l,t,f), u=p(r,t,f), v=p(r,b,f), d=p(l,b,f);
        Vec3 e=p(l,t,z), g=p(r,t,z), k=p(r,b,z), j=p(l,b,z);
        panel(tile,a,u,v,d,gain);
        panel(tile,e,g,u,a,gain*1.14);
        panel(tile,d,v,k,j,gain*.46);
        panel(tile,e,a,d,j,gain*.8);
        panel(tile,u,g,k,v,gain*.74);
    }

    /** A cut gem with four individually shaded facets. */
    void gem(double x,double y,double z,double w,double h,double depth,int rgb) {
        Vec3[] corners = {p(x,y+h,z),p(x+w,y,z),p(x,y-h,z),p(x-w,y,z)};
        Vec3 tip = p(x,y,z+depth);
        for (int i=0;i<4;i++) {
            double k = i==0 ? .98 : i==1 ? .54 : i==2 ? .72 : 1.24;
            face(WHITE,corners[i],corners[(i+1)%4],tip,tip,0xff000000|shade(rgb,k),FULL);
        }
    }

    void sprite(int tile, double x, double y, double z, double rx, double ry,
                double angle, int rgb, double alpha) {
        double u=rx*cos(angle),v=rx*sin(angle),a=-ry*sin(angle),b=ry*cos(angle);
        face(tile,p(x-u+a,y-v+b,z),p(x+u+a,y+v+b,z),p(x+u-a,y+v-b,z),p(x-u-a,y-v-b,z),
                tint(rgb,alpha),FULL);
    }
}
