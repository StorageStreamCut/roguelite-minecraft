package dev.lastcitadel.gameplay.lab;
import com.google.gson.*;
import java.nio.file.*;
import java.util.*;
import net.minecraft.world.phys.Vec3;
/** Isolated fixture only: time, authored pose and rigid route use the same source samples. */
public final class R3Bank {
 public static final Path BASE=Path.of(System.getProperty("npclab.r3dir",".")).toAbsolutePath().normalize();
 public record Part(String name,int bone,float[][][] quads){}
 public record Mark(int bone,float[] point){}
 public record Frame(float t,float[][] skin,float[] root){}
 public record Clip(float fps,float duration,Frame[] frames){}
 public record Step(String clip,int repeat,Float duration){}
 public record Atlas(String file,int width,int height,String sha256){}
 public record Raw(String schema,String npc,String sourceBlendSHA256,String motionSHA256,Atlas atlas,String[] bones,Part[] parts,Map<String,Mark> landmarks,Map<String,Clip> clips,Step[] playlist){}
 public record Section(String name,Clip clip,double at,double duration,double[] base){}
 public record Pose(Section sec,Frame a,Frame b,float u,double[]root,double t){}
 private static R3Bank cached;private static String key="";
 public final Raw raw; public final String asset,variant,poseSHA256,atlasSHA256; public final byte[] atlasBytes; public final ArrayList<Section> sections=new ArrayList<>();public double duration;
 static String sha(byte[] b)throws Exception{return HexFormat.of().formatHex(java.security.MessageDigest.getInstance("SHA-256").digest(b));}
 public String identityCsv(){return asset+","+variant+","+raw.sourceBlendSHA256()+","+raw.motionSHA256()+","+poseSHA256+","+atlasSHA256;}
 public Map<String,Object> identity(){return Map.of("asset",asset,"variant",variant,"sourceBlendSHA256",raw.sourceBlendSHA256(),"motionSHA256",raw.motionSHA256(),"poseSHA256",poseSHA256,"atlasSHA256",atlasSHA256,"duration",duration);}
 public static synchronized R3Bank get(){try{
  if(cached==null){String k=Files.readString(BASE.resolve("active.txt")).trim();load(k);}
  return cached;
 }catch(Exception e){throw new IllegalStateException("R3 lab asset: "+e,e);}}
 public static synchronized void load(String k)throws Exception{load(k,"main");}
 public static synchronized void load(String k,String requested)throws Exception{
  if(!k.matches("[a-zA-Z0-9_-]{1,60}"))throw new IllegalArgumentException("Invalid lab take ID"); String v=requested==null?"main":requested;
  if(!v.equals("main")&&!v.equals("turn_right"))throw new IllegalArgumentException("Invalid diagnostic playlist selector");
  String cacheKey=k+":"+v;if(cacheKey.equals(key)&&cached!=null)return;
  var p=BASE.resolve("assets").resolve(k); byte[] pose=Files.readAllBytes(p.resolve("pose.json")),atlas=Files.readAllBytes(p.resolve("atlas.png"));
  Raw r=new Gson().fromJson(new String(pose,java.nio.charset.StandardCharsets.UTF_8),Raw.class);
  if(!"npc-lab.pose/1".equals(r.schema)||r.parts.length==0||r.atlas==null||r.sourceBlendSHA256==null||r.motionSHA256==null)throw new IllegalArgumentException("bad pose bank identity");
  String ap=sha(atlas);if(!ap.equalsIgnoreCase(r.atlas.sha256()))throw new IllegalArgumentException("atlas hash does not match pose bank");
  cached=new R3Bank(k,v,r,sha(pose),ap,atlas);key=cacheKey;
  System.out.println("R3_ASSET_LOADED "+new Gson().toJson(cached.identity()));
 }
 public R3Bank(String asset,String variant,Raw raw,String poseSHA256,String atlasSHA256,byte[] atlasBytes){this.asset=asset;this.variant=variant;this.raw=raw;this.poseSHA256=poseSHA256;this.atlasSHA256=atlasSHA256;this.atlasBytes=atlasBytes;double[]base={0,0,0,0};boolean swapped=false;for(var step:raw.playlist){String clip=variant.equals("turn_right")&&step.clip.equals("turn")?"turn_right":step.clip;if(!clip.equals(step.clip))swapped=true;var c=raw.clips.get(clip);if(c==null)throw new IllegalArgumentException(clip);double d=step.duration==null?c.duration:Math.min(c.duration,step.duration);for(int i=0;i<Math.max(1,step.repeat);i++){var s=new Section(clip,c,duration,d,base);sections.add(s);duration+=d;base=sample(s,d).root;}}if(variant.equals("turn_right")&&!swapped)throw new IllegalArgumentException("No original turn to substitute");}
 static double[] compose(double[]b,float[]r){double rad=Math.toRadians(b[3]),co=Math.cos(rad),si=Math.sin(rad);return new double[]{b[0]+co*r[0]+si*r[2],b[1]+r[1],b[2]-si*r[0]+co*r[2],b[3]+r[3]};}
 static Pose sample(Section s,double time){var f=s.clip.frames;int lo=0,hi=f.length-1;while(lo+1<hi){int m=(lo+hi)>>>1;if(f[m].t<=time)lo=m;else hi=m;}var a=f[lo];var b=f[Math.min(lo+1,f.length-1)];float u=(float)Math.clamp((time-a.t)/Math.max(.0000001,b.t-a.t),0,1);float[]r=new float[4];for(int i=0;i<4;i++)r[i]=a.root[i]+(b.root[i]-a.root[i])*u;return new Pose(s,a,b,u,compose(s.base,r),time);}
 public Pose at(double t){t=Math.clamp(t,0,duration);for(var s:sections)if(t<s.at+s.duration-1e-8)return sample(s,t-s.at);var s=sections.get(sections.size()-1);return sample(s,s.duration);}
 public static void trans(float[]m,float[]p,float[]dst){for(int i=0;i<3;i++){int j=i*4;dst[i]=m[j]*p[0]+m[j+1]*p[1]+m[j+2]*p[2]+m[j+3];}}
 public static Vec3 mark(Pose p,Mark x){var a=new float[3];var b=new float[3];trans(p.a.skin[x.bone],x.point,a);trans(p.b.skin[x.bone],x.point,b);var r=p.root;double px=a[0]+(b[0]-a[0])*p.u,py=a[1]+(b[1]-a[1])*p.u,pz=a[2]+(b[2]-a[2])*p.u,ang=Math.toRadians(r[3]);return new Vec3(r[0]+Math.cos(ang)*px+Math.sin(ang)*pz,r[1]+py,r[2]-Math.sin(ang)*px+Math.cos(ang)*pz);}
}
