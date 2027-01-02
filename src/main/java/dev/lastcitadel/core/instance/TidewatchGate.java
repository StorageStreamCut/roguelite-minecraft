package dev.lastcitadel.core.instance;

import dev.lastcitadel.TidePortal;
import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.gameplay.TideGate;
import java.util.BitSet;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import static dev.lastcitadel.api.Contract.id;
import static dev.lastcitadel.core.instance.RoomPlacement.pos;

/** QA-B02 delta.json, 4a2966b. External MCA saves never pass through the template conversion. */
final class TidewatchGate {
    private TidewatchGate() {}

    static BlockPos marker() { return pos(TidewatchLobby.portal().at()); }

    /** Only for a new island from the bundled B-R01 template. Require all 49 original tiles. */
    static void prepareSeed(CompoundTag template) {
        BlockPos key = TideGate.anchor(marker()).subtract(pos(TidewatchLobby.origin()));
        var palette = template.getList("palette", Tag.TAG_COMPOUND);
        var blocks = template.getList("blocks", Tag.TAG_COMPOUND);
        int back = palette.size();
        var tiles = new BitSet(49);
        for (int i = 0; i < blocks.size(); i++) {
            var cell = blocks.getCompound(i);
            var p = cell.getList("pos", Tag.TAG_INT);
            if (p.getInt(2) != key.getZ()) continue;
            int x = p.getInt(0) - key.getX(), y = p.getInt(1) - key.getY();
            if (Math.abs(x) > 3 || Math.abs(y) > 3) continue;
            int tile = (3 - y) * 7 + x + 3;
            var old = palette.getCompound(cell.getInt("state"));
            var props = old.getCompound("Properties");
            if (tiles.get(tile) || cell.contains("nbt") || !"lastcitadel:tide_kingdom".equals(old.getString("Name"))
                    || !"south".equals(props.getString("facing")) || !Integer.toString(tile).equals(props.getString("tile")))
                throw new IllegalArgumentException("Invalid B-R01 portal tile " + tile);
            tiles.set(tile);
            cell.putInt("state", x == 0 && y == 0 ? back + 1 : back);
        }
        if (tiles.cardinality() != 49) throw new IllegalArgumentException("Incomplete B-R01 mosaic");
        for (String name : new String[]{"tide_gate_back", "tide_gate"}) {
            var state = new CompoundTag();
            state.putString("Name", id(name).toString());
            palette.add(state);
        }
    }

    /** Validate the actual blocks after the chunks have become entity-ticking, before admitting players. */
    static void verify(ServerLevel level) {
        var marker = marker();
        var key = TideGate.anchor(marker);
        if (!TidePortal.intact(level, marker))
            throw new IllegalStateException("Missing TideGate.Heart at " + key + ". Install QA-B02 in a fresh save");
        var back = id("tide_gate_back");
        for (int x = -3; x <= 3; x++) for (int y = -3; y <= 3; y++) {
            if (x == 0 && y == 0) continue;
            var cell = key.offset(x, y, 0);
            if (!back.equals(BuiltInRegistries.BLOCK.getKey(level.getBlockState(cell).getBlock()))
                    || level.getBlockEntity(cell) != null)
                throw new IllegalStateException("Invalid Tidewatch-A backing cell " + cell);
        }
    }
}
