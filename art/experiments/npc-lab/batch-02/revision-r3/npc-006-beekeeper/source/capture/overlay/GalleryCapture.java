package dev.lastcitadel.client.combat.tavern;
import com.mojang.blaze3d.platform.NativeImage;import dev.lastcitadel.gameplay.lab.*;import java.nio.file.*;import java.util.*;import java.util.concurrent.*;import net.minecraft.client.*;import net.minecraft.world.entity.decoration.ArmorStand;import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;import net.neoforged.bus.api.SubscribeEvent;import net.neoforged.fml.common.EventBusSubscriber;import net.neoforged.neoforge.client.event.RenderFrameEvent;
/** Capture only real world framebuffer, after an actual draw of the chosen tracked actor. No desktop capture. */
@EventBusSubscriber(modid="lastcitadel",value=Dist.CLIENT)
public final class GalleryCapture {
 static String key="";static Path out;static int seq;static long firstNs,lastNs,lastDraw;static ArmorStand rig;static StringBuilder rows=new StringBuilder();static int debugFrames;static long debugNs; static long epoch;static boolean done=true;static double prevT=-1;static boolean initialStill;
 static final ExecutorService queue=Executors.newFixedThreadPool(2,r->{var t=new Thread(r,"r3-png-fast");t.setDaemon(true);return t;});static final java.util.concurrent.atomic.AtomicInteger pending=new java.util.concurrent.atomic.AtomicInteger(), writeErrors=new java.util.concurrent.atomic.AtomicInteger(), maxPending=new java.util.concurrent.atomic.AtomicInteger();static final java.util.concurrent.atomic.AtomicLong totalWriteNs=new java.util.concurrent.atomic.AtomicLong(), maxWriteNs=new java.util.concurrent.atomic.AtomicLong();static long drawsSeen,skipRate,skipPending,skipRepeated,maxReadbackNs;
 static GalleryResident actor(Minecraft m){if(m.level==null)return null;GalleryResident out=null;for(var e:m.level.entitiesForRendering())if(e instanceof GalleryResident a&&a.isR3()&&(out==null||a.start()>out.start()))out=a;return out;}
 static void write(Path f,String s){try{Files.writeString(f,s);}catch(Exception e){throw new RuntimeException(e);}}
 static void init(Minecraft m,GalleryResident a)throws Exception{if(pending.get()!=0)throw new IllegalStateException("Previous take PNG queue not drained");drawsSeen=skipRate=skipPending=skipRepeated=maxReadbackNs=0;writeErrors.set(0);maxPending.set(0);totalWriteNs.set(0);maxWriteNs.set(0);org.lwjgl.stb.STBImageWrite.stbi_write_png_compression_level.put(0,1);org.lwjgl.stb.STBImageWrite.stbi_write_force_png_filter.put(0,0);key=a.take.key();out=R3Bank.BASE.resolve("evidence").resolve(key);Files.createDirectories(out);seq=0;prevT=-1;lastNs=0;firstNs=0;lastDraw=GalleryRenderer.draws;done=false;initialStill=a.take.still();epoch=a.start();rows=new StringBuilder("frame,wall_ms,epoch,level_tick,source_sec,clip,clip_sec,entity_id,client_x,client_y,client_z,root_x,root_y,root_z,root_yaw,width,height,asset,variant,source_blend_sha256,motion_sha256,pose_sha256,atlas_sha256,cam_x,cam_y,cam_z");for(String name:R3Bank.get().raw.landmarks().keySet())rows.append(",").append(name).append("_x,").append(name).append("_y,").append(name).append("_z");rows.append("\n");m.options.hideGui=true;m.options.fov().set(45);m.options.pauseOnLostFocus=false;debugFrames=0;debugNs=0;m.setCameraEntity(m.player);write(out.resolve("status.txt"),"armed");var identity=new java.util.LinkedHashMap<String,Object>(R3Bank.get().identity());identity.put("take",a.take.key());identity.put("view",a.take.view());identity.put("speed",a.take.speed());identity.put("from",a.take.from());identity.put("until",a.take.until());identity.put("maxCaptureHz",60);identity.put("losslessPngCompressionLevel",1);identity.put("losslessPngFilter",0);identity.put("pngWriterThreads",2);write(out.resolve("identity.json"),new com.google.gson.Gson().toJson(identity));}
 @SubscribeEvent public static void pre(RenderFrameEvent.Pre ev){var m=Minecraft.getInstance();if(m.player==null||m.level==null)return;var a=actor(m);if(a==null)return;try{if(!a.take.key().equals(key))init(m,a);if(done)return;double t=m.level.getGameTime()+ev.getPartialTick().getGameTimeDeltaPartialTick(false);var root=a.feet(t);
 String v=a.take.view();boolean fixed=v.equals("walk-fixed")||v.equals("feet-fixed");boolean feet=v.equals("feet")||v.equals("feet-fixed");double h=feet?.29:.99;var target=fixed?a.anchor().add(0,h,2):root.add(0,h,0);double ang=switch(v){case "front"->0;case "side","feet","walk-fixed","feet-fixed"->90;case "back"->180;case "three"->38;default->42;};if(!initialStill&&v.equals("body"))ang=46;double r=fixed?(feet?4.15:4.7):(feet?1.52:3.28);double lift=feet?.06:.22;
 // LAB-003 camera-only choices: legacy views above unchanged, measured route midpoint 1 block.
 if(v.equals("ruta-path")){target=a.anchor().add(0,.99,1.0);ang=90;r=4.7;lift=.22;}
 else if(v.equals("ruta-feet-path")){target=a.anchor().add(0,.29,1.0);ang=90;r=2.85;lift=.15;}
 else if(v.equals("ruta-feet-detail")){target=root.add(0,.27,0);ang=-a.facing(t)+38;r=1.46;lift=.38;}
 // R2 approved detail camera offsets in D are +53 inspect / -34 buff; native (-X,+Y,-Z) basis flips relative angle.
 else if(v.equals("ruta-inspect")||v.equals("ruta-buff")||v.equals("ruta-work-other")){
  double heading=-a.facing(t),horiz=Math.toRadians(heading);
  target=root.add(.16*Math.sin(horiz),1.02,.16*Math.cos(horiz));
  ang=heading+(v.equals("ruta-inspect")?-53:v.equals("ruta-buff")?34:-34);r=1.85;lift=.74;
 }
 // LAB-004 camera-only choices, previous modes unchanged.
 if(v.equals("marek-path")){target=a.anchor().add(0,1.07,1.47109375);ang=90;r=4.7;lift=.22;}
 else if(v.equals("marek-feet-path")){target=a.anchor().add(0,.35,1.47109375);ang=90;r=3.35;lift=.15;}
 else if(v.equals("marek-feet-detail")){target=root.add(0,.34,0);ang=-a.facing(t)+38;r=1.52;lift=.34;}
 // Based on actual R2 specimen and vial detail shot centres/relative camera angles.
 else if(v.equals("marek-optics")||v.equals("marek-optics-alt")||v.equals("marek-vial")||v.equals("marek-vial-alt")){
  double heading=-a.facing(t),horiz=Math.toRadians(heading),co=Math.cos(horiz),si=Math.sin(horiz);
  boolean optical=v.startsWith("marek-optics");
  double localX=optical?-.21:.18,localZ=optical?.449:.22;
  target=root.add(co*localX+si*localZ,optical?1.60:1.296,-si*localX+co*localZ);
  ang=heading+(v.equals("marek-optics")?10.492:v.equals("marek-optics-alt")?-38:v.equals("marek-vial")?40:-35);
  r=v.equals("marek-optics")?1.55:1.82;lift=v.equals("marek-optics")?-.72:v.equals("marek-optics-alt")?-.18:.36;
 }
 // LAB-005 camera-only choices, previous modes unchanged.
 if(v.equals("vesna-path")){target=a.anchor().add(0,.99,1.176);ang=90;r=4.4;lift=.22;}
 else if(v.equals("vesna-feet-path")){target=a.anchor().add(0,.35,1.176);ang=90;r=3.30;lift=.14;}
 else if(v.equals("vesna-feet-detail")){target=root.add(0,.34,0);ang=-a.facing(t)+38;r=1.52;lift=.34;}
 // Based on exact original R2 actor-local head/held-vessel/pipe opening and hot-gather positions.
 else if(v.equals("vesna-glass")||v.equals("vesna-glass-alt")||v.equals("vesna-pipe")||v.equals("vesna-pipe-alt")||v.equals("vesna-pipe-wide")){
  double heading=-a.facing(t),horiz=Math.toRadians(heading),co=Math.cos(horiz),si=Math.sin(horiz);
  boolean glass=v.startsWith("vesna-glass"),wide=v.equals("vesna-pipe-wide");
  double localX=glass?-.21:.24,localZ=glass?.17:.47;
  target=root.add(co*localX+si*localZ,glass?1.54:wide?1.10:1.28,-si*localX+co*localZ);
  ang=heading+(v.equals("vesna-glass")?-40:v.equals("vesna-glass-alt")?32:v.equals("vesna-pipe-alt")?-36:42);
  r=glass?1.75:wide?2.45:1.87;lift=glass?.10:wide?.04:.15;
 }
 // LAB-006 capture cameras only, no pose or timing edits.
 if(v.equals("ada-path")){target=a.anchor().add(0,.99,1.323);ang=90;r=4.8;lift=.22;}
 else if(v.equals("ada-feet-path")){target=a.anchor().add(0,.38,1.323);ang=90;r=3.45;lift=.18;}
 else if(v.equals("ada-feet-detail")){target=root.add(0,.38,0);ang=-a.facing(t)+38;r=1.60;lift=.35;}
 else if(v.equals("ada-comb")||v.equals("ada-comb-alt")||v.equals("ada-smoker")||v.equals("ada-smoker-alt")||v.equals("ada-pump")||v.equals("ada-pump-alt")){
  var bank=R3Bank.get();var pp=bank.at(a.seconds(t));
  var mm=bank.raw.landmarks();var cw=R3Bank.mark(pp,mm.get("comb_work_face"));
  var fw=R3Bank.mark(pp,mm.get("face_witness"));var cg=R3Bank.mark(pp,mm.get("comb_grip"));
  var sh=R3Bank.mark(pp,mm.get("smoker_grip"));var pd=R3Bank.mark(pp,mm.get("lever_pad"));
  var ob=R3Bank.mark(pp,mm.get("outer_board"));var ib=R3Bank.mark(pp,mm.get("inner_board"));
  var th=R3Bank.mark(pp,mm.get("thumb_contact"));
  double heading=-a.facing(t);
  if(v.startsWith("ada-comb")){
   target=fw.scale(.34).add(cw.scale(.46)).add(cg.scale(.20)).add(a.anchor());
   ang=heading+(v.endsWith("-alt")?-38:23);r=1.75;lift=.13;
  }else if(v.startsWith("ada-smoker")){
   target=fw.scale(.14).add(cw.scale(.16)).add(sh.scale(.30)).add(ob.scale(.4)).add(a.anchor());
   ang=heading+(v.endsWith("-alt")?-35:27);r=2.35;lift=.13;
  }else{
   target=pd.scale(.38).add(ob.scale(.33)).add(ib.scale(.17)).add(th.scale(.12)).add(a.anchor());
   var sp=mm.get("smoker_grip");float[] p0=sp.point();boolean alt=v.endsWith("-alt");
   var off=new R3Bank.Mark(sp.bone(),new float[]{p0[0]+(alt?.55f:.75f),p0[1]-.16f,p0[2]-(alt?.76f:.50f)});
   var dir=R3Bank.mark(pp,off).subtract(sh).normalize();ang=Math.toDegrees(Math.atan2(dir.x,dir.z));r=.77;lift=dir.y*r;
  }
 }
 double rad=Math.toRadians(ang);var eye=target.add(Math.sin(rad)*r,lift,Math.cos(rad)*r);var d=target.subtract(eye);float y=(float)Math.toDegrees(Math.atan2(-d.x,d.z));float p=(float)-Math.toDegrees(Math.atan2(d.y,Math.sqrt(d.x*d.x+d.z*d.z)));
 var cam=m.player;cam.setPos(eye.x,eye.y-cam.getEyeHeight(),eye.z);cam.xo=cam.xOld=cam.getX();cam.yo=cam.yOld=cam.getY();cam.zo=cam.zOld=cam.getZ();cam.setYRot(y);cam.setXRot(p);cam.yRotO=y;cam.xRotO=p;
 }catch(Throwable e){write(R3Bank.BASE.resolve("evidence/client-error.txt"),"pre "+e);}}
 static void finish(GalleryResident a){if(done)return;done=true;final var dest=out;String csv=rows.toString();int n=seq;var finishThread=new Thread(()->{try{long deadline=System.nanoTime()+120_000_000_000L;while(pending.get()>0&&System.nanoTime()<deadline)Thread.sleep(10);if(pending.get()>0||writeErrors.get()>0){write(dest.resolve("status.txt"),"failed "+n);return;}var metrics=new java.util.LinkedHashMap<String,Object>();metrics.put("newDrawsObserved",drawsSeen);metrics.put("framesCaptured",n);metrics.put("skipRate",skipRate);metrics.put("skipPending",skipPending);metrics.put("skipRepeatedSource",skipRepeated);metrics.put("maxPendingImages",maxPending.get());metrics.put("maxScreenshotReadbackMs",maxReadbackNs/1e6);metrics.put("avgPngWriteMs",n==0?0:totalWriteNs.get()/1e6/n);metrics.put("maxPngWriteMs",maxWriteNs.get()/1e6);metrics.put("writerErrors",writeErrors.get());write(dest.resolve("capture-metrics.json"),new com.google.gson.Gson().toJson(metrics));write(dest.resolve("frames.csv"),csv);write(dest.resolve("status.txt"),"complete "+n);}catch(Exception ex){write(dest.resolve("write-error.txt"),ex.toString());write(dest.resolve("status.txt"),"failed "+n);}},"r3-png-finish");finishThread.setDaemon(true);finishThread.start();}
 @SubscribeEvent public static void post(RenderFrameEvent.Post ev){var m=Minecraft.getInstance();if(m.player==null||m.level==null||done)return;var a=actor(m);if(a==null||!a.take.key().equals(key))return;try{
 double t=m.level.getGameTime()+ev.getPartialTick().getGameTimeDeltaPartialTick(false);if(t>=a.start()&&System.nanoTime()-debugNs>1_000_000_000L){debugNs=System.nanoTime();write(out.resolve("camera.txt"),"t="+t+" id="+a.getId()+" a="+a.position()+" eye="+m.gameRenderer.getMainCamera().getPosition()+" yaw="+m.gameRenderer.getMainCamera().getYRot()+" pitch="+m.gameRenderer.getMainCamera().getXRot()+" draws="+GalleryRenderer.draws+" lastId="+GalleryRenderer.lastId+" take="+a.take.key());if(debugFrames++==2){try(var diag=Screenshot.takeScreenshot(m.getMainRenderTarget())){diag.writeToFile(out.resolve("diagnostic.png"));}}}if(t<a.start())return;if(GalleryRenderer.draws==lastDraw||GalleryRenderer.lastId!=a.getId())return;if(!R3Bank.get().identityCsv().equals(GalleryRenderer.lastIdentity)||!a.take.asset().equals(GalleryRenderer.lastAsset))throw new IllegalStateException("Rendered asset identity mismatch");lastDraw=GalleryRenderer.draws;drawsSeen++;double sec=GalleryRenderer.lastSec;var pose=GalleryRenderer.lastPose;long now=System.nanoTime();double takeEnd=a.take.until();if(prevT>=takeEnd-1e-5||(initialStill&&seq>=1)){finish(a);return;}
 boolean finalFrame=sec>=takeEnd-1e-6;if(!finalFrame&&!initialStill){if(now-lastNs<16_666_666L){skipRate++;return;}if(pending.get()>12){skipPending++;return;}if(sec<=prevT+.0001){skipRepeated++;return;}}
 if(firstNs==0)firstNs=now;lastNs=now;prevT=sec;var target=m.getMainRenderTarget();long beforeRead=System.nanoTime();NativeImage im=Screenshot.takeScreenshot(target);maxReadbackNs=Math.max(maxReadbackNs,System.nanoTime()-beforeRead);int i=++seq;var dst=out.resolve(String.format(Locale.ROOT,"%05d.png",i));var root=a.feet(t);rows.append(i+","+((now-firstNs)/1e6)+","+epoch+","+t+","+sec+","+pose.sec().name()+","+pose.t()+","+a.getId()+","+a.getX()+","+a.getY()+","+a.getZ()+","+root.x+","+root.y+","+root.z+","+pose.root()[3]+","+im.getWidth()+","+im.getHeight()+","+GalleryRenderer.lastIdentity+","+m.gameRenderer.getMainCamera().getPosition().x+","+m.gameRenderer.getMainCamera().getPosition().y+","+m.gameRenderer.getMainCamera().getPosition().z);for(var mark:R3Bank.get().raw.landmarks().values()){var w=R3Bank.mark(pose,mark).add(a.anchor());rows.append(",").append(w.x).append(",").append(w.y).append(",").append(w.z);}rows.append("\n");int queued=pending.incrementAndGet();maxPending.accumulateAndGet(queued,Math::max);queue.execute(()->{long writeAt=System.nanoTime();try(im){if(i==1){int[] px=im.getPixelsRGBA();var raw=java.nio.ByteBuffer.allocate(px.length*4).order(java.nio.ByteOrder.LITTLE_ENDIAN);raw.asIntBuffer().put(px);String hash=java.util.HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(raw.array()));write(dst.resolveSibling("first-native-rgba-sha256.txt"),hash+"\n");}im.writeToFile(dst);}catch(Exception e){writeErrors.incrementAndGet();write(dst.resolveSibling("write-error.txt"),e.toString());}finally{long elapsed=System.nanoTime()-writeAt;totalWriteNs.addAndGet(elapsed);maxWriteNs.accumulateAndGet(elapsed,Math::max);pending.decrementAndGet();}});if(finalFrame||initialStill)finish(a);
 }catch(Throwable e){write(R3Bank.BASE.resolve("evidence/client-error.txt"),"post "+e);done=true;}}
}
