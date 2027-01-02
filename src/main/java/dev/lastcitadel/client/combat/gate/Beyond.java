package dev.lastcitadel.client.combat.gate;

import net.minecraft.world.phys.Vec3;

import static dev.lastcitadel.client.combat.gate.GateMesh.*;
import static dev.lastcitadel.gameplay.TideGate.*;
import static java.lang.Math.*;

/** Forced perspective inside the recess: tide, broken causeway and the far eclipse are separate meshes. */
final class Beyond {
    private static double width(double h) {
        return RX * sqrt(max(0,1-pow((h-CENTRE)/RY,2)));
    }

    private static void pillar(GateMesh g,double x,double base,double z,double h,double w) {
        g.box(ONYX,x,base,z,w,h,.064,1);
        g.box(SHALE,x,base,z+.064,w*.46,h,.016,.9);
        g.box(STEEL,x,base+h*.70,z-.01,w*1.38,h*.052,.095,.85);
        g.box(VERDIGRIS,x,base+h*.775,z-.01,w*1.2,h*.042,.095,.84);
        g.face(WHITE,p(x,base+h*1.29,z),p(x+w*.5,base+h,z+.062),
                p(x-w*.5,base+h,z+.062),p(x,base+h*1.29,z),0xff19233e,FULL);
        g.gem(x,base+h*.56,z+.084,w*.14,h*.094,.018,0x9cfff6);
        g.face(WHITE,p(x-w*.27,base+h*.835,z+.082),p(x+w*.27,base+h*.835,z+.082),
                p(x+w*.27,base+h*.795,z+.082),p(x-w*.27,base+h*.795,z+.082),0xff8adcdc,FULL);
    }

    private static void shoals(GateMesh g) {
        // Each receding rank has a different silhouette. Sink the bases under the tide.
        for(int j=0;j<2;j++) {
            double z=-.767+j*.063;
            Vec3 last=null;
            for(int i=0;i<=83;i++) {
                double x=(i/83.-.5)*4.22;
                double n=sin(5*x+j*2)+.55*sin(11*x+j*8)+.39*cos(17*x)-.18*cos(i*4);
                double y=2.255+.17*abs(x)+(.2+.12*n)*(abs(x)*.68)-j*.12;
                Vec3 top=p(x,y,z);
                int rgb=j==0?0xff416488:0xff142e49;
                if(last!=null)g.fade(p(last.x,2,z),p(x,2,z),top,last,0xff55809a,rgb);
                last=top;
            }
        }
    }

    static GateMesh bake() {
        var g = new GateMesh();
        shoals(g);
        // Distant foreshortened spires stand behind the steps but in front of the current.
        for(int s : new int[]{-1,1}) {
            pillar(g,1.08*s,1.42,-.33,1.27+s*.08,.182);
            pillar(g,.752*s,1.78,-.468,.87,.146);
            pillar(g,.454*s,1.98,-.527,.58,.092);
            pillar(g,.32*s,2.13,-.576,.39,.066);
        }
        // A series of separate risers with wet caps and bronze edging, widening towards the player.
        for(int j=0;j<15;j++){
            double t = (double)j/15,u=(j+1.)/15;
            double near = pow(1-t,1.43),far=pow(1-u,1.43);
            double y=2.24*(1-near)+.029, next=2.24*(1-far);
            double z=-.568+1.12*near,back=-.568+1.12*far;
            double w=.18+.86*near, v=.18+.86*far;
            g.panel(SHALE,p(-v,next,back),p(v,next,back),p(w,y+.07*near,z),p(-w,y+.07*near,z),.94);
            g.panel(ONYX,p(-w,y+.07*near,z),p(w,y+.07*near,z),p(w,y-.031,z),p(-w,y-.031,z),.95);
            for (int s : new int[]{-1,1}) {
                g.panel(VERDIGRIS,p(v*s,next+.016,back),p(v*.91*s,next+.016,back),
                        p(w*.91*s,y+.07*near+.014,z),p(w*s,y+.07*near+.014,z),1);
                g.face(WHITE,p(v*.94*s,next+.027,back),p(v*.91*s,next+.027,back),
                        p(w*.91*s,y+.07*near+.023,z),p(w*.94*s,y+.07*near+.023,z),0xff84e3e1,FULL);
            }
        }
        return g;
    }

    static void water(GateMesh g,double t) {
        // A low horizon in the opening. The surface never extends outside the arch.
        for(int i=0;i<32;i++) {
            double q=i/32.,u=(i+1.)/32;
            double y=.02+q*2.235,h=.02+u*2.235;
            double w=width(y),v=width(h);
            double z=.27-.92*q,b=.27-.92*u;
            int lo=blend(0x062335,0x6bb2cd,q*q*q),hi=blend(0x062335,0x6bb2cd,u*u*u);
            g.strip(p(-w,y,z),p(w,y,z),p(v,h,b),p(-v,h,b),.3*sin(q*38+t*.7),q*2+t*.044,
                    2+.3*sin(q*38+t*.7),u*2+t*.044,tint(lo,1),tint(hi,1));
        }
    }

    static void flecks(GateMesh g,double t) {
        // A low moving bank of sea mist and transient reflections at the vanishing point.
        for(int i=-5;i<=5;i++) {
            double x=.31*i+.09*sin(i+t*.45);
            double y=2.27+.055*cos(i*2.39+t*.66);
            double h=.25+.125*sin(i+1.24*t);
            g.sprite(MIST,x,y,-.61,.80,h,0,0x92e4fc,.30);
        }
        g.sprite(MIST,0,2.32,-.605,.76,.76,0,0x9ec9ff,.54);
        g.sprite(MIST,0,2.305,-.601,.52,.24,0,0xe6fffb,.81);
        for(int s:new int[]{-1,1}) {
            for(int i=0;i<4;i++) {
                double z=-.22-.095*i;
                double x=s*(i==0?1.08:i==1?.752:i==2?.454:.32);
                double y=i==0?1.42+.56*(1.27+s*.08):i==1?2.267:2.31;
                g.sprite(MIST,x,y,z,.22-.04*i,.27-.044*i,0,0x5cf2ff,.48+.19*sin(i-t*1.14));
            }
        }
        for(int j=0;j<126;j++){
            double a= j*3.811, q=.51+.48*sin(j*77.47);
            double y=.03+q*2.2, w=width(y);
            double x=sin(a)*w*.96+.041*sin(t*.71+a);
            double fade=.5+.5*sin(a*117+t*1.56);
            double z=.31-.92*q;
            if(q>.63 && abs(x)<.68) {
                g.sprite(MIST,x,y,z,.098+.12*fade,.036+.024*fade,0,0xb7fbf7,.22+.38*fade);
            }
            g.sprite(WHITE,x,y,z,.022+.128*q*fade,.005+.009*fade,.03*sin(a+t),
                    j%4==0?0xc1f7e9:0x4398b7,.14+.46*fade);
        }
    }
}
