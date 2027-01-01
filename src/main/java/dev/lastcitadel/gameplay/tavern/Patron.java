package dev.lastcitadel.gameplay.tavern;

import java.util.function.Supplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.registries.DeferredRegister;
import static dev.lastcitadel.api.Contract.MOD_ID;

/** A real, non-intercepting resident. Vanilla entity tracking delivers the current state to
 * late joiners. No changes to A's intent/view protocol, no hitbox stealing station clicks. */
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
    @Override public boolean isPickable() { return false; }
    @Override public boolean isPushable() { return false; }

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
