package dev.lastcitadel.core;

import com.mojang.logging.LogUtils;
import dev.lastcitadel.api.Contract.Result;
import dev.lastcitadel.api.Contract.Verb;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.core.profile.PlayerReturn;
import dev.lastcitadel.core.run.RunEngine;
import dev.lastcitadel.gameplay.PracticeRange;
import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import java.util.function.Function;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;

/** One instance per server. The Loan itself is the revocable capability passed to B. */
final class PracticeLoans implements RunEngine.Practice {
    private final MinecraftServer server;
    private final Function<ServerPlayer, Marker> placed;
    private final PracticeRange range;
    private final Map<UUID, Loan> issued = new HashMap<>();
    private final Map<UUID, Long> retryAfter = new HashMap<>();

    PracticeLoans(MinecraftServer server, Function<ServerPlayer, Marker> placed, PracticeRange range) {
        this.server = server;
        this.placed = placed;
        this.range = range;
    }

    static boolean inside(Marker marker, Vec3 feet) {
        var origin = marker.at();
        double x = feet.x - origin.x(), y = feet.y - origin.y(), z = feet.z - origin.z();
        return x >= -9 && x < 4 && y >= -1 && y < 4 && z >= -6 && z < 7;
    }

    private boolean available(ServerPlayer p, Marker marker) {
        return marker != null && inside(marker, p.position()) && p.server == server && server.isSameThread()
                && server.getPlayerList().getPlayer(p.getUUID()) == p && p.connection != null
                && p.connection.isAcceptingMessages() && p.connection.player == p && PlayerReturn.pending(p)
                && p.isAlive() && !p.isRemoved() && p.gameMode.getGameModeForPlayer() == GameType.ADVENTURE
                && p.containerMenu == p.inventoryMenu && p.inventoryMenu.getCarried().isEmpty()
                && p.inventoryMenu.getCraftSlots().isEmpty();
    }

    private final class Loan implements BooleanSupplier {
        final ServerPlayer owner;
        final Marker marker;
        final BooleanSupplier eligible;
        final PracticeInventory inventory;

        Loan(ServerPlayer owner, Marker marker, BooleanSupplier eligible, PracticeRange.Kit kit) {
            this.owner = owner;
            this.marker = marker;
            this.eligible = eligible;
            inventory = new PracticeInventory(owner, kit);
        }

        @Override public boolean getAsBoolean() {
            return issued.get(owner.getUUID()) == this && placed.apply(owner) == marker
                    && available(owner, marker) && eligible.getAsBoolean() && inventory.intact();
        }
    }

    @Override public void update(UUID id, ResourceLocation role, BooleanSupplier eligible) {
        if (range == null) return;
        var current = issued.get(id);
        if (current != null) {
            // B may have independently closed (a stand disappeared, a dimension changed, etc.).
            if (!current.getAsBoolean() || range.report(current.owner).isEmpty()) close(id);
            return;
        }
        var player = server.getPlayerList().getPlayer(id);
        if (player == null) return;
        var marker = placed.apply(player);
        if (!available(player, marker) || !eligible.getAsBoolean()) {
            retryAfter.remove(id);
            return;
        }
        // A missing stand must not swap and sync the player's entire inventory on every tick.
        long now = player.level().getGameTime();
        if (now < retryAfter.getOrDefault(id, 0L)) return;
        retryAfter.remove(id);
        var kit = PracticeRange.kit(role).orElse(null);
        if (kit == null) return;
        var loan = new Loan(player, marker, eligible, kit);
        issued.put(id, loan);
        boolean opened = false;
        try {
            loan.inventory.issue();
            opened = range.open(player, marker, role, loan);
        } catch (RuntimeException error) {
            LogUtils.getLogger().error("Cannot open Last Citadel practice for {}", id, error);
        } finally {
            if (!opened && issued.get(id) == loan) {
                close(id);
                retryAfter.put(id, now + 20);
            }
        }
    }

    @Override public void close(UUID id) {
        retryAfter.remove(id);
        // Remove first. Nested events, old callbacks and a second close cannot replay the snapshot.
        var loan = issued.remove(id);
        if (loan == null) return;
        try {
            range.close(loan.owner);
        } finally {
            loan.inventory.restore();
        }
    }

    void close(ServerPlayer player) {
        var loan = issued.get(player.getUUID());
        if (loan != null && loan.owner == player) close(player.getUUID());
    }

    @Override public Result act(UUID id, Verb verb, int slot) {
        var loan = issued.get(id);
        if (loan == null || !loan.getAsBoolean() || range.report(loan.owner).isEmpty()) return Result.WRONG_PHASE;
        boolean accepted = switch (verb) {
            case ABILITY -> range.ability(loan.owner, slot);
            case WEAPON -> loan.inventory.select(slot);
            default -> false;
        };
        return accepted ? Result.OK : Result.UNAVAILABLE;
    }

    private boolean live(ServerPlayer player) {
        var loan = issued.get(player.getUUID());
        return loan != null && loan.owner == player && loan.getAsBoolean();
    }

    boolean permitsAttack(ServerPlayer player, Entity target) {
        return live(player) && range.permitsAttack(player, target);
    }

    boolean permitsDamage(ServerPlayer player, Entity target, DamageSource source) {
        return live(player) && range.permitsDamage(player, target, source);
    }

    boolean owns(ServerPlayer player, Entity target) {
        return live(player) && range.owns(player, target);
    }
}
