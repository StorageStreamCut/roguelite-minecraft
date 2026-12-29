package dev.lastcitadel.api;

import java.util.Optional;
import java.util.UUID;
import java.util.function.Function;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;

/** Server-side entry for gameplay events. A replaces the resolver on server start and clears it on stop. */
public final class ServerBridge {
    private static volatile Binding binding;
    private record Binding(MinecraftServer server, Function<UUID, Optional<RunContext>> resolve) {}
    private ServerBridge() {}
    public static void install(MinecraftServer server, Function<UUID, Optional<RunContext>> resolver) {
        binding = new Binding(server, resolver);
    }
    public static void clear() { binding = null; }
    public static Optional<RunContext> current(ServerPlayer player) {
        Binding b = binding;
        if (b == null || b.server() != player.server || !player.server.isSameThread()) return Optional.empty();
        return b.resolve().apply(player.getUUID());
    }
}
