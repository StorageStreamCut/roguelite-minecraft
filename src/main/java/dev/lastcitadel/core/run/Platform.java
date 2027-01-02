package dev.lastcitadel.core.run;

import dev.lastcitadel.api.Contract.*;
import dev.lastcitadel.api.WorldContentManifest;
import dev.lastcitadel.api.WorldContentManifest.*;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;

/** Minecraft operations behind one server-thread boundary. A reserved arena owns its cleanup. */
public interface Platform {
    enum Status { PREPARING, READY, FAILED }
    enum Entry { APPROACH, NODE }
    interface Arena {
        Status status();
        List<PlacedRoom> rooms();
        boolean move(UUID member, Life life);
        boolean near(UUID member, MarkerType marker);
        boolean bind(Entity entity);
        boolean owns(UUID entityId);
        boolean present(UUID entityId);
        /** Living mobs bound by this arena's handler at the end of init. */
        Set<UUID> mobs();
        void marketExit();
        void portals(Set<UUID> members);
        void closePortals();
        void release();
    }

    Optional<ServerLevel> level();
    Optional<ServerPlayer> player(UUID id);
    void publish(UUID id, View view);
    boolean enter(UUID id);
    void lobby(UUID id);
    void exit(UUID id);
    void spectator(UUID id);
    boolean nearLobby(UUID id, MarkerType type);
    Optional<Arena> reserve(UUID runId, int node, long seed, NodeType kind, WorldContentManifest manifest, Entry entry);
    long nextSeed();
}
