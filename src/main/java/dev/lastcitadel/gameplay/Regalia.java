package dev.lastcitadel.gameplay;

import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.Gameplay.ChallengeDef;
import dev.lastcitadel.api.Gameplay.Display;
import dev.lastcitadel.api.ProfileStore.Profile;
import dev.lastcitadel.api.ServerBridge;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.tick.PlayerTickEvent;
import org.joml.Vector3f;
import static dev.lastcitadel.api.Contract.*;

/** A stores unlocks, decides challenge outcomes and authorizes wear. Only ephemeral visuals live here. */
public final class Regalia {
    static final Display DAWN = display("dawn_wreath", "Венец рассвета",
            "Золотые искры над головой в цитадели. Награда за поход без смертей.");
    static final Display WAKE = display("pilgrim_trail", "След паломника",
            "Бирюзовые искры за спиной в цитадели. Награда за обход торговцев.");
    static final List<Display> COSMETICS = List.of(DAWN, WAKE);
    static final List<ChallengeDef> CHALLENGES = List.of(
            new ChallengeDef(display("no_deaths", "Без смертей",
                    "Одолейте Короля без единой смерти в отряде. Награда — Венец рассвета."), DAWN.id()),
            new ChallengeDef(display("no_merchants", "Без торговцев",
                    "Победите Короля, не входя в узел торговца. Награда — След паломника."), WAKE.id()));
    private static final ResourceLocation ARENA = id("arena");
    private static final DustParticleOptions EMBER = new DustParticleOptions(new Vector3f(1, .68f, .22f), .68f);
    private static final DustParticleOptions JADE = new DustParticleOptions(new Vector3f(.15f, .90f, .78f), .78f);
    private final Map<ServerPlayer, ResourceLocation> worn = new WeakHashMap<>();

    Regalia() { NeoForge.EVENT_BUS.register(this); }

    private static Display display(String path, String name, String description) {
        return new Display(id(path), name, description, id("textures/gui/" + path + ".png"));
    }

    static ResourceLocation selection(Profile profile) {
        return profile.cosmetics().contains(profile.worn()) && known(profile.worn()) ? profile.worn() : EMPTY;
    }

    private static boolean known(ResourceLocation key) {
        return DAWN.id().equals(key) || WAKE.id().equals(key);
    }

    void visit(ServerPlayer player, Marker marker, Profile profile) {
        wear(player, selection(profile));
        if (marker.type() == MarkerType.RELICS && !profile.relics().isEmpty()) {
            var p = marker.at();
            player.serverLevel().sendParticles(EMBER, p.x()+.5, p.y()+1.8, p.z()+.5, 12, .45, .2, .45, 0);
        }
    }

    void wear(ServerPlayer player, ResourceLocation key) {
        if (known(key)) worn.put(player, key);
        else worn.remove(player);
    }

    @SubscribeEvent public void onTick(PlayerTickEvent.Post event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || worn.isEmpty()) return;
        var key = worn.get(player);
        if (key == null) return;
        var level = player.serverLevel();
        if (!ARENA.equals(level.dimension().location()) && !TidewatchLobby.DIMENSION.equals(level.dimension().location())) {
            worn.remove(player);
            return;
        }
        // No visual clutter in encounters and no particles revealing spectators.
        if (player.tickCount % 5 != 0 || !player.isAlive() || player.isSpectator()
                || player.isInvisible() || ServerBridge.current(player).isPresent()) return;
        double angle = player.tickCount * .09;
        for (int i = 0; i < 3; i++, angle += 2*Math.PI/3) {
            double radius = key.equals(DAWN.id()) ? .34 : .18;
            double x = player.getX() + radius * Math.cos(angle);
            double z = player.getZ() + radius * Math.sin(angle);
            if (key.equals(DAWN.id())) {
                level.sendParticles(EMBER, x, player.getY()+player.getBbHeight()+.28, z, 1, 0, 0, 0, 0);
            } else {
                var back = player.getForward().multiply(.5,0,.5);
                level.sendParticles(JADE, x-back.x, player.getY()+.1+.08*i, z-back.z, 1, 0, 0, 0, 0);
            }
        }
    }

    void stop() {
        worn.clear();
        NeoForge.EVENT_BUS.unregister(this);
    }
}
