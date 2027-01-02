package dev.lastcitadel.client.combat.gate;

import net.minecraft.world.phys.Vec3;

import static dev.lastcitadel.client.combat.gate.GateMesh.*;
import static dev.lastcitadel.gameplay.TideGate.*;
import static java.lang.Math.*;

/** The throat is nested geometry in world space. Texture flow and geometric deformation have different clocks. */
final class Undertow {
    private static final double TAU = 2*PI;
    private static final int SLICES = 80;
    private static final double[][] PROFILE = {
            {0,-.887,0x070c21},{.21,-.866,0x102045},{.43,-.815,0x1e3964},
            {.56,-.752,0x274876},{.64,-.699,0x183060},{.72,-.586,0x2d5891},
            {.76,-.464,0x305585},{.805,-.342,0x216794},{.848,-.196,0x278dac},
            {.893,-.045,0x225d93},{.932,.094,0x3797c2},{.971,.235,0x78dedc},{1.015,.344,0x9addd9}
    };

    static void sky(GateMesh g, double t) {
        Vec3[] last=new Vec3[SLICES+1], next=new Vec3[SLICES+1];
        for(int k=0;k<PROFILE.length;k++){
            double r=PROFILE[k][0], depth=PROFILE[k][1];
            for (int j=0;j<=SLICES;j++) {
                double a=TAU*j/SLICES;
                double n=sin(3*a+5*r-t*.78)+.6*sin(8*a-8*r+t*1.1)+.26*sin(17*a+4*r+t);
                double bend=.029*n*sin(PI*r);
                double x=(r+bend)*RX*sin(a);
                double y=max(.009,CENTRE+(r+bend)*RY*cos(a));
                next[j]=p(x,y,depth+.059*n*r*(1-r));
                if (k==0 || j==0) continue;
                double prev=PROFILE[k-1][0];
                double u=3.*(j-1)/SLICES-.059*t;
                double v=t*.085;
                int a1=(int)PROFILE[k-1][2], b1=(int)PROFILE[k][2];
                double light=.87+.1*sin(a*3+9*r-.83*t)+.06*sin(a*6+t);
                g.strip(last[j-1],last[j],next[j],next[j-1],u,prev*2.3+v,u+3./SLICES,r*2.3+v,
                        tint(shade(a1,light),1),tint(shade(b1,light),1));
            }
            Vec3[] swap=last;last=next;next=swap;
        }
    }

    private static Vec3 wave(double a, double q, int j, double t, double w) {
        double shift = .064*sin(2*a-t*.92+j)+.024*sin(7*a+j*5+t*1.09)+.009*cos(16*a-t*1.43);
        double r=.99-.235*q+shift+w;
        double z=.408-.762*q+.096*cos(3*a-t*.61+j*.82)+w*.7;
        return p(r*RX*sin(a),max(.018,CENTRE+r*RY*cos(a)),z);
    }

    static void streams(GateMesh g,double t,double attention) {
        // Tapered bands of foam descend into the well. Only their roots touch the frame.
        for(int j=0;j<11;j++) {
            double dir = j%3==0?-1:1;
            double start=j*2.4+t*dir*(.27+.021*(j%4));
            double arc=dir*(2.14+.62*(j%5));
            int rgb = switch(j%4){case 0->0xa6efff;case 1->0x5df4de;case 2->0x779efa;default->0xf1fffa;};
            double band = j%2==0?.136:.073;
            double u=t*-.41+j*.66;
            Vec3 a=null,b=null;
            for(int i=0;i<=52;i++) {
                double q=i/52., theta=start+arc*q;
                double width=band*(.21+.79*sin(q*PI));
                Vec3 c=wave(theta,q,j,t,width), d=wave(theta,q,j,t,-width);
                if (i!=0){
                    double gain=(.66+.23*attention)*pow(sin(q*PI),.64);
                    int color=tint(rgb,gain);
                    g.strip(a,c,d,b,u+(i-1)/52.,0,u+q,1,color,color);
                }
                a=c;b=d;
            }
        }
    }

    private static Vec3 arc(double a, double r, double z, double twist) {
        return p(sin(a)*(RX*r+twist),max(.018,CENTRE+cos(a)*(RY*r+twist)),z);
    }

    static void lip(GateMesh g,double t,double focus) {
        for(int j=0;j<9;j++){
            int length=j==0?100:24+(j*17)%65;
            double start=j==0?0:j*2.399+t*(j%2==0?.29:-.53);
            int rgb=j%3==0?0xc8ffff:j%3==1?0x4eedeb:0x86b9ff;
            Vec3 u=null,v=null;
            for(int k=0;k<=length;k++){
                double a=start+k*TAU/100, q=(double)k/length;
                double r=j==0?.988:.976-.014*j+.068*sin(2*a+j*1.41+t*.68)+.016*sin(8*a+t*.77);
                double z=j==0?.418:.33-(1-r)*1.84+.098*cos(3*a+j-t*1.17);
                double w=(j==0?.023:.012*sin(PI*q))*(1+.33*focus);
                Vec3 c=arc(a,r,z,w),d=arc(a,r,z,-w);
                if(k>0)g.face(WHITE,u,c,d,v,tint(rgb,j==0?.96:.63*sin(PI*q)),FULL);
                u=c;v=d;
            }
        }
    }

    private static double moonX(double t) { return .07*sin(t*.37); }
    private static double moonY(double t) { return 3.48+.06*sin(.76*t); }

    // Write the umbra to depth first. Sorting a translucent fan against the two rear halos
    // produces an angle-dependent wedge of light in the disk.
    static void umbra(GateMesh g,double t) {
        double x=moonX(t), y=moonY(t);
        Vec3 centre=p(x,y,-.644);
        for(int i=0;i<80;i++) {
            double a=TAU*i/80,b=TAU*(i+1)/80;
            Vec3 u=p(x+sin(a)*.481,y+cos(a)*.481,-.676);
            Vec3 v=p(x+sin(b)*.481,y+cos(b)*.481,-.676);
            g.fade(centre,centre,u,v,0xff040a17,0xff101931);
        }
    }

    private static Vec3 corona(double t,double a) {
        double r=.522+.011*sin(7*a+t*1.7)+.018*sin(3*a-t*1.46)+.009*sin(18*a-t*2.7);
        return p(moonX(t)+sin(a)*r,moonY(t)+cos(a)*r,-.7);
    }

    static void eclipse(GateMesh g,double t) {
        double x=moonX(t),y=moonY(t);
        // A coloured falloff in vertices avoids the >10% texture-alpha cut-off on emissive layers.
        for(int i=0;i<48;i++) {
            double a=TAU*i/48, b=TAU*(i+1)/48;
            Vec3 l=p(x+.46*sin(a),y+.46*cos(a),-.713);
            Vec3 h=p(x+.46*sin(b),y+.46*cos(b),-.713);
            Vec3 u=p(x+.73*sin(a),y+.73*cos(a),-.716);
            Vec3 v=p(x+.73*sin(b),y+.73*cos(b),-.716);
            g.fade(l,h,v,u,0xa5fbd2b9,0x4863a2eb);
            g.fade(u,v,p(x+1.29*sin(b),y+1.29*cos(b),-.718),
                    p(x+1.29*sin(a),y+1.29*cos(a),-.718),0x4863a2eb,0x003669bb);
        }
        double gleam=-.84+.37*sin(t*.56);
        for(int i=0;i<80;i++){
            double a=TAU*i/80, b=TAU*(i+1)/80;
            double glow=.77+.23*cos(a-gleam);
            Vec3 u=corona(t,a),v=corona(t,b);
            g.face(WHITE,p(x+sin(a)*.465,y+cos(a)*.465,-.699),
                    p(x+sin(b)*.465,y+cos(b)*.465,-.699),v,u,tint(0xffefd6,glow),FULL);
            double c=(a+b)*.5;
            double r=.57+.123*pow(.5+.5*cos(c*19+t*1.10),4)+.04*sin(c*5-t*1.91);
            Vec3 tip=p(x+sin(c+.034)*r,y+cos(c+.034)*r,-.714);
            g.fade(u,v,tip,tip,tint(0xffebce,.37*glow),tint(0xffe6c6,0));
        }
        double x1=x+sin(gleam)*.504,y1=y+cos(gleam)*.504;
        g.sprite(STAR,x1,y1,-.632,.256,.329,0,0xfff9e5,.99);
        g.sprite(MIST,x1,y1,-.633,.36,.33,0,0xffcd95,.77);
    }

    static void motes(GateMesh g,double t,double focus) {
        for(int i=0;i<172;i++){
            double q=t*(.117+.011*(i%9))+i*.61803398875;
            q-=floor(q);
            double a=2.39996*i+q*1.92+t*.226;
            double r=1-.33*q+.036*sin(i+q*11);
            double x=RX*r*sin(a), y=CENTRE+RY*r*cos(a);
            if(y<.09)continue;
            double z=.81-1.11*q+.21*cos(i+q*5);
            double w=(.018+.007*(i%6))*sin(PI*q);
            int rgb=i%5==1?0xffdec0:i%3==0?0x73fcff:0xe6ffff;
            g.sprite(i%9==0?STAR:CHIP,x,y,z,w,w*(i%9==0?2.45:1.55),-a+1.22,rgb,.84+.15*focus);
            // A few streaks turn into the throat instead of crossing the player's sight line.
            if(i%6==0) {
                double d=.035+.076*sin(PI*q);
                Vec3 end=p(RX*(r+.019)*sin(a-d),CENTRE+RY*(r+.019)*cos(a-d),z+.066);
                if(end.y>0)g.fade(p(x+w*.33*sin(a),y+w*.33*cos(a),z),
                        p(x-w*.33*sin(a),y-w*.33*cos(a),z),end,end,tint(rgb,.72),tint(rgb,0));
            }
            if(i%4==0)g.sprite(MIST,x,y,z-.012,w*4.4,w*4.4,0,rgb,.34);
        }
        for(int i=0;i<74;i++){
            double x=1.86*sin(i*2341.74+.032*t), y=3.53+1.94*cos(i*83.63+.046*t);
            if(x*x+pow(y-3.52,2)<.38 || x*x+pow((y-CENTRE)*.76,2)>3.05 || y<2.32)continue;
            double s=.013+.012*cos(i*2.84+t*1.76);
            g.sprite(CHIP,x,y,-.67,s,s*1.3,0,0xd4f2ff,.93);
        }
        for(int s : new int[]{-1,1}){
            double h=.61+.10*sin(.97*t)+.18*focus;
            g.sprite(MIST,2.99*s,CENTRE,1.285,.43,.62,0,0x4ae8fc,h);
            g.sprite(STAR,2.99*s,CENTRE,1.29,.34,.58,0,0xdbfeff,h);
        }
        // Reflected glow along the sill, confined to the floor in front of the field.
        g.face(MIST,p(-2.01,.012,-.24),p(2.01,.012,-.24),p(2.01,.012,2.51),p(-2.01,.012,2.51),
                tint(0x3ce7fb,.29+.05*sin(1.63*t)+.08*focus),FULL);
    }
}
