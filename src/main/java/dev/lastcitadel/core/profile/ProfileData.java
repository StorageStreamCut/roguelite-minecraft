package dev.lastcitadel.core.profile;

import dev.lastcitadel.api.ProfileStore;
import java.nio.file.Files;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Map;
import java.util.Objects;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.HolderLookup;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraft.world.level.storage.LevelResource;
import static dev.lastcitadel.api.Contract.EMPTY;

/** Overworld-wide collection. Never contains the ordinary inventory, combat state or a wallet. */
public final class ProfileData extends SavedData implements ProfileStore {
    private static final String FILE = "lastcitadel_profiles";
    private static final int VERSION = 1;
    private static final int MAX_IDS = 4096;
    private final Map<UUID, Profile> profiles = new HashMap<>();

    public static ProfileData open(MinecraftServer server) {
        var storage = server.overworld().getDataStorage();
        var factory = new Factory<>(ProfileData::new, (tag, provider) -> decode(tag));
        var existing = storage.get(factory, FILE);
        if (existing != null) return existing;
        // DimensionDataStorage also returns null after a failed read. Never replace such a file.
        var path = server.getWorldPath(LevelResource.ROOT).resolve("data/" + FILE + ".dat");
        if (!Files.notExists(path)) throw new IllegalStateException("Cannot read " + path + ". Preserve it for recovery.");
        var created = new ProfileData();
        storage.set(FILE, created);
        return created;
    }

    @Override public Profile read(UUID player) { return profiles.getOrDefault(player, Profile.NEW); }

    @Override public void write(UUID player, Profile profile) {
        Objects.requireNonNull(player);
        check(profile);
        if (profile.equals(read(player))) return;
        profiles.put(player, profile);
        setDirty();
    }

    private static void check(Profile p) {
        if (p.relics().size() > MAX_IDS || p.cosmetics().size() > MAX_IDS || p.challenges().size() > MAX_IDS
                || !EMPTY.equals(p.worn()) && !p.cosmetics().contains(p.worn()))
            throw new IllegalArgumentException("Invalid Last Citadel collection or equipped cosmetic");
    }

    static ProfileData decode(CompoundTag root) {
        if (!root.contains("version", Tag.TAG_INT) || root.getInt("version") != VERSION)
            throw new IllegalArgumentException("Unsupported Last Citadel profile version " + root.get("version"));
        if (!root.contains("players", Tag.TAG_COMPOUND)) throw new IllegalArgumentException("Missing players");
        var data = new ProfileData();
        var players = root.getCompound("players");
        for (String key : players.getAllKeys()) {
            UUID id = UUID.fromString(key);
            var entry = players.getCompound(key);
            var p = new Profile(ids(entry, "relics"), ids(entry, "cosmetics"), ids(entry, "challenges"),
                    parse(entry.getString("worn")));
            check(p);
            if (!key.equals(id.toString()) || data.profiles.put(id, p) != null)
                throw new IllegalArgumentException("Invalid player identifier " + key);
        }
        return data;
    }

    private static ResourceLocation parse(String value) {
        var id = ResourceLocation.tryParse(value);
        if (id == null || !id.toString().equals(value)) throw new IllegalArgumentException("Invalid profile ID " + value);
        return id;
    }

    private static Set<ResourceLocation> ids(CompoundTag tag, String name) {
        if (!(tag.get(name) instanceof ListTag list) || list.size() > MAX_IDS)
            throw new IllegalArgumentException("Missing or excessive " + name);
        var ids = new HashSet<ResourceLocation>();
        for (Tag item : list) {
            if (!(item instanceof StringTag) || !ids.add(parse(item.getAsString())))
                throw new IllegalArgumentException("Invalid or duplicate " + name);
        }
        return ids;
    }

    private static ListTag encode(Set<ResourceLocation> ids) {
        var list = new ListTag();
        ids.stream().sorted().forEach(id -> list.add(StringTag.valueOf(id.toString())));
        return list;
    }

    @Override public CompoundTag save(CompoundTag root, HolderLookup.Provider provider) {
        root.putInt("version", VERSION);
        var players = new CompoundTag();
        profiles.forEach((id, p) -> {
            var entry = new CompoundTag();
            entry.put("relics", encode(p.relics()));
            entry.put("cosmetics", encode(p.cosmetics()));
            entry.put("challenges", encode(p.challenges()));
            entry.putString("worn", p.worn().toString());
            players.put(id.toString(), entry);
        });
        root.put("players", players);
        return root;
    }
}
