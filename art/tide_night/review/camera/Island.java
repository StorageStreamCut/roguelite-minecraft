package dev.lastcitadel.workshop;

import java.util.Comparator;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.ChunkPos;

/** Hold the QA-B02 footprint while the dev camera moves, just like A's transient room lease. */
final class Island {
    private static final TicketType<UUID> TICKET = TicketType.create("br05_review", Comparator.<UUID>naturalOrder());
    private static final UUID OWNER = UUID.randomUUID();
    private static final List<ChunkPos> FOOTPRINT = ChunkPos.rangeClosed(
            new ChunkPos(new BlockPos(-72,74,-143)), new ChunkPos(new BlockPos(71,169,48))).toList();
    private static int requested;
    private static boolean ready;

    static boolean warm(ServerLevel level) {
        if (ready) return true;
        var source = level.getChunkSource();
        if (requested < FOOTPRINT.size()) {
            int end = Math.min(requested + 10, FOOTPRINT.size());
            while (requested < end) source.addRegionTicket(TICKET, FOOTPRINT.get(requested++), 2, OWNER);
            return false;
        }
        for (var c : FOOTPRINT) {
            if (source.getChunkNow(c.x, c.z) == null || !level.isPositionEntityTicking(c.getWorldPosition()))
                return false;
        }
        System.out.println("BR05 READY ticking=" + requested);
        return ready = true;
    }

    static void release(ServerLevel level) {
        var source = level.getChunkSource();
        for (var cp : FOOTPRINT) source.removeRegionTicket(TICKET, cp, 2, OWNER);
        System.out.println("BR05 RELEASE " + FOOTPRINT.size());
    }

    private Island() {}
}
