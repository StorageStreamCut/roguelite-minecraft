package dev.lastcitadel.gameplay.lab;
import java.util.function.Supplier;import java.nio.file.*;import java.util.*;import com.google.gson.Gson;
import net.minecraft.core.registries.Registries;import net.minecraft.nbt.CompoundTag;import net.minecraft.network.syncher.*;import net.minecraft.server.level.ServerLevel;import net.minecraft.world.entity.*;import net.minecraft.world.level.Level;import net.minecraft.world.phys.Vec3;import net.neoforged.neoforge.registries.DeferredRegister;
/** Stand-only tracked actor. Freeze outside take bounds; entity setPos and rendered route use the same local-motion source, once. */
public final class GalleryResident extends Entity {
 public enum Kind{LAMPLIGHTER("lamplighter",.84),SURVEYOR("surveyor",1.12),COOPER("cooper",0),IVRA("ivra",0);public final String asset;public final double speed;Kind(String s,double v){asset=s;speed=v;}}
 public static final DeferredRegister<EntityType<?>> TYPES=DeferredRegister.create(Registries.ENTITY_TYPE,"lastcitadel");
 public static final Supplier<EntityType<GalleryResident>> TYPE=TYPES.register("npc_lab_resident",()->EntityType.Builder.<GalleryResident>of(GalleryResident::new,MobCategory.MISC).sized(.65f,2.1f).clientTrackingRange(7).updateInterval(1).noSummon().build("lastcitadel:npc_lab_resident"));
 static final EntityDataAccessor<CompoundTag> CONFIG=SynchedEntityData.defineId(GalleryResident.class,EntityDataSerializers.COMPOUND_TAG);
 public record Take(String key,String asset,String view,double speed,double from,double until,boolean still,String variant){}
 static Take readTake() {try(var f=Files.newBufferedReader(R3Bank.BASE.resolve("take.json"))){return new Gson().fromJson(f,Take.class);}catch(Exception e){throw new IllegalStateException(e);}}
 private Kind kind=Kind.IVRA;private long start;private Vec3 anchor=Vec3.ZERO;public Take take;private boolean valid;
 public GalleryResident(EntityType<? extends GalleryResident>t,Level l){super(t,l);noPhysics=true;setInvulnerable(true);setNoGravity(true);}
 @Override protected void defineSynchedData(SynchedEntityData.Builder b){b.define(CONFIG,new CompoundTag());}
 @Override public void onSyncedDataUpdated(EntityDataAccessor<?>k){super.onSyncedDataUpdated(k);if(k==CONFIG)unpack(entityData.get(CONFIG));}
 void unpack(CompoundTag t){if(!t.contains("r3"))return;kind=Kind.IVRA;anchor=new Vec3(t.getDouble("x"),t.getDouble("y"),t.getDouble("z"));start=t.getLong("epoch");take=new Gson().fromJson(t.getString("r3"),Take.class);try{R3Bank.load(take.asset(),take.variant());}catch(Exception ex){throw new IllegalStateException(ex);}valid=true;}
 void config(Vec3 o,long epoch,Take t){var c=new CompoundTag();c.putDouble("x",o.x);c.putDouble("y",o.y);c.putDouble("z",o.z);c.putLong("epoch",epoch);c.putString("r3",new Gson().toJson(t));entityData.set(CONFIG,c);unpack(c);}
 public static GalleryResident spawn(ServerLevel l,Kind k,Vec3 o,float yaw,long clock){if(k!=Kind.IVRA)return null;var e=new GalleryResident(TYPE.get(),l);Take t=readTake();e.config(o,clock+42,t);e.moveTo(o.x,o.y,o.z,0,0);return l.addFreshEntity(e)?e:null;}
 public void restart(long clock){if(valid)config(anchor,clock,readTake());}
 public boolean isR3(){return valid;}public Kind kind(){return kind;}public long start(){return start;}public Vec3 anchor(){return anchor;}
 public double seconds(double tick){return valid?Math.min(take.until(),take.from()+Math.max(0,tick-start)/20*take.speed()):0;}
 public Vec3 feet(double tick){if(!valid)return position();var r=R3Bank.get().at(seconds(tick)).root();return anchor.add(r[0],r[1],r[2]);}
 public float facing(double tick){return valid?(float)-R3Bank.get().at(seconds(tick)).root()[3]:0;}
 @Override public void tick(){super.tick();if(!level().isClientSide&&valid){long t=level().getGameTime();double sec=seconds(t);var p=feet(t);setPos(p.x,p.y,p.z);setYRot(facing(t));if(t>=start-2&&t<=start+20*(take.until()-take.from())/Math.max(.001,take.speed())+4){try{var f=R3Bank.BASE.resolve("evidence").resolve(take.key()+"-server.csv");if(!Files.exists(f))Files.writeString(f,"tick,epoch,sec,id,x,y,z,yaw,asset,variant,source_blend_sha256,motion_sha256,pose_sha256,atlas_sha256\n");Files.writeString(f,t+","+start+","+sec+","+getId()+","+getX()+","+getY()+","+getZ()+","+getYRot()+","+R3Bank.get().identityCsv()+"\n",StandardOpenOption.APPEND);}catch(Exception e){throw new IllegalStateException(e);}}}}
 @Override protected void readAdditionalSaveData(CompoundTag t){/* No R3 actor survives a full restart of the private stage. */}
 @Override protected void addAdditionalSaveData(CompoundTag t){}
}
