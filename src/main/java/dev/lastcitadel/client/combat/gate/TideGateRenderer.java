package dev.lastcitadel.client.combat.gate;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.lastcitadel.client.PortalGuide;
import dev.lastcitadel.gameplay.TideGate;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.blockentity.BlockEntityRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;

import static dev.lastcitadel.api.Contract.*;

/** One depth-tested world renderer per keystone. The shader profile is entirely optional. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class TideGateRenderer implements BlockEntityRenderer<TideGate.Heart> {
    private static final ResourceLocation INLAY = id("textures/entity/tide_gate/inlay.png");
    private static final ResourceLocation CURRENT = id("textures/entity/tide_gate/current.png");
    private static final ResourceLocation SPRAY = id("textures/entity/tide_gate/spray.png");
    private final GateMesh astrolabe = Astrolabe.bake();
    private final GateMesh stair = Beyond.bake();

    @SubscribeEvent public static void register(EntityRenderersEvent.RegisterRenderers event) {
        event.registerBlockEntityRenderer(TideGate.type(), ctx -> new TideGateRenderer());
    }

    @Override public AABB getRenderBoundingBox(TideGate.Heart heart) {
        var pos = heart.getBlockPos();
        return new AABB(pos.getX()-3,pos.getY()-3,pos.getZ(),
                pos.getX()+4,pos.getY()+4,pos.getZ()+3.6);
    }

    @Override public void render(TideGate.Heart heart, float partialTick, PoseStack stack,
                                 MultiBufferSource buffers, int packedLight, int overlay) {
        var level = heart.getLevel();
        if (level == null) return;
        var mc = Minecraft.getInstance();
        var key = heart.getBlockPos();
        var marker = key.south(3).below(3);
        Vec3 camera = mc.gameRenderer.getMainCamera().getPosition();
        if (camera.z <= key.getZ()) return;
        double distance = camera.distanceTo(Vec3.atCenterOf(key));
        double near = Math.clamp((9.0-distance)/5.0,0,1);
        boolean aimed = mc.hitResult instanceof BlockHitResult block && TideGate.targets(level,marker,block);
        double attention = .62*near+(aimed?.38:0);
        double time = (level.getGameTime()+partialTick)*.05;
        stack.pushPose();
        try {
            stack.translate(.5,-3,1);
            var g = new GateMesh(stack.last(),LightTexture.pack(13,LightTexture.sky(packedLight)));
            g.use(buffers.getBuffer(RenderType.entityCutoutNoCull(INLAY)));
            g.draw(astrolabe);
            g.draw(stair);
            Undertow.umbra(g,time);
            g.use(buffers.getBuffer(RenderType.entityCutoutNoCull(CURRENT)));
            Undertow.sky(g,time);
            Beyond.water(g,time);
            g.use(buffers.getBuffer(RenderType.entityTranslucentEmissive(SPRAY)));
            // Only the moving highlights respond to local party readiness. The arch and
            // the world beyond keep the original world clock and geometry.
            double flow = time + PortalGuide.flowOffset(marker, partialTick);
            Undertow.streams(g,flow,attention);
            g.use(buffers.getBuffer(RenderType.entityTranslucentEmissive(INLAY)));
            Undertow.eclipse(g,time);
            Beyond.flecks(g,time);
            Undertow.lip(g,flow,attention);
            Astrolabe.glints(g,flow,attention);
            Undertow.motes(g,flow,attention);
        } finally {
            stack.popPose();
        }
    }
}
