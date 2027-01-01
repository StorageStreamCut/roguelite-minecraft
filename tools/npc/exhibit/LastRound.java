package dev.lastcitadel.exhibit;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;

/** D-R03 shot sheet. Static blocking on B's copy of Copper Star, no AI or dialogue dispatch. */
final class LastRound {
    static final int HZ = 96, COUNT = 14 * HZ;
    static final String[] ROLES = {"guest", "innkeeper", "watchman"};
    static final String SCENE = "lastcitadel:npc/copper_star/";
    record Actor(String key, double x, double z, float facing, Household.Pose pose) {}
    private final Map<String, JsonObject> models;
    private final Household library;

    LastRound(Map<String, JsonObject> models) throws java.io.IOException {
        library = new Household();
        this.models = models;
    }

    private static float ramp(double t, double a, double b) {
        double u = Math.clamp((t-a)/(b-a),0,1);
        return (float)(u*u*(3-2*u));
    }

    private void cue(Household.Pose p, String id, double t, double start, double end, double fade) {
        if (t >= start && t <= end)
            library.layer(p,id,t-start,ramp(t,start,start+fade)*(1-ramp(t,end-fade,end)));
    }

    // A compact editable timing reference for Blender. Same takes and poses as the client.
    void saveKeys(Path path) throws IOException {
        var json = new Gson();
        try (var writer = Files.newBufferedWriter(path)) {
            for (int i=0; i<COUNT; i+=HZ/24) {
                for (int role=0; role<ROLES.length; role++) {
                    var a = actor(role,i);
                    var row = new JsonObject();
                    row.addProperty("frame",1+i*24/HZ);
                    row.addProperty("key",a.key);
                    row.addProperty("x",a.x);
                    row.addProperty("depth",a.z);
                    row.addProperty("yaw",a.facing);
                    row.addProperty("ratio",a.pose.hipRatio);
                    row.add("hidden",json.toJsonTree(a.pose.hidden));
                    var channels = new JsonObject();
                    a.pose.channels.forEach((k,v) -> channels.add(k,Household.vector(v)));
                    row.add("channels",channels);
                    writer.write(row.toString());
                    writer.newLine();
                }
            }
        }
    }

    static double fieldOfView(int frame) {
        return 49-16*ramp((double)frame/HZ,.18,2.82);
    }

    Actor actor(int index, int frame) {
        final double t = (double)frame / HZ;
        String key = library.cast.get(SCENE + ROLES[index]);
        var p = library.start(models.get(key), t + index*1.29);
        double x, z;
        float heading;
        if (index == 2) {
            // B owns world displacement. Preview consumes the authored travel exactly once.
            double gait = t;
            double unit = p.scale*p.hipRatio/16;
            double advance = 0;
            heading = -90;
            if (gait < .9) {
                library.layer(p,"walk",Math.max(0,gait),1);
                advance = -p.at("travel").z;
            } else if (gait < 1.55) {
                library.layer(p,"stop",gait-.9,1-ramp(gait,1.39,1.55));
                // Fading out the stance must not rewind the path. Travel reaches its end at .45.
                advance = gait >= 1.35 ? 21.5 : 17.2-p.at("travel").z;
            } else {
                advance = 21.5;
                if (gait < 2.55) {
                    library.layer(p,"turn",gait-1.55,ramp(gait,1.55,1.64)*(1-ramp(gait,2.40,2.55)));
                    heading += gait >= 2.4 ? 52 : p.at("heading").y;
                } else heading += 52;
            }
            x = 1.41+(21.5-advance)*unit;
            z = .48;
            cue(p,"greet",t,2.52,4.17,.16);
            cue(p,"listen",t,5.08,8.08,.22);
            cue(p,"talk",t,9.51,12.51,.25);
            p.at("head").y += 15*ramp(t,2.36,2.87)+6*ramp(t,7.3,8.1);
        } else if (index == 0) {
            // Real seat at (-3.5, 81 + 11.58/16, 31.5), 30 degrees towards the bar.
            x = -1.30; z = .045; heading = 30;
            library.layer(p,"mug_hold",t,1);
            if (t >= 3.55 && t < 5.05) library.layer(p,"sit_down",t-3.55,ramp(t,3.55,3.72));
            if (t >= 5.05 && t < 11.54) library.layer(p,"seated",t-5.05,1);
            if (t >= 11.54 && t < 13.04) library.layer(p,"stand_up",t-11.54,1-ramp(t,12.87,13.04));
            cue(p,"listen",t,.32,3.32,.19);
            cue(p,"listen",t,9.41,11.50,.19);
            float focus = 1-ramp(t,6.32,7.20)+ramp(t,8.53,9.30);
            p.at("head").y -= (13+10*ramp(t,1.8,2.6))*focus;
            cue(p,"mug_sip",t,6.37,9.32,.12);
        } else {
            x = -.04; z = .04;
            heading = -17+36*ramp(t,1,2.62)-39*ramp(t,4.48,5.28)+40*ramp(t,7.01,8.24);
            library.layer(p,"mug_hold",t,1);
            cue(p,"listen",t,0,2.30,.2);
            cue(p,"mug_toast",t,3.33,5.28,.12);
            cue(p,"talk",t,5.06,8.06,.22);
            cue(p,"listen",t,9.53,12.53,.2);
            p.at("head").y += 17-37*ramp(t,.82,2.12)+34*ramp(t,4.23,4.88)-36*ramp(t,6.76,7.69);
        }
        p.steadyMug();
        return new Actor(key,x,z,heading,p);
    }
}
