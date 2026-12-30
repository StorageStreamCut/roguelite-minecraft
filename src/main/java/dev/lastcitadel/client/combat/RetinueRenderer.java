package dev.lastcitadel.client.combat;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import com.mojang.blaze3d.vertex.PoseStack;
import dev.lastcitadel.gameplay.Bestiary.Kind;
import dev.lastcitadel.gameplay.Revenant;
import dev.lastcitadel.gameplay.Threat;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.minecraft.client.model.HierarchicalModel;
import net.minecraft.client.model.geom.*;
import net.minecraft.client.model.geom.builders.*;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.*;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import static dev.lastcitadel.api.Contract.*;

/** Original shared skeleton. Mesh coordinates match tools/retinue.py and the editable Blockbench figures. */
@EventBusSubscriber(modid=MOD_ID,value=Dist.CLIENT)
public final class RetinueRenderer extends MobRenderer<Revenant,RetinueRenderer.Figure> {
    private final Map<Kind,Figure> figures = new EnumMap<>(Kind.class);
    private record Joint(float[] pivot, List<float[]> boxes) {}

    static LayerDefinition mesh(String name) {
        var path = "/assets/lastcitadel/figures/" + name + ".json";
        var mesh = new MeshDefinition();
        try (var in = new InputStreamReader(Objects.requireNonNull(RetinueRenderer.class.getResourceAsStream(path)),
                StandardCharsets.UTF_8)) {
            Map<String,Joint> data = new Gson().fromJson(in,new TypeToken<LinkedHashMap<String,Joint>>() {});
            data.forEach((key,joint) -> {
                var cubes = CubeListBuilder.create();
                for (var b : joint.boxes) cubes.texOffs((int)b[6],(int)b[7]).addBox(b[0],b[1],b[2],b[3],b[4],b[5]);
                var p = joint.pivot;
                mesh.getRoot().addOrReplaceChild(key,cubes,PartPose.offset(p[0],p[1],p[2]));
            });
            return LayerDefinition.create(mesh,128,128);
        } catch (IOException | RuntimeException e) {
            throw new IllegalStateException("Invalid figure " + path,e);
        }
    }

    private static String name(Kind k) { return k.name().toLowerCase(Locale.ROOT); }
    private static ModelLayerLocation layer(Kind k) { return new ModelLayerLocation(id(name(k)),"main"); }

    @SubscribeEvent public static void layers(EntityRenderersEvent.RegisterLayerDefinitions event) {
        for (var kind : Kind.values()) event.registerLayerDefinition(layer(kind),() -> mesh(name(kind)));
    }

    @SubscribeEvent public static void renderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(Revenant.TYPE.get(),RetinueRenderer::new);
    }

    private RetinueRenderer(EntityRendererProvider.Context context) {
        super(context,new Figure(context.bakeLayer(layer(Kind.SOLDIER))),.36f);
        for (var kind : Kind.values()) figures.put(kind,kind==Kind.SOLDIER ? model : new Figure(context.bakeLayer(layer(kind))));
    }

    @Override public ResourceLocation getTextureLocation(Revenant entity) {
        return id("textures/entity/"+name(entity.kind())+".png");
    }

    @Override public void render(Revenant entity, float yaw, float partial, PoseStack stack, MultiBufferSource buffer, int light) {
        model = figures.get(entity.kind());
        super.render(entity,yaw,partial,stack,buffer,light);
    }

    static final class Figure extends HierarchicalModel<Revenant> {
        private final ModelPart root;
        Figure(ModelPart root) { this.root = root; }
        @Override public ModelPart root() { return root; }

        @Override public void setupAnim(Revenant entity,float swing,float amount,float age,float yaw,float pitch) {
            var head = root.getChild("head");
            var area = entity.threat();
            float t = area == null ? 0 : area.progress(entity.level().getGameTime(), age-entity.tickCount);
            float lift = area == null ? 0 : .35f + .65f*Mth.sin(t*Mth.HALF_PI);
            float siege = entity.altarProgress(age-entity.tickCount);
            if (siege > 0) lift = Math.max(lift,.25f + .75f*siege);
            float slash = Mth.sin(attackTime*Mth.PI);
            if (entity.kind()==Kind.MIMIC) {
                head.xRot = -.06f + Mth.sin(age*.24f)*.05f - 1.05f*lift + .05f*slash;
                float step = Mth.cos(swing * .85f)*amount*.9f;
                root.getChild("step_l").xRot = step;
                root.getChild("step_r").xRot = -step;
                return;
            }
            head.yRot = yaw * Mth.DEG_TO_RAD;
            head.xRot = pitch * Mth.DEG_TO_RAD;
            float walk = Mth.cos(swing * .6662f)*amount;
            root.getChild("step_l").xRot = walk * 1.25f;
            root.getChild("step_r").xRot = -walk * 1.25f;
            var arm = root.getChild("right");
            var left = root.getChild("left");
            // Every joint is assigned every frame because a model is shared by all mobs of its kind.
            arm.xRot = .45f*walk - .15f - 1.25f*lift + .48f*slash;
            arm.yRot = .28f*lift - .55f*slash;
            arm.zRot = -.16f*lift;
            left.xRot = -.5f*walk;
            left.yRot = left.zRot = 0;
            switch (entity.kind()) {
                case ARCHER -> {
                    arm.xRot = -.25f - .5f*lift;
                    arm.yRot = -.3f*lift;
                    left.xRot = -.24f - 1.3f*lift;
                    left.yRot = .85f*lift;
                }
                case MAGUS, PLAGUE, SOUL -> {
                    arm.xRot = -.14f - .45f*lift;
                    arm.zRot = .22f*lift;
                    left.xRot = -.25f - 1.65f*lift + .3f*slash;
                    left.zRot = -.4f*lift;
                }
                case SHIELD, KNIGHT -> {
                    boolean rush = area != null && area.shape() == Threat.Shape.CHARGE;
                    left.xRot = -.36f - (rush ? .48f : -.35f)*lift + .2f*slash;
                    left.yRot = rush ? .65f*lift : .18f;
                    if (rush) arm.xRot = .2f*lift;
                    if (entity.guard() == Revenant.Guard.RAISED && area == null) {
                        left.xRot = -.67f;
                        left.yRot = .42f;
                    } else if (entity.guard() == Revenant.Guard.EXPOSED) {
                        left.xRot = .18f;
                        left.yRot = -.45f;
                        left.zRot = -.24f;
                        head.xRot += .36f;
                        arm.xRot = .27f;
                    }
                }
                case EXECUTOR -> {
                    arm.xRot = -.2f - 1.86f*lift + .83f*slash;
                    left.xRot = -.25f - 1.8f*lift;
                    left.zRot = .45f*lift;
                }
                case KING -> {
                    boolean curse = area != null && area.shape() == Threat.Shape.CIRCLES;
                    arm.yRot = curse ? 0 : 1.10f*lift - 1.1f*slash;
                    arm.xRot = -.18f - (curse ? 1.65f : .52f)*lift + .4f*slash;
                    left.xRot = curse ? -2.35f*lift : -.45f*walk;
                    left.zRot = curse ? -.6f*lift : 0;
                }
                default -> { }
            }
            root.getChild("cloak").xRot = .12f + amount*.42f + Mth.sin(age*.12f)*.04f;
        }
    }
}
