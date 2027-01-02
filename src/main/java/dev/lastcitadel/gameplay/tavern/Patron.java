package dev.lastcitadel.gameplay.tavern;

import java.util.function.Supplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.projectile.ProjectileUtil;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.registries.DeferredRegister;
import static dev.lastcitadel.api.Contract.MOD_ID;
import static dev.lastcitadel.api.Contract.id;

/** The tracked resident itself is the target. No extra Interaction entity, packet or station. */
public final class Patron extends Entity {
    public static final DeferredRegister<EntityType<?>> TYPES = DeferredRegister.create(Registries.ENTITY_TYPE, MOD_ID);
    public static final Supplier<EntityType<Patron>> TYPE = TYPES.register("copper_star_resident", () ->
            EntityType.Builder.<Patron>of(Patron::new, MobCategory.MISC).sized(.64f, 1.94f)
                    .clientTrackingRange(5).updateInterval(3).noSummon().noSave().build(MOD_ID + ":copper_star_resident"));
    private static final EntityDataAccessor<Integer> ROLE = SynchedEntityData.defineId(Patron.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<CompoundTag> MOVE = SynchedEntityData.defineId(Patron.class, EntityDataSerializers.COMPOUND_TAG);
    private static final EntityDataAccessor<CompoundTag> ACT = SynchedEntityData.defineId(Patron.class, EntityDataSerializers.COMPOUND_TAG);

    private Role role = Role.HOLT;
    private Motion motion = Motion.rest(FloorPlan.Place.COUNTER, 0);
    private Gesture gesture = Gesture.NONE;

    private Patron(EntityType<? extends Patron> type, Level level) {
        super(type, level);
        noPhysics = true;
        setInvulnerable(true);
        setNoGravity(true);
    }

    @Override protected void defineSynchedData(SynchedEntityData.Builder data) {
        data.define(ROLE, 0);
        data.define(MOVE, new CompoundTag());
        data.define(ACT, new CompoundTag());
    }

    @Override public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (key == ROLE) role = Role.values()[entityData.get(ROLE)];
        if (key == MOVE) motion = Motion.unpack(entityData.get(MOVE));
        if (key == ACT) gesture = Gesture.unpack(entityData.get(ACT));
    }

    @Override protected void readAdditionalSaveData(CompoundTag tag) {}
    @Override protected void addAdditionalSaveData(CompoundTag tag) {}
    @Override public boolean isPickable() { return isAlive(); }
    @Override public boolean canBeHitByProjectile() { return false; }
    @Override public boolean isAttackable() { return false; }
    @Override public boolean isPushable() { return false; }

    private static double reach(Player player) { return Math.min(3, player.entityInteractionRange()); }

    /** Shared hover and continuation checks. A card does not require holding the crosshair still. */
    public boolean availableTo(Player player) {
        if (player.level() != level() || !id("tidewatch").equals(level().dimension().location())
                || !isAlive() || isInvisibleTo(player) || !player.isAlive() || player.isSpectator()
                || player.isSleeping() || player.isRemoved() || !getUUID().equals(role.uuid)) return false;
        Vec3 eye = player.getEyePosition();
        double range = reach(player);
        return range > 0 && getBoundingBox().distanceToSqr(eye) < range * range
                && clear(player, eye, position().add(0, 1.45, 0), ClipContext.Block.COLLIDER);
    }

    private boolean clear(Player player, Vec3 eye, Vec3 point, ClipContext.Block type) {
        return level().clip(new ClipContext(eye, point, type, ClipContext.Fluid.NONE, player)).getType()
                == HitResult.Type.MISS;
    }

    /** Ignore the client-supplied hit vector. Repeat the vanilla first-hit pick on the server. */
    private boolean targetedBy(ServerPlayer player) {
        if (!availableTo(player)) return false;
        Vec3 eye = player.getEyePosition();
        double range = reach(player);
        Vec3 delta = player.getLookAngle().scale(range);
        var hit = ProjectileUtil.getEntityHitResult(player, eye, eye.add(delta),
                player.getBoundingBox().expandTowards(delta).inflate(1),
                e -> !e.isSpectator() && e.isPickable(), range * range);
        return hit != null && hit.getEntity() == this && eye.closerThan(hit.getLocation(), range)
                && clear(player, eye, hit.getLocation(), ClipContext.Block.OUTLINE);
    }

    @Override public InteractionResult interactAt(Player player, Vec3 ignored, InteractionHand hand) {
        // Consume the specific interaction on both sides. No fallback interact() or second hand.
        if (hand == InteractionHand.MAIN_HAND && player instanceof ServerPlayer sender
                && sender.server.isSameThread() && sender.containerMenu == sender.inventoryMenu
                && targetedBy(sender)) CopperStar.talk(sender, this);
        return InteractionResult.CONSUME;
    }

    public Role role() { return role; }
    public Motion motion() { return motion; }
    public Gesture gesture() { return gesture; }

    static Patron spawn(ServerLevel level, Routine actor, long now) {
        var p = new Patron(TYPE.get(), level);
        p.setUUID(actor.role.uuid);
        p.entityData.set(ROLE, actor.role.ordinal());
        p.sync(actor, now);
        return level.addFreshEntity(p) ? p : null;
    }

    private Motion sentMotion;
    private Gesture sentGesture;

    void sync(Routine actor, long now) {
        if (sentMotion != actor.motion) {
            entityData.set(MOVE, actor.motion.pack());
            sentMotion = actor.motion;
        }
        if (sentGesture != actor.gesture) {
            entityData.set(ACT, actor.gesture.pack());
            sentGesture = actor.gesture;
        }
        var point = actor.feet(now);
        if (!point.equals(position())) setPos(point);
        setYRot(motion.facing(role, now));
    }
}
