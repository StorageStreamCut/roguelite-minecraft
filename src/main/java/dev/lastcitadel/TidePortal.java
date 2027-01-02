package dev.lastcitadel;

import dev.lastcitadel.gameplay.TideGate;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/** Shared sight lines for the Tidewatch station. Server callers also check the occupied lease. */
public final class TidePortal {
    public static final double MAX_REACH = 4.5;
    private TidePortal() {}

    public static boolean intact(Level level, BlockPos marker) {
        BlockPos key = TideGate.anchor(marker);
        return level.dimension().location().equals(TidewatchLobby.DIMENSION)
                && level.isLoaded(key) && level.getBlockEntity(key) instanceof TideGate.Heart heart
                && !heart.isRemoved() && heart.getLevel() == level && heart.getBlockPos().equals(key)
                && heart.getType().isValid(level.getBlockState(key));
    }

    private static double reach(Player player) {
        return Math.min(MAX_REACH, player.blockInteractionRange());
    }

    private static BlockHitResult clip(Player player, Vec3 end) {
        return player.level().clip(new ClipContext(player.getEyePosition(), end, ClipContext.Block.OUTLINE,
                ClipContext.Fluid.NONE, player));
    }

    public static Vec3 centre(BlockPos marker) {
        return Vec3.atBottomCenterOf(marker).add(0, TideGate.CENTRE, -2.5);
    }

    /** The front surface is half a block south of the wall's block centre. */
    public static boolean visible(Player player, BlockPos marker, double range) {
        var eye = player.getEyePosition();
        var centre = centre(marker);
        if (!player.isAlive() || player.isSpectator() || eye.z <= centre.z || !intact(player.level(), marker)
                || player.distanceToSqr(Vec3.atBottomCenterOf(marker)) > range * range) return false;
        // A visible point at eye height also works on the steps. Do not require continuous aiming.
        var closest = new Vec3(centre.x, Math.max(marker.getY(), eye.y), centre.z);
        return sees(player, marker, closest, range) || sees(player, marker, centre, range);
    }

    private static boolean sees(Player player, BlockPos marker, Vec3 point, double range) {
        if (player.getEyePosition().distanceToSqr(point) > range * range) return false;
        return TideGate.targets(player.level(), marker, clip(player, point.add(0, 0, -.01)));
    }

    public static boolean near(Player player, BlockPos marker) {
        return visible(player, marker, reach(player)) || aimed(player, marker, null);
    }

    /** The event supplies only a cell and face to compare. Its claimed point is never authoritative. */
    public static boolean aimed(Player player, BlockPos marker, BlockHitResult claimed) {
        double limit = reach(player);
        if (!player.isAlive() || player.isSpectator() || !(limit > 0)
                || player.distanceToSqr(Vec3.atBottomCenterOf(marker)) > MAX_REACH * MAX_REACH
                || !intact(player.level(), marker)) return false;
        var eye = player.getEyePosition();
        var hit = clip(player, eye.add(player.getViewVector(1).scale(limit)));
        return (claimed == null || sameFace(claimed, hit)) && eye.distanceToSqr(hit.getLocation()) <= limit * limit
                && TideGate.targets(player.level(), marker, hit);
    }

    static boolean sameFace(BlockHitResult claimed, BlockHitResult hit) {
        return hit.getType() == HitResult.Type.BLOCK && !hit.isInside()
                && claimed.getType() == HitResult.Type.BLOCK && !claimed.isInside()
                && claimed.getDirection() == Direction.SOUTH && hit.getDirection() == claimed.getDirection()
                && hit.getBlockPos().equals(claimed.getBlockPos());
    }
}
