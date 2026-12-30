package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.RunContext;
import java.util.UUID;
import java.util.function.Supplier;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.*;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.*;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.*;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.neoforge.event.entity.EntityAttributeCreationEvent;
import net.neoforged.neoforge.registries.DeferredRegister;
import static dev.lastcitadel.api.Contract.MOD_ID;
import static dev.lastcitadel.gameplay.Bestiary.*;

/** An arena-owned body. Vanilla navigation and collisions, no ambient AI, drops, XP or saved spawns. */
public final class Revenant extends PathfinderMob {
    private static final DeferredRegister<EntityType<?>> TYPES = DeferredRegister.create(Registries.ENTITY_TYPE, MOD_ID);
    public static final Supplier<EntityType<Revenant>> TYPE = TYPES.register("revenant", () ->
            EntityType.Builder.<Revenant>of(Revenant::new, MobCategory.MISC).sized(.65f,1.95f)
                    .clientTrackingRange(9).noSummon().noSave().build(MOD_ID + ":revenant"));
    private static final EntityDataAccessor<Integer> FORM = SynchedEntityData.defineId(Revenant.class,EntityDataSerializers.INT);
    private static final EntityDataAccessor<CompoundTag> DISPLAY = SynchedEntityData.defineId(Revenant.class,EntityDataSerializers.COMPOUND_TAG);
    public static final double GUARD_COSINE = .35;
    public enum Guard { DOWN, RAISED, EXPOSED }
    private Guard guard = Guard.DOWN;
    private Threat threat;
    private long controlledUntil;
    private boolean frozen;
    private long altarStart;
    private int altarTicks;
    // At most one expiry for each of the four members of the owning arena.
    private final CompoundTag orders = new CompoundTag();
    private RunContext arena;
    private Affix affix = Affix.NONE;
    Skirmish ai;
    float healthFloor;

    static void register(IEventBus bus) {
        TYPES.register(bus);
        bus.addListener((EntityAttributeCreationEvent e) -> e.put(TYPE.get(),
                Mob.createMobAttributes().add(Attributes.ATTACK_DAMAGE,1).add(Attributes.FOLLOW_RANGE,DATA.aggro())
                        .add(Attributes.KNOCKBACK_RESISTANCE,.4).build()));
    }

    private Revenant(EntityType<? extends Revenant> type, Level level) { super(type,level); }

    @Override protected void defineSynchedData(SynchedEntityData.Builder data) {
        super.defineSynchedData(data);
        data.define(FORM,0);
        data.define(DISPLAY,new CompoundTag());
    }

    @Override protected EntityDimensions getDefaultDimensions(Pose pose) {
        return entityData != null && kind()==Kind.MIMIC ? EntityDimensions.scalable(1.05f,1.67f) : super.getDefaultDimensions(pose);
    }

    @Override public void onSyncedDataUpdated(EntityDataAccessor<?> key) {
        super.onSyncedDataUpdated(key);
        if (key==FORM) refreshDimensions();
        if (key==DISPLAY && level().isClientSide()) {
            var display = entityData.get(DISPLAY);
            threat = Threat.decode(display);
            affix = readAffix(display);
            guard = display.getBoolean("guard") ? Guard.RAISED
                    : display.getBoolean("exposed") ? Guard.EXPOSED : Guard.DOWN;
        }
    }

    public Guard guard() { return guard; }

    @Override public void tick() {
        super.tick();
        if (ai == null || !isAlive() || kind() != Kind.KNIGHT && kind() != Kind.SHIELD) return;
        var next = ai.guard();
        if (guard != next) {
            guard = next;
            publishDisplay();
        }
    }

    public Kind kind() { return Kind.values()[entityData.get(FORM)]; }
    public boolean windingUp() { return threat != null; }
    public Threat threat() { return threat; }
    void warn(Threat next) {
        threat = next;
        publishDisplay();
    }

    void order(UUID player, long until) {
        if (arena == null || !arena.members().contains(player)) return;
        if (until == 0) orders.remove(player.toString());
        else orders.putLong(player.toString(), until);
        publishDisplay();
    }

    public boolean markedFor(UUID player, long tick) {
        var display = entityData.get(DISPLAY);
        return display.contains("orders") && display.getCompound("orders").getLong(player.toString()) > tick;
    }

    // Separate from a threat: normal siege blows hurt only the altar.
    void altarStrike(int ticks) {
        if (ticks == 0 && altarTicks == 0) return;
        altarStart = level().getGameTime();
        altarTicks = ticks;
        publishDisplay();
    }

    public float altarProgress(float partial) {
        var data = entityData.get(DISPLAY);
        int ticks = data.getInt("altarTicks");
        if (ticks <= 0) return 0;
        return Math.clamp((level().getGameTime() - data.getLong("altarStart") + partial) / ticks,0f,1f);
    }

    void control(long until, boolean frost) {
        controlledUntil = until;
        frozen = frost;
        publishDisplay();
    }

    public boolean controlled(long now) {
        return entityData.get(DISPLAY).getLong("controlUntil") > now;
    }

    public boolean frostControl() { return entityData.get(DISPLAY).getBoolean("frost"); }

    private void publishDisplay() {
        var display = threat == null ? new CompoundTag() : threat.encode();
        if (controlledUntil > level().getGameTime()) {
            display.putLong("controlUntil",controlledUntil);
            display.putBoolean("frost",frozen);
        }
        if (guard == Guard.RAISED) display.putBoolean("guard",true);
        if (guard == Guard.EXPOSED) display.putBoolean("exposed",true);
        if (!orders.isEmpty()) display.put("orders", orders.copy());
        if (altarTicks > 0) {
            display.putLong("altarStart",altarStart);
            display.putInt("altarTicks",altarTicks);
        }
        if (affix != Affix.NONE) display.putString("affix", affix.name());
        entityData.set(DISPLAY, display);
    }

    static Affix readAffix(CompoundTag display) {
        String name = display.getString("affix");
        for (var value : Affix.values()) if (value.name().equals(name)) return value;
        return Affix.NONE;
    }

    public Affix affix() { return affix; }

    static Revenant spawn(RunContext node, Vec3 point, Kind kind, Affix affix) {
        if (!node.active() || node.level().isEmpty()) return null;
        var level = node.level().orElseThrow();
        var body = new Revenant(TYPE.get(),level);
        body.entityData.set(FORM,kind.ordinal());
        body.moveTo(point.x,point.y,point.z,90,0);
        var floor = body.blockPosition().below();
        if (!level.hasChunkAt(floor) || !level.getBlockState(floor).isSolidRender(level, floor)
                || !level.noCollision(body) || level.containsAnyLiquid(body.getBoundingBox())
                || !level.getEntities(body,body.getBoundingBox(),e -> e instanceof LivingEntity && e.isAlive()).isEmpty())
            return null;
        body.arena = node;
        body.affix = affix;
        if (affix != Affix.NONE) body.warn(null);
        body.ai = new Skirmish(body,node);
        body.setPersistenceRequired();
        body.setCustomName(affix == Affix.NONE ? Component.literal(kind.title) :
                Component.literal("✦ " + affix.title + " · " + kind.title).withStyle(ChatFormatting.GOLD));
        body.setCustomNameVisible(affix != Affix.NONE);
        body.getAttribute(Attributes.MAX_HEALTH).setBaseValue(health(kind,affix,node.stage(),node.difficulty(),node.partySize()));
        body.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(kind.stats().speed());
        if (kind == Kind.KNIGHT || kind == Kind.KING)
            body.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(.95);
        body.setHealth(body.getMaxHealth());
        if (node.bind(body) && level.addFreshEntity(body)) return body;
        body.discard();
        return null;
    }

    boolean present() {
        return !isRemoved() && arena != null && arena.owns(getUUID())
                && arena.level().filter(level -> level == level() && level.getEntity(getUUID()) == this).isPresent();
    }

    @Override public boolean hurt(DamageSource source, float amount) {
        if (arena == null || !arena.active() || !present() || !(source.getEntity() instanceof ServerPlayer p)
                || !arena.alive(p.getUUID()) || p.level() != level() || arena.player(p.getUUID()).orElse(null) != p)
            return false;
        if (ai.blocks(p)) {
            level().playSound(null,blockPosition(),SoundEvents.SHIELD_BLOCK,SoundSource.HOSTILE,.75f,.85f);
            arena.level().orElseThrow().sendParticles(ParticleTypes.CRIT,getX(),getY()+1,getZ(),5,.25,.4,.25,.05);
            amount *= 1 - DATA.blockFraction();
        } else if (kind() == Kind.KNIGHT && ai.recovering()) amount *= DATA.vulnerability();
        return amount > 0 && super.hurt(source,amount);
    }

    @Override protected boolean shouldDropLoot() { return false; }
    @Override public boolean removeWhenFarAway(double distance) { return false; }
}
