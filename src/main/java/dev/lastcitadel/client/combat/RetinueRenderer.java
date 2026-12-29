package dev.lastcitadel.client.combat;

import com.google.gson.Gson;
import com.google.gson.reflect.TypeToken;
import com.mojang.blaze3d.vertex.PoseStack;
import dev.lastcitadel.gameplay.Bestiary.Kind;
import dev.lastcitadel.gameplay.Revenant;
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
            if (entity.kind()==Kind.MIMIC) {
                head.xRot = entity.windingUp() ? -.86f : -.06f + Mth.sin(age*.24f)*.05f;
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
            left.xRot = switch(entity.kind()) {
                case SHIELD,KNIGHT -> -.36f;
                case ARCHER,MAGUS,PLAGUE -> entity.windingUp() ? -1.45f : -.25f;
                default -> -.5f*walk;
            };
            arm.xRot = entity.windingUp() ? (entity.kind()==Kind.ARCHER ? -1.49f : -1.08f)
                    : .45f*walk - .15f + Mth.sin(attackTime*Mth.PI)*.65f;
            root.getChild("cloak").xRot = .12f + amount*.42f + Mth.sin(age*.12f)*.04f;
        }
    }
}
