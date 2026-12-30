package dev.lastcitadel.client;

import dev.lastcitadel.api.Contract.Option;
import java.util.UUID;
import net.minecraft.resources.ResourceLocation;

// All revive offers share the same ID. The recipient distinguishes their buttons.
record ChoiceKey(ResourceLocation id, UUID target) {
    static ChoiceKey of(Option option) {
        return new ChoiceKey(option.id(), option.target());
    }
}
