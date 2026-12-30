package dev.lastcitadel.core.profile;

import java.io.IOException;
import java.nio.file.Path;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;

/** Exercise the real encoder and decoder without exposing the decoder in the public mod API. */
public final class ProfileFiles {
    private ProfileFiles() {}

    public static ProfileData reload(ProfileData profiles, Path file) throws IOException {
        var root = new CompoundTag();
        root.put("data", profiles.save(new CompoundTag(), null));
        NbtIo.writeCompressed(root, file);
        return ProfileData.decode(NbtIo.readCompressed(file, NbtAccounter.create(1 << 20)).getCompound("data"));
    }
}
