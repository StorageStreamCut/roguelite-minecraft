package dev.lastcitadel.core.instance;

import com.mojang.logging.LogUtils;
import dev.lastcitadel.core.instance.Plans.Box;
import dev.lastcitadel.core.instance.Plans.Plan;
import dev.lastcitadel.core.run.Platform.Status;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Iterator;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Blocks;
import static dev.lastcitadel.core.instance.RoomPlacement.pos;

/** Transient tickets keep the entire encounter ticking, including mobs out of player range. */
public final class RoomLease {
    private static final TicketType<UUID> TICKET = TicketType.create("lastcitadel_room", Comparator.<UUID>naturalOrder());
    private static final int ENTITY_TICKING = 2;
    private static final int CLEAR_BATCH = 2048;
    private final ServerLevel level;
    private final UUID ticket = UUID.randomUUID();
    private final List<Box> boxes;
    private final List<ChunkPos> chunks;
    private final RoomPlacement placement;
    private final boolean permanent;
    private int requested;
    private boolean loaded;
    private boolean touched;
    private boolean releasing;
    private boolean closed;
    private boolean quarantined;
    private long loadingSince;
    private Status status = Status.PREPARING;
    private int clearing;
    private Iterator<BlockPos> blocks = java.util.Collections.emptyIterator();

    public RoomLease(ServerLevel level, Plan plan, long seed) {
        this(level, plan.rooms().stream().map(Plans::bounds).toList(), new RoomPlacement(level, plan, seed));
    }

    /** Resume only the teardown of boxes recorded by this mod in the previous session. */
    static RoomLease recover(ServerLevel level, List<Box> boxes) {
        var lease = new RoomLease(level, boxes, null);
        lease.touched = true;
        lease.release();
        return lease;
    }

    private RoomLease(ServerLevel level, List<Box> boxes, RoomPlacement placement) {
        this.level = level;
        this.boxes = List.copyOf(boxes);
        this.placement = placement;
        permanent = level.dimension().equals(MinecraftPlatform.TIDEWATCH);
        if (permanent && placement == null) throw new IllegalArgumentException("Cannot clear the authored lobby");
        var unique = new LinkedHashSet<ChunkPos>();
        for (var box : boxes) {
            var min = new ChunkPos(pos(box.min()));
            var max = new ChunkPos(pos(box.max()).offset(-1, -1, -1));
            ChunkPos.rangeClosed(min, max).forEach(unique::add);
        }
        chunks = new ArrayList<>(unique);
    }

    public Status status() { return status; }
    boolean permanent() { return permanent; }
    boolean working() { return !closed && (releasing || status == Status.PREPARING); }
    boolean quarantined() { return quarantined; }
    void quarantine() {
        quarantined = true;
        status = Status.FAILED;
        closeTickets();
    }
    public boolean closed() { return closed; }
    public int tickets() { return requested; }
    public boolean safe(BlockPos p) { return !releasing && status == Status.READY && placement.safe(p); }
    public boolean contains(BlockPos p) { return !releasing && status == Status.READY && placement.contains(p); }

    private boolean ready() {
        if (loaded) return true;
        // Chunk generation is asynchronous. Multiple slices can run within one tick and
        // GameTestServer advances without a 50 ms tick delay. Never count polls as time.
        if (requested == 0) loadingSince = System.nanoTime();
        if (System.nanoTime() - loadingSince > java.util.concurrent.TimeUnit.MINUTES.toNanos(2))
            throw new IllegalStateException("Timed out loading room chunks " + chunks);
        var source = level.getChunkSource();
        if (requested < chunks.size()) {
            source.addRegionTicket(TICKET, chunks.get(requested), ENTITY_TICKING, ticket);
            requested++;
            return false;
        }
        for (var cp : chunks) {
            if (source.getChunkNow(cp.x, cp.z) == null || !level.isPositionEntityTicking(cp.getWorldPosition()))
                return false;
        }
        loaded = true;
        return true;
    }

    /** Run only from the server thread. Each call issues one ticket or advances one bounded batch. */
    public void step() {
        if (closed || !releasing && status != Status.PREPARING) return;
        if (!level.getServer().isSameThread()) throw new IllegalStateException("Off-thread lease");
        if (!ready()) return;
        if (releasing) {
            clearStep();
            return;
        }
        try {
            touched = true;
            if (placement.step()) status = Status.READY;
        } catch (RuntimeException problem) {
            status = Status.FAILED;
            LogUtils.getLogger().warn("Last Citadel rejected room plan {} at {}", ticket, boxes.getFirst().min(), problem);
        }
    }

    public void release() {
        if (releasing || closed) return;
        releasing = true;
        if (!touched || permanent) closeTickets();
    }

    private void clearStep() {
        for (int i = 0; i < CLEAR_BATCH; i++) {
            if (!blocks.hasNext()) {
                if (clearing == boxes.size()) {
                    closeTickets();
                    return;
                }
                var box = boxes.get(clearing++);
                blocks = BlockPos.betweenClosed(pos(box.min()), pos(box.max()).offset(-1, -1, -1)).iterator();
            }
            var p = blocks.next();
            if (!level.isEmptyBlock(p)) level.setBlock(p, Blocks.AIR.defaultBlockState(), RoomPlacement.FLAGS);
        }
    }

    /** At shutdown the ledger retains any unfinished teardown for the next server start. */
    void closeTickets() {
        var source = level.getChunkSource();
        for (int i = 0; i < requested; i++)
            source.removeRegionTicket(TICKET, chunks.get(i), ENTITY_TICKING, ticket);
        requested = 0;
        closed = true;
    }
}
