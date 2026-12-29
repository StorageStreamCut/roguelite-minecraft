package dev.lastcitadel.core.instance;

import dev.lastcitadel.api.WorldContentManifest.Point;
import dev.lastcitadel.core.instance.Plans.Box;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.IntArrayTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.storage.LevelResource;

/** Records only the exact boxes to remove on restart, never an active run or a player. */
final class AreaLedger extends SavedData {
    private static final String FILE = "lastcitadel_areas";
    private static final int VERSION = 1;
    private static final int SPACING = 1024;
    private final Map<Integer, List<Box>> occupied = new HashMap<>();

    static Point origin(int slot) {
        if (slot < 0 || slot > 32) throw new IllegalArgumentException("Invalid area slot " + slot);
        return new Point(slot * SPACING, 80, 0);
    }

    static AreaLedger open(MinecraftServer server) {
        var storage = server.overworld().getDataStorage();
        var factory = new Factory<>(AreaLedger::new, (tag, provider) -> decode(tag));
        var existing = storage.get(factory, FILE);
        if (existing != null) return existing;
        var path = server.getWorldPath(LevelResource.ROOT).resolve("data/" + FILE + ".dat");
        if (!Files.notExists(path)) throw new IllegalStateException("Unreadable area ledger " + path);
        var created = new AreaLedger();
        storage.set(FILE, created);
        return created;
    }

    Map<Integer, List<Box>> entries() { return Map.copyOf(occupied); }

    void claim(int slot, Plans.Plan plan) {
        record(slot, plan.rooms().stream().map(Plans::bounds).toList());
        setDirty();
    }

    private void record(int slot, List<Box> boxes) {
        var base = origin(slot);
        if (boxes.isEmpty() || boxes.size() > (slot == 0 ? 1 : 7))
            throw new IllegalArgumentException("Invalid room count at slot " + slot);
        int limit = slot == 0 ? 128 : 64;
        for (var box : boxes) {
            var a = box.min();
            var b = box.max();
            if (a.x() < base.x() - Plans.RADIUS || b.x() > base.x() + Plans.RADIUS
                    || a.z() < -Plans.RADIUS || b.z() > Plans.RADIUS || a.y() < 1 || b.y() > 256
                    || a.x() >= b.x() || a.y() >= b.y() || a.z() >= b.z()
                    || b.x() - a.x() > limit || b.z() - a.z() > limit || b.y() - a.y() > 48)
                throw new IllegalArgumentException("Area outside its slot " + slot);
        }
        if (occupied.putIfAbsent(slot, List.copyOf(boxes)) != null)
            throw new IllegalStateException("Area already in use " + slot);
    }

    void forget(int slot) {
        if (occupied.remove(slot) != null) setDirty();
    }

    static AreaLedger decode(CompoundTag root) {
        if (root.getInt("version") != VERSION || !root.contains("areas", Tag.TAG_COMPOUND))
            throw new IllegalArgumentException("Unsupported or damaged Last Citadel area ledger");
        var result = new AreaLedger();
        var areas = root.getCompound("areas");
        for (var key : areas.getAllKeys()) {
            var boxes = new ArrayList<Box>();
            for (var entry : areas.getList(key, Tag.TAG_INT_ARRAY)) {
                int[] v = ((IntArrayTag) entry).getAsIntArray();
                if (v.length != 6) throw new IllegalArgumentException("Malformed area " + key);
                boxes.add(new Box(new Point(v[0], v[1], v[2]), new Point(v[3], v[4], v[5])));
            }
            result.record(Integer.parseInt(key), boxes);
        }
        return result;
    }

    @Override public CompoundTag save(CompoundTag root, HolderLookup.Provider provider) {
        root.putInt("version", VERSION);
        var areas = new CompoundTag();
        occupied.forEach((slot, boxes) -> {
            var entries = new ListTag();
            for (var box : boxes) {
                var min = box.min();
                var max = box.max();
                entries.add(new IntArrayTag(new int[] { min.x(), min.y(), min.z(), max.x(), max.y(), max.z() }));
            }
            areas.put(Integer.toString(slot), entries);
        });
        root.put("areas", areas);
        return root;
    }
}
