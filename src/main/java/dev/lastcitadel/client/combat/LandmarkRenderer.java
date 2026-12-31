package dev.lastcitadel.client.combat;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import dev.lastcitadel.gameplay.Landmark;
import java.util.EnumMap;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import static dev.lastcitadel.api.Contract.*;

/** Original models use the same floor pivot as the figures, with no additional click target. */
@EventBusSubscriber(modid=MOD_ID,value=Dist.CLIENT)
public final class LandmarkRenderer extends EntityRenderer<Landmark> {
    private final EnumMap<Landmark.Form,ModelPart> models = new EnumMap<>(Landmark.Form.class);

    @SubscribeEvent public static void register(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(Landmark.TYPE.get(), LandmarkRenderer::new);
    }

    private LandmarkRenderer(EntityRendererProvider.Context context) {
        super(context);
        for (var form : Landmark.Form.values()) models.put(form,RetinueRenderer.mesh(form.model()).bakeRoot());
    }

    @Override public ResourceLocation getTextureLocation(Landmark entity) {
        return id("textures/entity/"+entity.form().model()+".png");
    }

    @Override public void render(Landmark entity, float yaw, float partial, PoseStack stack, MultiBufferSource buffer, int light) {
        // The floor renderer draws these temporary entrances without an interactable obelisk.
        if (entity.form() == Landmark.Form.BREACH && entity.state() == Landmark.WAVE_GATE) return;
        var model = models.get(entity.form());
        float age = entity.tickCount + partial;
        boolean lit = pose(model,entity.form(),entity.state(),age);
        var type = RenderType.entityCutoutNoCull(getTextureLocation(entity));
        stack.pushPose();
        stack.translate(0,1.5,0);
        // Keep the lock facing the visitor even if the room was rotated by the generator.
        if (model.hasChild("lid")) stack.mulPose(Axis.YP.rotationDegrees(-entityRenderDispatcher.camera.getYRot()));
        stack.scale(1,-1,1);
        model.render(stack,buffer.getBuffer(type),lit ? 0xf000f0 : light,OverlayTexture.NO_OVERLAY);
        stack.popPose();
    }

    public static boolean pose(ModelPart model, Landmark.Form form, int state, float age) {
        if (model.hasChild("lid")) {
            model.getChild("lid").xRot = state == 0 ? 0 : -1.02f;
            return state != 0;
        }
        var core = model.getChild("core");
        core.resetPose();
        core.visible = form != Landmark.Form.BREACH || state != Landmark.SEALED;
        core.y += Mth.sin(age*.12f)*.7f;
        core.yRot = age*.04f;
        return switch (form) {
            case BREACH -> {
                if (state == Landmark.SUMMONING) {
                    core.y -= 3;
                    core.xScale = core.yScale = core.zScale = 1.18f + .12f*Mth.sin(age*.5f);
                }
                core.yRot = age*.09f;
                yield state != Landmark.SEALED;
            }
            case SANCTUM -> {
                float scale = .42f + .58f * state/100;
                core.xScale = core.yScale = core.zScale = scale;
                core.yRot = age * (state < 35 ? .15f : .03f);
                yield state > 35 || Mth.sin(age*.45f) > 0;
            }
            case OBELISK -> {
                if (state != 0) core.y -= 2.5f;
                yield state != 0;
            }
            default -> false;
        };
    }
}
