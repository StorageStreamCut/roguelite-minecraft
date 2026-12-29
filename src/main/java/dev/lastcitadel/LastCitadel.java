package dev.lastcitadel;

import com.mojang.logging.LogUtils;
import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.core.net.Payloads;
import dev.lastcitadel.gameplay.GameplayBootstrap;
import java.util.List;
import java.util.Optional;
import java.util.function.Supplier;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLLoader;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import org.slf4j.Logger;
import static dev.lastcitadel.api.Contract.*;

@Mod(MOD_ID)
public final class LastCitadel {
    public static final Logger LOG = LogUtils.getLogger();
    private final Optional<Supplier<Gameplay>> factory;
    private Gameplay content;

    public LastCitadel(IEventBus modBus, ModContainer container) {
        var bindings = GameplayBootstrap.register(modBus, container);
        if (bindings.isEmpty() && !FMLLoader.isProduction() && Boolean.getBoolean("lastcitadel.fixture")) {
            bindings = Optional.of(LastCitadel::fixture);
        }
        factory = bindings;
        modBus.addListener((net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent e) ->
                Payloads.register(e, this::handle));
        NeoForge.EVENT_BUS.addListener(this::started);
        NeoForge.EVENT_BUS.addListener(this::stopping);
    }

    private static Gameplay fixture() {
        try {
            return (Gameplay) Class.forName("dev.lastcitadel.fixture.FixtureGameplay").getConstructor().newInstance();
        } catch (ReflectiveOperationException ex) {
            throw new IllegalStateException("Dev fixture missing from run configuration", ex);
        }
    }
    private void started(ServerStartedEvent event) {
        content = factory.map(Supplier::get).orElse(null);
        LOG.info("Last Citadel protocol {} gameplay {}", PROTOCOL, content == null ? "unbound" : content.getClass().getName());
    }
    private void stopping(ServerStoppingEvent event) {
        if (content != null) content.stop();
        content = null;
    }
    private void handle(ServerPlayer player, Intent intent) {
        if (!player.server.isSameThread()) throw new IllegalStateException("Invalid server thread");
        var id = player.getUUID();
        var member = new Member(id, player.getGameProfile().getName(), EMPTY, false, true, Life.ALIVE,
                CombatSnapshot.EMPTY_COMBAT);
        var party = new PartySnapshot(id, id, KINGDOM, Difficulty.NORMAL, List.of(member), List.of());
        Payloads.send(player, new View(intent.requestId(), 1, party, RunSnapshot.LOBBY, Panel.NONE,
                intent.verb() == Verb.SYNC ? Result.OK : Result.UNAVAILABLE, "", List.of()));
        LOG.debug("Last Citadel {} snapshot sent", intent.verb());
    }
}
