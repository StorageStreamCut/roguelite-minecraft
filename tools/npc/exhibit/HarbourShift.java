package dev.lastcitadel.exhibit;

import com.google.gson.*;
import java.io.IOException;
import java.util.*;
import org.joml.Vector3f;
import dev.lastcitadel.exhibit.HarbourView.Shot;

/** Offline blocking on the Creative copy of B-R01. The frame number belongs to the camera. */
final class HarbourShift {
    static final int HZ = 96;
    static final int[] CUT = {0, 720, 1128, 1488, 1992, 2544};
    static final Shot[] SHOTS = {
        new Shot("pier_hoist", 53.08,80.21,-10.65, -8,13,49,0,-1,0),
        new Shot("cutter_berth", 53.37,80.59,-9.78, 32,17,35,0,-1,0),
        new Shot("pier_stair", 37.43,80.10,-11.75, 0,10,37,0,-1,0),
        new Shot("east_market", 41,83.17,-26.90, -90,9,34,0,-1,0),
        new Shot("tea_pavilion", 37.03,83.07,-20.75, -76,9,38,0,-1,0)
    };
    static double fieldOfView(int view, int sample) {
        double u = (sample-CUT[view])/(double)(CUT[view+1]-CUT[view]);
        return SHOTS[view].fov() - switch (view) {
            case 3 -> 5 * smooth(u);
            case 4 -> 5 * smooth(u);
            default -> 0;
        };
    }
    private static double smooth(double u) {
        u = Math.clamp(u,0,1);
        return u*u*(3-2*u);
    }

    private static final String PREFIX = "lastcitadel:npc/motion/";
    private final Map<String,JsonObject> models;
    private final Household base;
    private final JsonObject clips;
    private final int rate;
    final HarbourGoods goods;

    HarbourShift(Map<String,JsonObject> models) throws IOException {
        this.models = models;
        base = new Household();
        var catalog = Quay.read("lastcitadel:figures/npc/catalog.json");
        var motion = Quay.read("lastcitadel:figures/npc/motion/harbour.json");
        clips = motion.getAsJsonObject("clips");
        rate = motion.get("rate").getAsInt();
        if (motion.get("schema").getAsInt()!=1 || !motion.get("rig").equals(catalog.get("rig"))
                || !motion.get("sockets").equals(catalog.get("sockets")) || clips.size()!=9) {
            throw new IllegalStateException("Incompatible harbour clips");
        }
        var bindings = new HashMap<String,JsonElement>();
        for (var entry : catalog.getAsJsonArray("proposedBindings")) {
            var b = entry.getAsJsonObject();
            bindings.put(b.get("npcId").getAsString(),b.get("figureId"));
        }
        for (var entry : clips.entrySet()) {
            var clip = entry.getValue().getAsJsonObject();
            if (!clip.get("figureId").equals(bindings.get(clip.get("role").getAsString()))
                    || !models.containsKey(key(clip))) throw new IllegalStateException(entry.getKey());
        }
        goods = new HarbourGoods(Quay.read(catalog.get("library").getAsString()));
        System.out.println("D-R04: "+clips.size()+" clips at "+rate+" Hz, "+models.size()+" figures");
    }

    record Actor(String key, Household.Pose pose, double x, double y, double z, float facing) {}

    private static String key(JsonObject clip) {
        return clip.get("figureId").getAsString().substring("lastcitadel:npc/".length());
    }

    /** Local seconds only. No level, camera, entity or partner used by the sampler. */
    Household.Pose sample(String clipName, double seconds) {
        var clip = clips.getAsJsonObject(PREFIX+clipName);
        double length = clip.get("duration").getAsDouble();
        double t = Math.max(0,seconds);
        t = clip.get("loop").getAsBoolean() ? t%length : Math.min(t,length);
        var pose = base.start(models.get(key(clip)),t);
        for (var prop : clip.getAsJsonArray("show")) {
            if (!pose.hidden.remove(prop.getAsString())) throw new IllegalStateException("Missing grip "+prop);
        }
        double frame = t*rate;
        for (var channel : clip.getAsJsonObject("tracks").entrySet()) {
            var keys = channel.getValue().getAsJsonArray();
            int last = keys.size()-1;
            int lo = Math.min(last,(int)frame);
            var v = Household.read(keys.get(lo).getAsJsonArray());
            if (lo<last) v.lerp(Household.read(keys.get(lo+1).getAsJsonArray()),(float)(frame-lo));
            pose.channels.put(channel.getKey(),v);
        }
        return pose;
    }

    private Actor place(String name, Household.Pose p, double x, double y, double z, float yaw) {
        var d = p.at("travel");
        double k = p.scale/16., r = Math.toRadians(yaw);
        return new Actor(key(clips.getAsJsonObject(PREFIX+name)),p,
                x+k*(Math.cos(r)*d.x-Math.sin(r)*d.z),y+k*d.y,
                z-k*(Math.sin(r)*d.x+Math.cos(r)*d.z),yaw-p.at("heading").y);
    }

    private Actor cargo(double age) {
        String name = age<2.2 ? "cargo_lift" : age<5 ? "cargo_carry" : "cargo_lower";
        var pose = sample(name, age<2.2 ? age : age<5 ? age-2.2 : age-5);
        if (age>=5) pose.at("travel").z -= 30.4f;
        if (age>7.4) {
            var origin = new Vector3f(pose.at("travel"));
            base.layer(pose,"idle",age+1.08,(float)smooth((age-7.4)/.55));
            pose.at("travel").set(origin);
        }
        return place(name,pose,55.50,80,-7.30,-90);
    }

    private Actor patrol(double age) {
        String name = "patrol_about";
        Household.Pose pose;
        if (age<.9 || age>=2.7) {
            boolean out = age>=2.7;
            double u = out ? age-2.7 : age;
            pose = base.start(models.get(key(clips.getAsJsonObject(PREFIX+name))),age+.7);
            base.layer(pose,"walk",u,1);
            // The approved walk repeats at .9 s. Integrate its stride past the wrap.
            pose.at("travel").z = (float)((out ? -17.2-5.43+17.2*u/.9 : -17.2*u/.9)*pose.hipRatio);
            pose.at("heading").y = out ? 180 : 0;
        } else {
            pose = sample(name,age-.9);
            pose.at("travel").z -= 17.2f*pose.hipRatio;
        }
        return place(name,pose,37.95,80,-7.65,-90);
    }

    // Before the offered object touches both hands the second performer has a
    // different lead-in. After release the now free hand can settle independently.
    private record Response(int startFrame, double lead, double on, double off, double lag) {
        double seconds(int frame) {
            double t = (frame-startFrame)/(double)HZ;
            return t + lead*(1-smooth(t/on)) - lag*smooth((t-off)/.82);
        }
    }
    private static final Response NORA = new Response(1488,.19,2.92,3.36,.13);
    private static final Response KAYA = new Response(1992,.12,4.17,4.51,.10);

    Actor[] actors(int view, int sample) {
        double elapsed = sample/(double)HZ;
        return switch (view) {
            case 0,1 -> new Actor[]{
                cargo(elapsed),
                place("moor_tend",sample("moor_tend",5.04+.95*elapsed),51.53,80,-6.66,180-HarbourGoods.HAUL)
            };
            case 2 -> new Actor[]{patrol(elapsed-11.75)};
            case 3 -> {
                double buyer = elapsed-15.50;
                double seller = NORA.seconds(sample);
                // The coin stays in buyer space for the whole take. Its new owner leads after release.
                double coin = buyer<=3.36 ? buyer : seller;
                var tim = sample("tender_coin",buyer);
                if (coin!=buyer) tim.at("@copper").set(sample("tender_coin",coin).at("@copper"));
                yield new Actor[]{
                    place("weigh_salt",sample("weigh_salt",seller),45.2,83,-26.90-11./16,-76),
                    place("tender_coin",tim,45.2,83,-26.90+11./16,-106)
                };
            }
            case 4 -> {
                double host = elapsed-20.75;
                double guest = KAYA.seconds(sample);
                var pot = sample("pour_tea",host);
                if (host>4.51) pot.at("@cup").set(sample("pour_tea",guest).at("@cup"));
                yield new Actor[]{
                    place("pour_tea",pot,40.52,83,-19.87-10.8/16,-79),
                    place("take_tea",sample("take_tea",guest),40.52,83,-19.87+10.8/16,-108)
                };
            }
            default -> throw new IllegalArgumentException("Shot "+view);
        };
    }
}
