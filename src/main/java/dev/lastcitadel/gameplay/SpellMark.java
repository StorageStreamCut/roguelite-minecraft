package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.RunContext;
import java.util.function.Supplier;
import net.minecraft.core.registries.Registries;
import net.neoforged.neoforge.registries.DeferredRegister;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import static dev.lastcitadel.api.Contract.MOD_ID;

/** Visual companion of a server field. Never a source of damage, healing or timing decisions. */
public final class SpellMark extends Entity {
    public enum Kind {
        METEOR, SANCTUARY, RIFT, FIRE;

        int period() {
            return switch (this) {
                case SANCTUARY, FIRE -> 20;
                case RIFT -> Gear.SETTINGS.riftPeriod();
                case METEOR -> throw new IllegalStateException("A meteor has a single impact");
            };
        }
    }

    static final DeferredRegister<EntityType<?>> TYPES = DeferredRegister.create(Registries.ENTITY_TYPE, MOD_ID);
    public static final Supplier<EntityType<SpellMark>> TYPE = TYPES.register("spell_mark", () ->
            EntityType.Builder.<SpellMark>of(SpellMark::new, MobCategory.MISC).sized(.1f,.1f)
                    .clientTrackingRange(5).noSummon().noSave().build(MOD_ID + ":spell_mark"));
    private static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(SpellMark.class, EntityDataSerializers.INT);
    private static final EntityDataAccessor<Float> RADIUS = SynchedEntityData.defineId(SpellMark.class, EntityDataSerializers.FLOAT);
    private static final EntityDataAccessor<Long> START = SynchedEntityData.defineId(SpellMark.class, EntityDataSerializers.LONG);
    private static final EntityDataAccessor<Integer> DURATION = SynchedEntityData.defineId(SpellMark.class, EntityDataSerializers.INT);

    private SpellMark(EntityType<? extends SpellMark> type, Level level) {
        super(type, level);
        noPhysics = true;
        setInvulnerable(true);
    }

    @Override protected void defineSynchedData(SynchedEntityData.Builder data) {
        data.define(KIND, 0);
        data.define(RADIUS, 0f);
        data.define(START, 0L);
        data.define(DURATION, 1);
    }
    @Override protected void readAdditionalSaveData(CompoundTag tag) {}
    @Override protected void addAdditionalSaveData(CompoundTag tag) {}

    public Kind kind() { return Kind.values()[entityData.get(KIND)]; }
    public float radius() { return entityData.get(RADIUS); }
    public float progress(long tick, float partial) {
        return Math.clamp(((tick - entityData.get(START)) + partial) / entityData.get(DURATION), 0f, 1f);
    }

    public float pulse(long tick, float partial) {
        if (kind() == Kind.METEOR) return 0;
        int period = kind().period();
        long age = Math.max(0, tick - entityData.get(START));
        return ((age % period) + partial) / period;
    }

    static SpellMark place(RunContext node, Kind kind, Vec3 point, float radius, long start, int duration) {
        var level = node.level().orElseThrow();
        var mark = new SpellMark(TYPE.get(), level);
        mark.setPos(point);
        mark.entityData.set(KIND, kind.ordinal());
        mark.entityData.set(RADIUS, radius);
        mark.entityData.set(START, start);
        mark.entityData.set(DURATION, duration);
        if (!node.bind(mark) || !level.addFreshEntity(mark)) mark.discard();
        return mark;
    }
}
