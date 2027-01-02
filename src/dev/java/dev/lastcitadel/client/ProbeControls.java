package dev.lastcitadel.client;

import com.mojang.blaze3d.platform.InputConstants;
import dev.lastcitadel.LastCitadel;
import dev.lastcitadel.StationFocus;
import dev.lastcitadel.TidePortal;
import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.api.Contract.Result;
import java.util.ArrayDeque;
import java.util.Comparator;
import java.util.HashMap;
import java.util.Set;
import java.util.UUID;
import java.util.function.Predicate;
import net.minecraft.client.InputType;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Display.TextDisplay;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

/** Client-side input for the opt-in loopback probe. Uses only loaded blocks, visible labels and widgets. */
final class ProbeControls {
    private final Minecraft mc;
    private int strafe = 1;
    private BlockPos frontier;

    ProbeControls(Minecraft mc) { this.mc = mc; }

    void key(int code) {
        KeyMapping.click(InputConstants.Type.KEYSYM.getOrCreate(code));
    }

    // Only the foreground window consumes the menu and ability keys. Other test JVMs use the same
    // menu action and ability request, without activating a window or changing OS focus.
    private boolean background() {
        var server = mc.getCurrentServer();
        return Boolean.getBoolean("lastcitadel.probeBackground") && !mc.isWindowActive()
                && server != null && "127.0.0.1:25641".equals(server.ip);
    }

    boolean canOpenMenu() { return mc.isWindowActive() || background(); }

    void menu() {
        if (!background()) KeyMapping.click(ClientNetwork.MENU.getKey());
        else {
            LastCitadel.LOG.info("LC_TEST background menu");
            ClientNetwork.openMenu(mc);
        }
    }

    void bastion() {
        if (!background()) key(GLFW.GLFW_KEY_X);
        else if (mc.screen == null) {
            LastCitadel.LOG.info("LC_TEST background ability=1");
            ClientBridge.send(Verb.ABILITY, NONE, EMPTY, 1);
        }
    }

    boolean rejected(UUID request, Result result) {
        return mc.screen instanceof CitadelScreen screen && screen.notice.request().equals(request)
                && screen.notice.result() == result && !screen.notice.visible(screen.ticks).isBlank();
    }

    boolean disabled(String name) {
        return mc.screen != null && mc.screen.children().stream().anyMatch(widget ->
                widget instanceof AbstractButton button && !button.active && button.visible
                        && button.getMessage().getString().equals(name));
    }

    // Navigate the visible page, then simulate a snapshot rebuilding the same controls.
    // The next key must still operate on the original choice, even with duplicate labels or IDs.
    boolean tabAndRefresh(Predicate<AbstractButton> matches) {
        if (!(mc.screen instanceof CitadelScreen screen) || screen.children().stream().noneMatch(w ->
                w instanceof AbstractButton button && button.active && button.visible && matches.test(button))) return false;
        mc.setLastInputType(InputType.KEYBOARD_TAB);
        for (int i = 0; i <= screen.children().size(); i++) {
            screen.keyPressed(GLFW.GLFW_KEY_TAB, 0, 0);
            if (screen.getFocused() instanceof AbstractButton button && matches.test(button)) {
                screen.refreshControls();
                if (screen.getFocused() instanceof AbstractButton focused && matches.test(focused)) return true;
                throw new IllegalStateException("Lost focus after refresh: " + button.getMessage().getString());
            }
        }
        throw new IllegalStateException("Choice unreachable with Tab");
    }

    void verifyFocus() {
        if (!(mc.screen instanceof CitadelScreen screen) || !(screen.getFocused() instanceof AbstractButton button)
                || screen.children().stream().anyMatch(w ->
                        w instanceof AbstractButton other && other != button && other.isHoveredOrFocused()))
            throw new IllegalStateException("Missing or competing highlight after Tab");
    }

    boolean click(String name) {
        if (mc.screen == null) return false;
        for (var widget : mc.screen.children()) {
            if (widget instanceof AbstractButton button && button.active && button.visible
                    && button.getMessage().getString().equals(name)) {
                return mc.screen.mouseClicked(button.getX() + button.getWidth() / 2.0,
                        button.getY() + button.getHeight() / 2.0, 0);
            }
        }
        return false;
    }

    /** Aim the loopback player, then queue vanilla use on a later frame. No desktop input. */
    boolean inspectOffer(View view, Option offer) {
        if (mc.screen instanceof MerchantScreen card) {
            if (!card.getNarrationMessage().getString().startsWith(offer.name() + "."))
                throw new IllegalStateException("Reticle opened the wrong item");
            return true;
        }
        var anchor = MerchantShelf.merchant(mc, view);
        int index = view.options().indexOf(offer);
        if (mc.screen != null || anchor == null || index < 0) return false;
        stop();
        var slots = new ShelfLayout(view.options().size());
        double offset = (slots.x(index) + ShelfLayout.SLOT / 2.0 - slots.width() / 2.0) * slots.scale();
        double elevation = ShelfLayout.BOTTOM + (slots.height() - slots.y(index) - ShelfLayout.SLOT / 2.0) * slots.scale();
        var delta = anchor.position().add(0, elevation, 0).subtract(mc.player.getEyePosition());
        if (delta.horizontalDistance() <= Math.abs(offset)) return false;
        float yaw = (float) Math.toDegrees(Math.atan2(-delta.x, delta.z) + Math.asin(offset / delta.horizontalDistance()));
        float pitch = (float) -Math.toDegrees(Math.atan2(delta.y,
                Math.sqrt(delta.horizontalDistanceSqr() - offset * offset)));
        mc.player.setYRot(yaw);
        mc.player.setXRot(pitch);
        if (offer.equals(MerchantShelf.focusedOffer())) KeyMapping.click(mc.options.keyUse.getKey());
        return false;
    }

    void confirmBuy() {
        if (!click("Купить"))
            throw new IllegalStateException("Missing merchant purchase action");
    }

    void stop() {
        frontier = null;
        mc.options.keyUp.setDown(false);
        mc.options.keyLeft.setDown(false);
        mc.options.keyRight.setDown(false);
        mc.options.keyDown.setDown(false);
    }

    boolean lobbyGate(boolean use) {
        if (mc.screen != null) return false;
        if (!mc.level.dimension().location().equals(TidewatchLobby.DIMENSION))
            return !use || interact("Портал"); // Small fixture world.
        var at = TidewatchLobby.portal().at();
        var marker = new BlockPos(at.x(), at.y(), at.z());
        var player = mc.player;
        stop();
        if (!TidePortal.near(player, marker)) {
            aimAt(Vec3.atBottomCenterOf(waypoint(mc.level, player.blockPosition(), marker)).add(0, 1.5, 0));
            mc.options.keyUp.setDown(true);
            return false;
        }
        aimAt(TidePortal.centre(marker));
        if (!(mc.hitResult instanceof net.minecraft.world.phys.BlockHitResult hit)
                || !TidePortal.aimed(player, marker, hit)) return false;
        if (use) mc.gameMode.useItemOn(player, InteractionHand.MAIN_HAND, hit);
        return true;
    }

    boolean interact(String label) {
        if (mc.screen != null) return false;
        var p = mc.player;
        if (label.equals("Торговец") || label.equals("Выбор маршрута")) {
            var marker = label.equals("Торговец") ? StationFocus.MERCHANT : StationFocus.ROUTE;
            var target = mc.level.getEntitiesOfClass(Interaction.class, p.getBoundingBox().inflate(48),
                            marker::matches).stream()
                    .min(Comparator.comparingDouble(p::distanceToSqr)).orElse(null);
            return interact(target);
        }
        var name = mc.level.getEntitiesOfClass(TextDisplay.class, p.getBoundingBox().inflate(48)).stream()
                .filter(d -> d.textRenderState() != null && d.textRenderState().text().getString().equals("[" + label + "]"))
                .min(Comparator.comparingDouble(p::distanceToSqr)).orElse(null);
        if (name == null) return false;
        return interact(hit(name));
    }

    private Interaction hit(TextDisplay name) {
        return mc.level.getEntitiesOfClass(Interaction.class, name.getBoundingBox().inflate(.4, 2, .4)).stream()
                .min(Comparator.comparingDouble(name::distanceToSqr)).orElse(null);
    }

    Interaction objective(Set<UUID> activated, boolean central) {
        var goals = mc.level.getEntitiesOfClass(TextDisplay.class, mc.player.getBoundingBox().inflate(48)).stream()
                .filter(d -> d.textRenderState() != null && d.textRenderState().text().getString().equals("[Цель]"))
                .map(this::hit).filter(t -> t != null && !activated.contains(t.getUUID())).toList();
        return goals.stream().min(Comparator.comparingDouble(t -> central
                ? goals.stream().mapToDouble(t::distanceToSqr).sum() : mc.player.distanceToSqr(t))).orElse(null);
    }

    boolean interact(Interaction hit) {
        if (hit == null || !approach(hit, 2.4)) return false;
        mc.gameMode.interact(mc.player, hit, InteractionHand.MAIN_HAND);
        return true;
    }

    boolean enemyNearby() {
        return !mc.level.getEntitiesOfClass(Mob.class, mc.player.getBoundingBox().inflate(10),
                m -> m.isAlive() && BuiltInRegistries.ENTITY_TYPE.getKey(m.getType()).equals(id("revenant"))).isEmpty();
    }

    void melee(Mob target) {
        if (mc.screen != null || !approach(target, 2.85)) return;
        var p = mc.player;
        if (p.getAttackStrengthScale(.5f) >= .95f) {
            mc.gameMode.attack(p, target);
            p.swing(InteractionHand.MAIN_HAND);
        }
        // Keep moving across the telegraph, reversing at walls and gaps.
        Vec3 side = p.getLookAngle().cross(new Vec3(0, 1, 0)).normalize().scale(strafe);
        if (!clear(mc.level, BlockPos.containing(p.position().add(side)))) strafe = -strafe;
        mc.options.keyLeft.setDown(strafe < 0);
        mc.options.keyRight.setDown(strafe > 0);
        mc.options.keyDown.setDown(p.distanceToSqr(target) < 1.8 * 1.8);
        mc.options.keyUp.setDown(p.distanceToSqr(target) > 2.55 * 2.55);
    }

    boolean approach(Entity target, double reach) {
        stop();
        var p = mc.player;
        boolean close = p.distanceToSqr(target) <= reach * reach && p.hasLineOfSight(target);
        var aim = close ? target.position().add(0, target.getBbHeight() * .6, 0)
                : Vec3.atBottomCenterOf(waypoint(mc.level, p.blockPosition(), target.blockPosition())).add(0, 1.5, 0);
        aimAt(aim);
        mc.options.keyUp.setDown(!close);
        return close;
    }

    // The last room can be beyond the client's entity tracking range. Keep a destination
    // across frames so the driver does not turn around halfway down a long corridor.
    void explore() {
        if (mc.screen != null || mc.player.isSpectator()) { stop(); return; }
        var start = mc.player.blockPosition();
        if (frontier == null || start.equals(frontier) || !clear(mc.level, frontier)) {
            stop();
            frontier = waypoint(mc.level, start, null);
            if (start.equals(frontier)) return;
        }
        var step = waypoint(mc.level, start, frontier);
        if (start.equals(step)) { stop(); return; }
        aimAt(Vec3.atBottomCenterOf(step).add(0, 1.5, 0));
        mc.options.keyUp.setDown(true);
    }

    private void aimAt(Vec3 aim) {
        var p = mc.player;
        Vec3 delta = aim.subtract(p.getEyePosition());
        p.setYRot((float) Math.toDegrees(Math.atan2(-delta.x, delta.z)));
        p.setXRot((float) -Math.toDegrees(Math.atan2(delta.y, delta.horizontalDistance())));
    }

    // M1's templates have a level floor. Walk through connected doorways, regardless of rotation.
    // With no target return the furthest reachable tile in the loaded section of that floor.
    private static BlockPos waypoint(Level level, BlockPos start, BlockPos end) {
        var queue = new ArrayDeque<BlockPos>();
        var previous = new HashMap<BlockPos, BlockPos>();
        queue.add(start);
        previous.put(start, start);
        var last = start;
        while (!queue.isEmpty() && previous.size() < 4096) {
            var pos = queue.removeFirst();
            last = pos;
            if (pos.equals(end)) {
                while (!pos.equals(start) && !previous.get(pos).equals(start)) pos = previous.get(pos);
                return pos;
            }
            for (var side : Direction.Plane.HORIZONTAL) {
                var next = pos.relative(side);
                if (!previous.containsKey(next) && clear(level, next)) {
                    queue.addLast(next);
                    previous.put(next, pos);
                }
            }
        }
        return end == null ? last : start;
    }

    private static boolean clear(Level level, BlockPos at) {
        return level.isLoaded(at) && level.getBlockState(at.below()).isFaceSturdy(level, at.below(), Direction.UP)
                && level.getBlockState(at).getCollisionShape(level, at).isEmpty()
                && level.getBlockState(at.above()).getCollisionShape(level, at.above()).isEmpty();
    }
}
