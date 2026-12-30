package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import java.util.Locale;
import java.util.function.Supplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.*;
import net.minecraft.world.entity.*;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.registries.DeferredRegister;
import static dev.lastcitadel.api.Contract.MOD_ID;

/** Visual only. A owns the Interaction target, checks, menu and transaction. */
public final class Landmark extends Entity {
    // States local to BREACH. Wave gates have no interaction target or collision.
    public static final int OPEN = 0, SEALED = 1, SUMMONING = 2, WAVE_GATE = 3;

    public enum Form {
        CHEST_BRONZE, CHEST_SILVER, CHEST_GOLD, SANCTUM, OBELISK, BREACH;
        public String model() { return name().toLowerCase(Locale.ROOT); }
    }

    static final DeferredRegister<EntityType<?>> TYPES = DeferredRegister.create(Registries.ENTITY_TYPE, MOD_ID);
    public static final Supplier<EntityType<Landmark>> TYPE = TYPES.register("landmark", () ->
            EntityType.Builder.<Landmark>of(Landmark::new, MobCategory.MISC).sized(.9f,1.3f)
                    .clientTrackingRange(6).noSummon().noSave().build(MOD_ID + ":landmark"));
    private static final EntityDataAccessor<Integer> FORM = SynchedEntityData.defineId(Landmark.class,EntityDataSerializers.INT);
    private static final EntityDataAccessor<Integer> STATE = SynchedEntityData.defineId(Landmark.class,EntityDataSerializers.INT);

    private Landmark(EntityType<? extends Landmark> type, Level level) {
        super(type,level);
        noPhysics = true;
        setInvulnerable(true);
    }

    @Override protected void defineSynchedData(SynchedEntityData.Builder data) {
        data.define(FORM,0);
        data.define(STATE,0);
    }
    @Override protected void readAdditionalSaveData(CompoundTag tag) {}
    @Override protected void addAdditionalSaveData(CompoundTag tag) {}

    public Form form() { return Form.values()[entityData.get(FORM)]; }
    public int state() { return entityData.get(STATE); }
    void state(int state) { entityData.set(STATE,state); }

    static Landmark place(RunContext node, Marker marker, Form form) {
        var level = node.level().orElseThrow();
        var model = new Landmark(TYPE.get(),level);
        model.entityData.set(FORM,form.ordinal());
        model.setPos(Dungeon.feet(marker));
        if (node.bind(model) && level.addFreshEntity(model)) return model;
        model.discard();
        return null;
    }
}
