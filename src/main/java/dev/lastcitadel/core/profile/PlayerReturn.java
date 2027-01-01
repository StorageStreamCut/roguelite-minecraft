package dev.lastcitadel.core.profile;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.registries.Registries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.protocol.game.ClientboundSetCarriedItemPacket;
import net.minecraft.network.protocol.game.ClientboundSetExperiencePacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;

/**
 * The return ticket travels in the same vanilla player save as the temporary inventory. After
 * a crash either both are present or neither is. It is never part of a reward or a client DTO.
 */
public final class PlayerReturn {
    private static final String KEY = "lastcitadel:return";
    private static final int VERSION = 1;
    private PlayerReturn() {}

    public static boolean pending(ServerPlayer p) { return p.getPersistentData().contains(KEY); }

    public static boolean begin(ServerPlayer p) {
        if (pending(p) || p.isRemoved() || !p.isAlive() || p.isSleeping() || p.isPassenger() || p.isVehicle()
                || p.isFallFlying() || p.isSpectator() || p.containerMenu != p.inventoryMenu
                || !p.inventoryMenu.getCarried().isEmpty() || !p.inventoryMenu.getCraftSlots().isEmpty()) return false;
        var tag = new CompoundTag();
        tag.putInt("version", VERSION);
        tag.putUUID("owner", p.getUUID());
        tag.putString("world", p.level().dimension().location().toString());
        tag.putDouble("x", p.getX());
        tag.putDouble("y", p.getY());
        tag.putDouble("z", p.getZ());
        tag.putFloat("yaw", p.getYRot());
        tag.putFloat("pitch", p.getXRot());
        tag.putInt("mode", p.gameMode.getGameModeForPlayer().getId());
        tag.putBoolean("flying", p.getAbilities().flying);
        tag.put("items", p.getInventory().save(new ListTag()));
        tag.putInt("slot", p.getInventory().selected);
        tag.putInt("level", p.experienceLevel);
        tag.putInt("xp", p.totalExperience);
        tag.putFloat("progress", p.experienceProgress);
        tag.putFloat("health", p.getHealth());
        tag.putFloat("absorption", p.getAbsorptionAmount());
        tag.putInt("air", p.getAirSupply());
        tag.putInt("fire", p.getRemainingFireTicks());
        tag.putInt("frozen", p.getTicksFrozen());
        tag.putFloat("fall", p.fallDistance);
        p.getFoodData().addAdditionalSaveData(tag);
        var effects = new ListTag();
        p.getActiveEffects().forEach(effect -> effects.add(effect.save()));
        tag.put("effects", effects);
        p.getPersistentData().put(KEY, tag);
        return true;
    }

    /** A reconnect creates a new ServerPlayer, even when rejoining an active room directly. */
    public static void resume(ServerPlayer p) {
        if (!pending(p)) throw new IllegalStateException("Missing Last Citadel return data");
        CitadelFood.suspend(p);
    }

    /** Normally death is intercepted. Preserve the ticket if Minecraft does replace the entity. */
    public static void respawn(ServerPlayer previous, ServerPlayer next) {
        if (!pending(previous) || !previous.getUUID().equals(next.getUUID())) return;
        next.getPersistentData().put(KEY, previous.getPersistentData().getCompound(KEY).copy());
        resume(next);
    }

    /** Only clear local run state when we have the original. Never touch ender storage or other attachments. */
    public static void resetForLobby(ServerPlayer p) {
        resume(p);
        clear(p);
        p.setGameMode(GameType.ADVENTURE);
        p.getAbilities().flying = false;
        p.onUpdateAbilities();
        p.getInventory().selected = 0;
        p.experienceLevel = p.totalExperience = 0;
        p.experienceProgress = 0;
        p.setHealth(p.getMaxHealth());
        p.setAirSupply(p.getMaxAirSupply());
        sync(p);
    }

    private static void clear(ServerPlayer p) {
        p.setCamera(p);
        p.stopRiding();
        p.stopUsingItem();
        if (p.containerMenu != p.inventoryMenu) p.closeContainer();
        p.inventoryMenu.setCarried(net.minecraft.world.item.ItemStack.EMPTY);
        p.inventoryMenu.clearCraftingContent();
        p.getInventory().clearContent();
        p.removeAllEffects();
        p.setAbsorptionAmount(0);
        p.clearFire();
        p.setTicksFrozen(0);
        p.setDeltaMovement(Vec3.ZERO);
        p.resetFallDistance();
    }

    private static void sync(ServerPlayer p) {
        p.getInventory().setChanged();
        p.inventoryMenu.sendAllDataToRemote();
        p.connection.send(new ClientboundSetCarriedItemPacket(p.getInventory().selected));
        p.connection.send(new ClientboundSetExperiencePacket(p.experienceProgress, p.totalExperience, p.experienceLevel));
    }

    private static ListTag list(CompoundTag root, String field) {
        if (root.get(field) instanceof ListTag list && (list.isEmpty() || list.getElementType() == Tag.TAG_COMPOUND))
            return list;
        throw new IllegalStateException("Invalid return field " + field);
    }

    /** Decode before mutating anything. A missing dimension or a removed mod must not erase the backup. */
    public static void restore(ServerPlayer p) {
        if (!pending(p)) return;
        var tag = p.getPersistentData().getCompound(KEY);
        if (tag.getInt("version") != VERSION || !p.getUUID().equals(tag.getUUID("owner")))
            throw new IllegalStateException("Unknown Last Citadel return record for " + p.getUUID());
        var world = ResourceKey.create(Registries.DIMENSION, ResourceLocation.parse(tag.getString("world")));
        ServerLevel destination = p.server.getLevel(world);
        if (destination == null) throw new IllegalStateException("Missing return dimension " + world.location());
        var saved = list(tag, "items");
        var inventory = new Inventory(p);
        inventory.load(saved);
        if (inventory.save(new ListTag()).size() != saved.size())
            throw new IllegalStateException("Missing or unreadable item in Last Citadel return data");
        var effects = new ArrayList<MobEffectInstance>();
        for (var entry : list(tag, "effects")) {
            var effect = MobEffectInstance.load((CompoundTag) entry);
            if (effect == null) throw new IllegalStateException("Unreadable effect in Last Citadel return data");
            effects.add(effect);
        }
        for (String key : List.of("x", "y", "z", "yaw", "pitch", "mode", "health", "slot", "xp", "level",
                "progress", "absorption", "air", "fire", "frozen", "fall", "flying",
                "foodLevel", "foodSaturationLevel", "foodExhaustionLevel", "foodTickTimer"))
            if (!tag.contains(key, Tag.TAG_ANY_NUMERIC) || !Double.isFinite(tag.getDouble(key)))
                throw new IllegalStateException("Invalid Last Citadel return field " + key);
        int slot = tag.getInt("slot");
        var mode = GameType.byId(tag.getInt("mode"));
        if (!Inventory.isHotbarSlot(slot) || mode.getId() != tag.getInt("mode") || tag.getFloat("health") <= 0)
            throw new IllegalStateException("Invalid Last Citadel player state");
        clear(p);
        p.teleportTo(destination, tag.getDouble("x"), tag.getDouble("y"), tag.getDouble("z"),
                tag.getFloat("yaw"), tag.getFloat("pitch"));
        if (p.level() != destination) throw new IllegalStateException("Return teleport refused");
        p.setGameMode(mode);
        p.getAbilities().flying = tag.getBoolean("flying");
        p.onUpdateAbilities();
        p.getInventory().replaceWith(inventory);
        p.getInventory().selected = slot;
        p.experienceLevel = tag.getInt("level");
        p.totalExperience = tag.getInt("xp");
        p.experienceProgress = tag.getFloat("progress");
        CitadelFood.restore(p, tag);
        effects.forEach(p::addEffect);
        p.setHealth(tag.getFloat("health"));
        p.setAbsorptionAmount(tag.getFloat("absorption"));
        p.setAirSupply(tag.getInt("air"));
        p.setRemainingFireTicks(tag.getInt("fire"));
        p.setTicksFrozen(tag.getInt("frozen"));
        p.fallDistance = tag.getFloat("fall");
        sync(p);
        p.getPersistentData().remove(KEY);
    }
}
