package dev.lastcitadel.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import dev.lastcitadel.StationFocus;
import dev.lastcitadel.api.ClientBridge;
import java.util.UUID;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.InputEvent;
import net.neoforged.neoforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.Art;
import static dev.lastcitadel.client.ShelfLayout.SLOT;

/** Depth-tested world geometry. Only a use action on a lit slot creates a Screen. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class MerchantShelf {
    private static UUID anchor = NONE;
    private static long appeared;
    private static PurchaseQuote aimed;
    private static Vec3 point;

    private MerchantShelf() {}

    static Option focusedOffer() { return aimed == null ? null : aimed.offer(); }

    static Interaction merchant(Minecraft mc, View view) {
        if (view == null || view.panel() != Panel.SHOP || view.run().phase() != Phase.ACTIVE_NODE
                || view.run().runId().equals(NONE) || mc.player == null || mc.level == null
                || !mc.level.dimension().location().equals(id("arena")) || mc.player.isSpectator()
                || !mc.player.isAlive() || mc.getCameraEntity() != mc.player) return null;
        return PortalGuide.nearest(mc, StationFocus.MERCHANT, StationFocus.REACH);
    }

    static Art revivalIcon(View view, Option offer) {
        for (var member : view.party().players()) {
            if (member.id().equals(offer.target())) {
                var crest = CitadelUi.crest(member.classId());
                if (crest != null) return crest;
            }
        }
        return Art.GRACE;
    }

    private static boolean clear(Minecraft mc, Vec3 point) {
        var eye = mc.player.getEyePosition();
        if (mc.hitResult != null && mc.hitResult.getType() != HitResult.Type.MISS
                && mc.hitResult.getLocation().distanceToSqr(eye) < point.distanceToSqr(eye)) return false;
        return mc.level.clip(new ClipContext(eye, point, ClipContext.Block.COLLIDER,
                ClipContext.Fluid.NONE, mc.player)).getType() == HitResult.Type.MISS;
    }

    @SubscribeEvent public static void use(InputEvent.InteractionKeyMappingTriggered event) {
        if (!event.isUseItem() || event.getHand() != InteractionHand.MAIN_HAND || aimed == null) return;
        var mc = Minecraft.getInstance();
        if (mc.screen != null || mc.getOverlay() != null || mc.options.hideGui || mc.isPaused()) return;
        var view = ClientBridge.current().orElse(null);
        var hit = merchant(mc, view);
        if (hit == null || !anchor.equals(hit.getUUID()) || !clear(mc, point)) return;
        event.setSwingHand(false);
        event.setCanceled(true);
        var quote = aimed;
        aimed = null;
        if (quote.current(view)) mc.setScreen(new MerchantScreen(view, quote, anchor));
    }

    @SubscribeEvent public static void render(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        var previous = focusedOffer();
        aimed = null;
        var mc = Minecraft.getInstance();
        var view = ClientBridge.current().orElse(null);
        if (mc.screen != null || mc.options.hideGui || mc.getOverlay() != null
                || view == null || view.panel() != Panel.SHOP || view.options().isEmpty()) {
            anchor = NONE;
            return;
        }
        var hit = merchant(mc, view);
        if (hit == null) {
            anchor = NONE;
            return;
        }
        long now = Util.getMillis();
        if (!anchor.equals(hit.getUUID())) {
            anchor = hit.getUUID();
            appeared = now;
        }
        var layout = new ShelfLayout(view.options().size());
        var camera = event.getCamera();
        float scale = layout.scale() * (.85f + .15f * MenuMotion.ease(now - appeared, 175));
        var centre = hit.position().add(0, ShelfLayout.BOTTOM + scale * layout.height() / 2, 0)
                .subtract(camera.getPosition());
        var pose = new Matrix4f(event.getPoseStack().last().pose()).translate(centre.toVector3f())
                .rotate(camera.rotation()).scale(scale, -scale, scale)
                .translate(-layout.width() / 2f, -layout.height() / 2f, 0);
        var pick = layout.aimed(new Matrix4f(event.getProjectionMatrix()).mul(event.getModelViewMatrix()).mul(pose));
        if (pick.slot() >= 0 && mc.options.getCameraType().isFirstPerson()) {
            var local = new Vector3f(pick.x(), pick.y(), 0);
            point = camera.getPosition().add(new Vec3(pose.transformPosition(local)));
            var offer = view.options().get(pick.slot());
            if (!offer.target().equals(view.run().runId()) && clear(mc, point)) {
                aimed = PurchaseQuote.of(view, offer);
                if (!offer.equals(previous) && mc.options.narrator().get().shouldNarrateSystem())
                    mc.getNarrator().sayNow(offer.name() + ". Цена " + offer.price()
                            + (offer.enabled() ? "" : ". Недоступно"));
            }
        }
        draw(mc, pose, view, layout, aimed == null ? -1 : pick.slot());
    }

    private static void draw(Minecraft mc, Matrix4f pose, View view, ShelfLayout layout, int selected) {
        var theme = ThemeSettings.current();
        var atlas = id("textures/gui/themes/" + theme.id + "/atlas.png");
        var buffers = mc.renderBuffers().bufferSource();
        var fill = buffers.getBuffer(RenderType.textBackground());
        rect(fill, pose, 0, 0, layout.width(), layout.height(), -.3f, MenuSurface.alpha(theme.base, 204));
        for (int i = 0; i < layout.count(); i++) {
            int x = layout.x(i), y = layout.y(i), edge = i == selected ? 2 : 1;
            rect(fill, pose, x, y, SLOT, SLOT, -.2f, i == selected ? theme.key : theme.steel);
            rect(fill, pose, x + edge, y + edge, SLOT - 2 * edge, SLOT - 2 * edge, -.1f,
                    i == selected ? theme.action : theme.tint);
        }
        for (int i = 0; i < layout.count(); i++) {
            var offer = view.options().get(i);
            int x = layout.x(i), y = layout.y(i);
            boolean revive = offer.id().equals(id("revive"));
            Art art = revive ? revivalIcon(view, offer) : MenuArt.optionArt(offer);
            int size = i == selected ? 26 : 24;
            if (art == null && !offer.icon().equals(EMPTY)
                    && mc.getResourceManager().getResource(offer.icon()).isPresent())
                sprite(buffers, pose, offer.icon(), null, x + SLOT / 2, y + 15, size);
            else sprite(buffers, pose, atlas, art == null ? Art.ROSE : art, x + SLOT / 2, y + 15, size);
            if (revive) {
                mc.font.drawInBatch("+", x + 30, y + 4, UiTheme.SUCCESS, false, pose, buffers,
                        Font.DisplayMode.NORMAL, 0, LightTexture.FULL_BRIGHT);
            }
            String cost = Integer.toString(offer.price());
            int width = mc.font.width(cost);
            if (width <= 23) sprite(buffers, pose, atlas, Art.COIN, x + (SLOT - width) / 2 - 1, y + 32, 10);
            float shrink = Math.min(1f, (SLOT - 6f) / width);
            var price = new Matrix4f(pose).translate(x + SLOT / 2f + (width <= 23 ? 6 : 0), y + 32, 0)
                    .scale(shrink, shrink, 1);
            mc.font.drawInBatch(cost, -width / 2f, -4,
                    offer.enabled() ? theme.key : UiTheme.DANGER, false, price, buffers,
                    Font.DisplayMode.NORMAL, 0, LightTexture.FULL_BRIGHT);
        }
    }

    private static void rect(VertexConsumer out, Matrix4f pose, int x, int y, int w, int h, float z, int color) {
        out.addVertex(pose, x, y, z).setColor(color).setLight(LightTexture.FULL_BRIGHT);
        out.addVertex(pose, x, y + h, z).setColor(color).setLight(LightTexture.FULL_BRIGHT);
        out.addVertex(pose, x + w, y + h, z).setColor(color).setLight(LightTexture.FULL_BRIGHT);
        out.addVertex(pose, x + w, y, z).setColor(color).setLight(LightTexture.FULL_BRIGHT);
    }

    private static void sprite(MultiBufferSource buffers, Matrix4f pose, ResourceLocation texture, Art art,
                               int cx, int cy, int size) {
        var out = buffers.getBuffer(RenderType.text(texture));
        float u = art == null ? 0 : art.ordinal() % 8 / 8f, v = art == null ? 0 : art.ordinal() / 8 / 8f;
        float step = art == null ? 1 : 1 / 8f;
        int x = cx - size / 2, y = cy - size / 2;
        out.addVertex(pose, x, y, 0).setColor(-1).setUv(u, v).setLight(LightTexture.FULL_BRIGHT);
        out.addVertex(pose, x, y + size, 0).setColor(-1).setUv(u, v + step).setLight(LightTexture.FULL_BRIGHT);
        out.addVertex(pose, x + size, y + size, 0).setColor(-1).setUv(u + step, v + step).setLight(LightTexture.FULL_BRIGHT);
        out.addVertex(pose, x + size, y, 0).setColor(-1).setUv(u + step, v).setLight(LightTexture.FULL_BRIGHT);
    }
}
