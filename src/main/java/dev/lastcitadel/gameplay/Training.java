package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.ServerBridge;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.entity.player.PlayerInteractEvent;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.MarkerType.*;

/** Local aiming drill. Never issues items, modifies the world or persists progress. */
public final class Training {
    private record Visit(BlockPos origin, long next) {}
    private final Map<ServerPlayer, Visit> visits = new WeakHashMap<>();

    Training() { NeoForge.EVENT_BUS.register(this); }

    void arrive(ServerPlayer p, Marker marker) {
        if (marker.type() == SPAWN || marker.type() == TRAINING && !visits.containsKey(p)) {
            var origin = Court.pos(marker.at()).subtract(Court.marker(marker.type()));
            visits.put(p, new Visit(origin, 0));
        }
    }

    @SubscribeEvent public void changedWorld(PlayerEvent.PlayerChangedDimensionEvent event) {
        if (event.getEntity() instanceof ServerPlayer p && !id("arena").equals(event.getTo().location()))
            visits.remove(p);
    }

    @SubscribeEvent public void logout(PlayerEvent.PlayerLoggedOutEvent event) {
        if (event.getEntity() instanceof ServerPlayer p) visits.remove(p);
    }

    // Adventure mode suppresses block breaking. Use the normal use key with no special packet.
    @SubscribeEvent public void hit(PlayerInteractEvent.RightClickBlock event) {
        if (event.getHand() != InteractionHand.MAIN_HAND || !(event.getEntity() instanceof ServerPlayer p)) return;
        var visit = visits.get(p);
        if (visit == null || !p.isAlive() || p.isSpectator() || !p.getMainHandItem().isEmpty()
                || !id("arena").equals(p.level().dimension().location())
                || !Court.TARGETS.contains(event.getPos().subtract(visit.origin()))
                || ServerBridge.current(p).isPresent()) return;
        var level = p.serverLevel();
        event.setCancellationResult(InteractionResult.SUCCESS);
        event.setCanceled(true);
        if (level.getGameTime() < visit.next() || !level.getBlockState(event.getPos()).is(Blocks.TARGET)) return;
        var hit = aim(p, event.getPos());
        if (hit == null) return;
        visits.put(p, new Visit(visit.origin(), level.getGameTime() + 8));
        Vec3 at = hit.getLocation();
        int points = accuracy(at.subtract(Vec3.atCenterOf(hit.getBlockPos())));
        String text = switch (points) {
            case 3 -> "В яблочко!  3/3";
            case 2 -> "Близко к центру  2/3";
            default -> "У края  1/3";
        };
        p.displayClientMessage(Component.literal(text).withColor(points == 3 ? 0xFFDC94 : 0x92E3D0), true);
        level.playSound(null, event.getPos(), SoundEvents.WOOD_HIT, SoundSource.BLOCKS, .55f, .65f + points * .25f);
        level.sendParticles(ParticleTypes.CRIT, at.x + .05, at.y, at.z, points * 3, .04, .08, .08, .05);
    }

    static BlockHitResult aim(ServerPlayer p, BlockPos target) {
        // Score the server's own unobstructed ray, not the client-supplied contact point.
        // LivingEntity.pick interpolates head yaw, which can trail the current player rotation.
        Vec3 eye = p.getEyePosition();
        Vec3 end = eye.add(p.getLookAngle().scale(Math.min(4.5, p.blockInteractionRange())));
        var hit = p.level().clip(new ClipContext(eye, end, ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, p));
        if (hit.getType() != HitResult.Type.BLOCK || !target.equals(hit.getBlockPos())
                || hit.getDirection() != Direction.EAST) return null;
        return hit;
    }

    static int accuracy(Vec3 offset) {
        double radius = Math.max(Math.abs(offset.y), Math.abs(offset.z));
        return radius <= .125 ? 3 : radius <= .3125 ? 2 : 1;
    }

    void stop() {
        visits.clear();
        NeoForge.EVENT_BUS.unregister(this);
    }
}
