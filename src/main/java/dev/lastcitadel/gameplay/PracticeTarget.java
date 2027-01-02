package dev.lastcitadel.gameplay;

import java.util.function.Supplier;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredRegister;
import static dev.lastcitadel.api.Contract.MOD_ID;

/** The visible model is the existing Tidewatch prop. Only the owner tracks this living hitbox. */
public final class PracticeTarget extends Mob {
    private static final DeferredRegister<EntityType<?>> TYPES =
            DeferredRegister.create(Registries.ENTITY_TYPE, MOD_ID);
    public static final Supplier<EntityType<PracticeTarget>> TYPE = TYPES.register("practice_target", () ->
            EntityType.Builder.<PracticeTarget>of(PracticeTarget::new, MobCategory.MISC).sized(1f, 1.94f)
                    .clientTrackingRange(3).noSave().noSummon().build(MOD_ID + ":practice_target"));
    private static final EntityDataAccessor<String> BOARD =
            SynchedEntityData.defineId(PracticeTarget.class, EntityDataSerializers.STRING);

    private PracticeSession session;
    private PracticeYard.Stand stand;
    private DamageSource resolving;

    static void register(IEventBus bus) {
        TYPES.register(bus);
        bus.addListener((EntityAttributeCreationEvent e) -> e.put(TYPE.get(), Mob.createMobAttributes()
                .add(Attributes.MAX_HEALTH, 512).add(Attributes.KNOCKBACK_RESISTANCE, 1)
                .add(Attributes.MOVEMENT_SPEED, 0).build()));
    }

    private PracticeTarget(EntityType<? extends PracticeTarget> type, Level level) {
        super(type, level);
        setNoAi(true);
        setSilent(true);
        setNoGravity(true);
        setPersistenceRequired();
        noPhysics = true;
    }

    PracticeTarget(PracticeSession owner, PracticeYard.Stand stand) {
        this(TYPE.get(), owner.actor.serverLevel());
        this.session = owner;
        this.stand = stand;
        setPos(stand.center());
        setHealth(getMaxHealth());
    }

    @Override protected void defineSynchedData(SynchedEntityData.Builder data) {
        super.defineSynchedData(data);
        data.define(BOARD, "");
    }

    public String board() { return entityData.get(BOARD); }
    void board(String lines) { entityData.set(BOARD, lines); }
    PracticeYard.Stand stand() { return stand; }
    boolean resolving(DamageSource source) { return source != null && resolving == source; }
    boolean attached(PracticeSession owner) {
        return owner == session && isAlive() && level() == owner.actor.level()
                && position().distanceToSqr(stand.center()) < .0001 && stand.present(owner.actor.serverLevel());
    }

    @Override public boolean broadcastToPlayer(ServerPlayer viewer) {
        return session != null && session.actor == viewer && super.broadcastToPlayer(viewer);
    }

    @Override protected InteractionResult mobInteract(Player player, InteractionHand hand) {
        if (hand != InteractionHand.MAIN_HAND || !player.isShiftKeyDown()) return InteractionResult.PASS;
        // Consume on both sides. Otherwise the client immediately fires the staff after a reset.
        if (level().isClientSide) return InteractionResult.SUCCESS;
        if (session == null || player != session.actor || !session.valid() || !session.pointingAt(this))
            return InteractionResult.FAIL;
        session.reset();
        return InteractionResult.CONSUME;
    }

    @Override public boolean hurt(DamageSource source, float amount) {
        if (session == null || resolving != null || !Float.isFinite(amount) || amount <= 0) return false;
        var hit = session.take(this, source);
        if (hit == null) return false;
        float before = getHealth();
        int oldWindow = invulnerableTime;
        if (hit.scripted()) invulnerableTime = 0;
        resolving = source;
        float actual;
        try {
            // Let Minecraft and NeoForge resolve the hit, including mitigation and cancellation.
            if (!super.hurt(source, amount * hit.multiplier())) return false;
            actual = before - getHealth();
        } finally {
            resolving = null;
            setHealth(getMaxHealth());
            if (hit.scripted()) invulnerableTime = Math.max(oldWindow, invulnerableTime);
        }
        if (!(actual > 0)) return false;
        session.confirm(this, hit, actual);
        return true;
    }

    /** Even a third-party damage multiplier cannot turn a drill into a kill. */
    @Override public void setHealth(float hp) { super.setHealth(Float.isFinite(hp) ? Math.max(1, hp) : 1); }
    @Override public boolean shouldBeSaved() { return false; }
    @Override public boolean shouldDropExperience() { return false; }
    @Override protected boolean shouldDropLoot() { return false; }
    @Override public boolean canBeAffected(MobEffectInstance effect) { return false; }
    @Override public boolean canBeSeenAsEnemy() { return false; }
    @Override public boolean canBeLeashed() { return false; }
    @Override public boolean isPushable() { return false; }
    @Override public boolean canBeHitByProjectile() { return false; }
    @Override protected boolean canRide(Entity vehicle) { return false; }
    @Override protected boolean canAddPassenger(Entity rider) { return false; }
    @Override public void knockback(double force, double x, double z) {}
}
