package dev.lastcitadel.client.combat.tavern;

import com.mojang.blaze3d.vertex.PoseStack;
import dev.lastcitadel.gameplay.tavern.DialogueBook;
import dev.lastcitadel.gameplay.tavern.Gesture;
import dev.lastcitadel.gameplay.tavern.Patron;
import dev.lastcitadel.gameplay.tavern.Role;
import java.io.IOException;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.EntityRenderersEvent;
import static dev.lastcitadel.api.Contract.MOD_ID;

/** A single render path for the island. The legacy CourtRenderer is confined to the old arena. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class PatronRenderer extends EntityRenderer<Patron> {
    private final Map<Role, TavernFigure> figures;
    private final Household motion;

    @SubscribeEvent public static void register(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(Patron.TYPE.get(), PatronRenderer::new);
    }

    private PatronRenderer(EntityRendererProvider.Context context) {
        super(context);
        shadowRadius = .32f;
        try {
            var resources = context.getResourceManager();
            var catalog = TavernFigure.read(resources, "lastcitadel:figures/npc/catalog.json");
            figures = TavernFigure.load(resources, catalog);
            motion = new Household(TavernFigure.read(resources, "lastcitadel:figures/npc/motion/household.json"), catalog);
        } catch (IOException e) {
            throw new IllegalStateException("Cannot read Copper Star figures", e);
        }
    }

    @Override public ResourceLocation getTextureLocation(Patron actor) {
        return figures.get(actor.role()).texture;
    }

    @Override public void render(Patron actor, float yaw, float partial, PoseStack stack, MultiBufferSource buffers, int light) {
        var role = actor.role();
        var figure = figures.get(role);
        double clock = actor.level().getGameTime() + (double)partial;
        var move = actor.motion();
        var feet = move.feet(role, clock);
        var pose = motion.sample(figure, role, move, actor.gesture(), clock);
        // Vanilla tracks integer-tick positions. Replace that interpolation with the same curve
        // used by the server, including fractional stair heights and the last quarter stride.
        Vec3 correction = feet.subtract(actor.getPosition(partial));
        stack.pushPose();
        stack.translate(correction.x, correction.y, correction.z);
        stack.pushPose();
        stack.mulPose(com.mojang.math.Axis.YP.rotationDegrees(-move.facing(role, clock)));
        figure.draw(stack, buffers.getBuffer(RenderType.entityCutoutNoCull(figure.texture)), light, pose);
        stack.popPose();
        if (actor.gesture().active(clock) && actor.gesture().speaking())
            bubble(actor, feet, clock, stack, buffers);
        stack.popPose();
    }

    private void bubble(Patron actor, Vec3 feet, double clock, PoseStack stack, MultiBufferSource buffers) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.options.hideGui || mc.player == null || mc.level == null) return;
        Vec3 eye = mc.player.getEyePosition();
        Vec3 head = feet.add(0, 1.48, 0);
        double distance = eye.distanceTo(head);
        if (distance > DialogueBook.hearing() || mc.level.clip(new ClipContext(eye, head,
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, mc.player)).getType() != HitResult.Type.MISS) return;
        Gesture line = actor.gesture();
        float opacity = (float)Math.clamp(Math.min(clock - line.start(), line.end() - clock) / 4, 0, 1);
        if (opacity < .05f) return;
        float unit = Math.clamp((float)distance * .0035f, .006f, .021f);
        stack.pushPose();
        stack.translate(0, 2.08 + 14 * unit + .055 * opacity, 0);
        stack.mulPose(entityRenderDispatcher.cameraOrientation());
        stack.scale(unit, -unit, unit);
        var font = getFont();
        String name = DialogueBook.name(actor.role());
        String words = line.words();
        int bg = (int)(199 * opacity) << 24 | 0x211710;
        int alpha = (int)(255 * opacity) << 24;
        font.drawInBatch(name, -font.width(name) / 2f, -10, alpha | 0xffcf84, false, stack.last().pose(),
                buffers, Font.DisplayMode.NORMAL, bg, LightTexture.FULL_BRIGHT);
        font.drawInBatch(words, -font.width(words) / 2f, 0, alpha | 0xfff4db, false, stack.last().pose(),
                buffers, Font.DisplayMode.NORMAL, bg, LightTexture.FULL_BRIGHT);
        stack.popPose();
    }
}
