package dev.lastcitadel.client.combat.gate;

import net.minecraft.world.phys.Vec3;

import static dev.lastcitadel.client.combat.gate.GateMesh.*;
import static dev.lastcitadel.gameplay.TideGate.*;
import static java.lang.Math.*;

/** The rim is built once. Cross-section runs from the stone rebate to the raised copper lip. */
final class Astrolabe {
    private static final double STEP = PI / 12;
    private static final double START = -10*STEP;
    private static final int RUNES = 20;

    static Vec3 rim(double a, double offset, double z) {
        return p((RX+offset)*sin(a),max(.01,CENTRE+(RY+offset)*cos(a)),z);
    }

    private static void sweep(GateMesh g,int tile,double a,double b,double r,double s,
                              double near,double far,double shade) {
        int count = max(1,(int)ceil((b-a)*24/PI));
        for (int j=0;j<count;j++) {
            double u = a + (b-a)*j/count, v = a + (b-a)*(j+1)/count;
            g.panel(tile,rim(u,r,near),rim(v,r,near),rim(v,s,far),rim(u,s,far),shade);
        }
    }

    private static void moulding(GateMesh g,int material,double outer,double inner,double z,double back) {
        sweep(g,material,START,-START,outer,outer,back,z,.59);
        sweep(g,material,START,-START,outer,inner,z,z,1);
        sweep(g,material,START,-START,inner,inner,z,back,.65);
    }

    /** A pair of moving reflections runs up the two bronze rails and picks out each inlay. */
    static void glints(GateMesh g,double t,double focus) {
        double sweep=(t*.48)%(PI*1.07);
        if(sweep>=2.37)return;
        double gain=sin(sweep*PI/2.37);
        for(int s:new int[]{-1,1}) {
            double a=s*(2.37-sweep);
            for(int i=0;i<9;i++){
                double mid=s*(i+.5)*STEP;
                double amount=max(0,1-abs(a-mid)*2.1)*gain*(.61+.28*focus);
                if(amount<.015)continue;
                Vec3 sun=rim(mid,.432,.625);
                g.sprite(MIST,sun.x,sun.y,sun.z,.42,.46,mid,0x5af7ee,.62*amount);
                int mark=s==1?10+i:9-i;
                double z=.506+(mark%2)*.034;
                g.face(8+(mark%4),rim(mid-.053,.592,z),rim(mid+.053,.592,z),
                        rim(mid+.053,.278,z),rim(mid-.053,.278,z),tint(0xeeffff,amount),FULL);
            }
            Vec3 head=rim(a,.182,.64);
            g.sprite(STAR,head.x,head.y,head.z,.105,.17,-a,0xfff8d7,gain);
            g.sprite(MIST,head.x,head.y,head.z,.26,.29,-a,0x90eeff,gain*.81);
            for(int i=0;i<18;i++) {
                double f=i/18.,u=a+s*i*.026,v=u+s*.026;
                if(abs(v)>2.47)break;
                g.face(WHITE,rim(u,.207,.623),rim(v,.207,.623),rim(v,.162,.623),
                        rim(u,.162,.623),tint(0xe4fdf5,gain*(1-f)*.94),FULL);
            }
        }
    }

    static GateMesh bake() {
        var g = new GateMesh();
        // Lining and broken stepped jambs conceal the sides of the old recess, not the rear window.
        for(int s : new int[]{-1,1}) {
            for(int y=0;y<7;y++) {
                g.box(SHALE,3.38*s,y,-.934,.24,.99,1.08,.82);
                g.box(VERDIGRIS,3.35*s,y+.04,.14,.12,.92,.16,.9);
                g.box(COPPER,3.35*s,y+.92,.12,.24,.09,.24,.91);
            }
            for(int j=0;j<4;j++) {
                g.box(SHALE,s*(2.03+j*.37),0,-.92,.4,.55+j*.44,1.25,1);
                g.box(COPPER,s*(2.03+j*.37),.50+j*.44,.2,.39,.066,.24,1);
            }
        }
        g.box(SHALE,0,6.79,-.935,6.98,.20,1.03,1);
        g.box(COPPER,0,6.77,-.32,6.97,.055,.59,1);
        // Thick voussoirs with independent chamfers, bronze rails and a dark channel for the tide marks.
        sweep(g,ONYX,START,-START,.84,-.04,.2,.2,1);
        for (int i=0;i<RUNES;i++) {
            double a=START+i*STEP+.0045,b=a+STEP-.009,mid=(a+b)*.5;
            double z=.48 + (i%2)*.034;
            sweep(g,SHALE,a,b,.85,.85,-.86,z-.08,.8);
            sweep(g,STEEL,a,b,.85,.755,z-.08,z,.87);
            sweep(g,SHALE,a,b,.755,.14,z,z,1);
            sweep(g,STEEL,a,b,.14,.025,z,z-.11,.8);
            sweep(g,ONYX,a,b,.025,.025,z-.11,-.89,.8);
            sweep(g,VERDIGRIS,a+.009,b-.009,.63,.24,z+.005,z+.005,.74);
            for(double angle : new double[]{a+.023,b-.023}) {
                sweep(g,COPPER,angle-.007,angle+.007,.69,.21,z+.014,z+.038,1);
                Vec3 p = rim(angle,.44,z+.045);
                g.gem(p.x,p.y,p.z,.033,.036,.035,0xb98551);
            }
            if(abs(mid)<2.36) {
                double d=.053, m=.435;
                g.face(8+(i%4),rim(mid-d,m+.157,z+.023),rim(mid+d,m+.157,z+.023),
                        rim(mid+d,m-.157,z+.023),rim(mid-d,m-.157,z+.023),0xff8adcd7,FULL);
            }
        }
        moulding(g,COPPER,.75,.66,.57,.45);
        moulding(g,EDGE,.72,.69,.585,.568);
        moulding(g,COPPER,.224,.128,.595,.43);
        moulding(g,EDGE,.205,.168,.612,.58);
        moulding(g,VERDIGRIS,.101,.058,.54,.39);
        // Raised hour markers, two finned counterweights and a crescent at the zenith.
        for(int i=-8;i<=8;i++) {
            double a=i*STEP;
            if(i%6==0)continue;
            double d=.024;
            g.face(WHITE,rim(a,.86,.61),rim(a+d,.58,.67),rim(a,.34,.64),rim(a-d,.58,.67),
                    0xffc38352,FULL);
            g.face(WHITE,rim(a,.79,.63),rim(a+d*.62,.58,.69),rim(a,.44,.67),rim(a-d*.62,.58,.69),
                    0xff3e545d,FULL);
        }
        for(int s : new int[]{-1,1}) {
            double x=2.99*s;
            for(int j=-1;j<=1;j++){
                double y=CENTRE+j*.5;
                g.box(ONYX,x,y-.245,.48,.51,.49,.30,1);
                g.box(COPPER,x,y-.20,.73,.37,.398,.10,1);
            }
            g.gem(x,CENTRE,.85,.47,1.13,.14,0x775035);
            g.gem(x,CENTRE,.91,.382,.94,.13,0xe3aa70);
            g.gem(x,CENTRE,.98,.337,.84,.16,0x213749);
            g.gem(x,CENTRE,1.05,.223,.43,.12,0x348e9b);
            g.gem(x,CENTRE,1.15,.135,.29,.12,0xb2ffff);
            for(int j=-1;j<=1;j+=2) {
                g.gem(x,CENTRE+j*.582,1.02,.051,.098,.064,0x7bc7c3);
            }
            g.box(ONYX,1.93*s,0,.26,.88,.37,.50,1);
            g.box(COPPER,1.93*s,.34,.28,.84,.07,.45,1);
            g.box(VERDIGRIS,1.93*s,.41,.32,.71,.12,.35,1);
        }
        g.gem(0,6.326,.62,.48,.66,.21,0xc48554);
        g.gem(0,6.326,.72,.385,.56,.20,0x283746);
        for(int i=0;i<38;i++) {
            double a=PI*.30+i*PI*1.40/38,b=a+PI*1.40/38;
            double h=.105*sin(PI*i/38), k=.105*sin(PI*(i+1)/38);
            g.face(WHITE,p(.241*sin(a),6.37+.24*cos(a),.95),p(.241*sin(b),6.37+.24*cos(b),.95),
                    p((.241-k)*sin(b),6.37+(.24-k)*cos(b),.95),p((.241-h)*sin(a),6.37+(.24-h)*cos(a),.95),
                    0xffc5faf3,FULL);
        }
        g.gem(0,6.43,.95,.056,.125,.065,0xb1ffff);
        return g;
    }
}
