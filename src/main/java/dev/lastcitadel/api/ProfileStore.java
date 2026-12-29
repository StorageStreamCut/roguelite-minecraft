package dev.lastcitadel.api;

import java.util.Set;
import java.util.UUID;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.EMPTY;

/** Only non-combat unlocks belong here. Recovery of the original player is separate. */
public interface ProfileStore {
    record Profile(Set<ResourceLocation> relics, Set<ResourceLocation> cosmetics,
                   Set<ResourceLocation> challenges, ResourceLocation worn) {
        public static final Profile NEW = new Profile(Set.of(), Set.of(), Set.of(), EMPTY);
        public Profile {
            relics = Set.copyOf(relics);
            cosmetics = Set.copyOf(cosmetics);
            challenges = Set.copyOf(challenges);
        }
    }
    Profile read(UUID player);
    void write(UUID player, Profile profile);
}
