package dev.lastcitadel.client.combat;

import com.mojang.math.Axis;
import dev.lastcitadel.StationFocus;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Revenant;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Interaction;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import static dev.lastcitadel.api.Contract.*;

/** Dress A's single event/market station. Never request, predict or disclose a future encounter. */
@EventBusSubscriber(modid=MOD_ID,value=Dist.CLIENT)
public final class EncounterDecor {
    private static final Map<String,ModelPart> MODELS = new HashMap<>();

    private EncounterDecor() {}

    static String model(String key) {
        return switch (key) {
            case "market" -> "merchant";
            case "evt_12" -> "chest_bronze";
            case "evt_01","evt_02","evt_03","evt_04","evt_05","evt_08","evt_10","evt_11" -> key;
            default -> null;
        };
    }

    @SubscribeEvent public static void render(RenderLevelStageEvent event) {
        if (event.getStage()!=RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        var mc=Minecraft.getInstance();
        if (mc.level==null || mc.player==null || !id("arena").equals(mc.level.dimension().location())) return;
        var view=ClientBridge.current().orElse(null);
        if (view==null || view.run().phase()!=Phase.ACTIVE_NODE || NONE.equals(view.run().runId())) return;
        var key=view.run().objective().id();
        if (!MOD_ID.equals(key.getNamespace())) return;
        var name=model(key.getPath());
        if (name==null) return;
        var bounds=mc.player.getBoundingBox().inflate(26);
        var anchors=mc.level.getEntitiesOfClass(Interaction.class,bounds,
                hit -> !name.equals("merchant") || StationFocus.MERCHANT.matches(hit));
        if (anchors.size()!=1) return;
        var station=anchors.getFirst();
        if (!event.getFrustum().isVisible(station.getBoundingBox().inflate(.6))) return;
        if ((name.equals("evt_05") || name.equals("chest_bronze"))
                && !mc.level.getEntitiesOfClass(Revenant.class,bounds).isEmpty()) return;
        var model=MODELS.computeIfAbsent(name,k -> RetinueRenderer.mesh(k).bakeRoot());
        float age=station.tickCount+event.getPartialTick().getGameTimeDeltaPartialTick(false);
        pose(model,name,age);
        var stack=event.getPoseStack();
        var relative=station.position().subtract(event.getCamera().getPosition());
        stack.pushPose();
        stack.translate(relative.x,relative.y+1.5,relative.z);
        stack.mulPose(Axis.YP.rotation((float)Math.atan2(relative.x,relative.z)));
        stack.scale(1,-1,1);
        var type=RenderType.entityCutoutNoCull(id("textures/entity/"+name+".png"));
        model.render(stack,mc.renderBuffers().bufferSource().getBuffer(type),0xf000f0,OverlayTexture.NO_OVERLAY);
        stack.popPose();
    }

    static void pose(ModelPart model,String name,float age) {
        if (!model.hasChild("core")) return;
        var core=model.getChild("core");
        core.resetPose();
        switch (name) {
            case "evt_03" -> core.zRot=.13f+.27f*Mth.sin(age*.22f);
            case "evt_04" -> core.yRot=.45f*Mth.sin(age*.065f);
            case "evt_08" -> core.y-=1+Mth.sin(age*.12f);
            case "evt_10" -> core.zRot=.21f*Mth.sin(age*.09f);
            case "merchant" -> {
                core.yRot=age*.08f;
                var hood=model.getChild("hood");
                hood.yRot=.17f*Mth.sin(age*.055f);
                hood.xRot=.065f*Mth.sin(age*.11f);
            }
            default -> core.y+=.55f*Mth.sin(age*.11f);
        }
    }
}
