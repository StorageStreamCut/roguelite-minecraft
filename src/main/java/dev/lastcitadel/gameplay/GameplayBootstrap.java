package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay;
import java.util.Optional;
import java.util.function.Supplier;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;

/** B owns this seam after M0. Register on the shared bus, return a per-server factory. */
public final class GameplayBootstrap {
    private GameplayBootstrap() {}
    public static Optional<Supplier<Gameplay>> register(IEventBus modBus, ModContainer container) {
        Armory.ITEMS.register(modBus);
        CitadelProps.register(modBus);
        CitadelArchitecture.register(modBus);
        InnMaterials.register(modBus);
        Tidewatch.register(modBus);
        TideGate.register(modBus);
        PracticeTarget.register(modBus);
        KnellMaterials.register(modBus);
        Revenant.register(modBus);
        Landmark.TYPES.register(modBus);
        SpellMark.TYPES.register(modBus);
        dev.lastcitadel.gameplay.tavern.Patron.TYPES.register(modBus);
        return Optional.of(KingdomGameplay::new);
    }
}
