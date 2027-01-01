package dev.lastcitadel;

import com.mojang.logging.LogUtils;
import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.core.ServerSession;
import dev.lastcitadel.core.instance.MinecraftPlatform;
import dev.lastcitadel.core.net.Payloads;
import dev.lastcitadel.core.profile.PlayerReturn;
import dev.lastcitadel.gameplay.GameplayBootstrap;
import java.io.IOException;
import java.util.List;
import java.util.Optional;
import java.util.function.Supplier;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.IEventBus;
import net.neoforged.fml.ModContainer;
import net.neoforged.fml.common.Mod;
import net.neoforged.fml.loading.FMLLoader;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.EntityJoinLevelEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStartedEvent;
import net.neoforged.neoforge.event.server.ServerStoppingEvent;
import org.slf4j.Logger;
import static dev.lastcitadel.api.Contract.*;

@Mod(MOD_ID)
public final class LastCitadel {
    public static final Logger LOG = LogUtils.getLogger();
    private final Optional<Supplier<Gameplay>> factory;
    private final boolean shortRun;
    private ServerSession session;

    public LastCitadel(IEventBus modBus, ModContainer container) {
        var bindings = GameplayBootstrap.register(modBus, container);
        boolean dev = !FMLLoader.isProduction();
        boolean fixture = bindings.isEmpty() && dev && Boolean.getBoolean("lastcitadel.fixture");
        factory = fixture ? Optional.of(LastCitadel::fixture) : bindings;
        shortRun = fixture || dev && Boolean.getBoolean("lastcitadel.shortRun");
        modBus.addListener((net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent e) ->
                Payloads.register(e, this::handle));
        NeoForge.EVENT_BUS.addListener(this::started);
        NeoForge.EVENT_BUS.addListener(this::stopping);
        NeoForge.EVENT_BUS.addListener(this::login);
        NeoForge.EVENT_BUS.addListener(this::orphan);
    }

    private static Gameplay fixture() {
        try {
            return (Gameplay) Class.forName("dev.lastcitadel.fixture.FixtureGameplay").getConstructor().newInstance();
        } catch (ReflectiveOperationException ex) {
            throw new IllegalStateException("Dev fixture missing from run configuration", ex);
        }
    }

    private void started(ServerStartedEvent event) {
        Gameplay game = null;
        try {
            // Vanilla's isolated GameTest world loads only its three built-in dimensions.
            if (event.getServer() instanceof GameTestServer && event.getServer().getLevel(MinecraftPlatform.DIMENSION) == null) {
                LOG.info("GameTestServer has no arena dimension. Tests use their own isolated levels.");
                return;
            }
            game = factory.map(Supplier::get).orElse(null);
            if (game != null) session = new ServerSession(event.getServer(), game, shortRun);
            LOG.info("Last Citadel protocol {} gameplay {} shortRun={}", PROTOCOL,
                    game == null ? "unbound" : game.getClass().getName(), shortRun);
        } catch (RuntimeException | IOException error) {
            LOG.error("Last Citadel is unavailable. Preserving player returns and profiles.", error);
            if (game != null) game.stop();
        }
    }

    private void stopping(ServerStoppingEvent event) {
        var active = session;
        session = null;
        if (active != null) active.close();
    }

    private void login(PlayerEvent.PlayerLoggedInEvent event) {
        if (!(event.getEntity() instanceof ServerPlayer p)) return;
        try {
            if (session == null || !session.joined(p.getUUID())) PlayerReturn.restore(p);
            else PlayerReturn.resume(p);
            if (session != null) session.connected(p);
        } catch (RuntimeException error) {
            LOG.error("Could not recover player {}. Retaining return record.", p.getUUID(), error);
            p.connection.disconnect(Component.literal("Не удалось вернуть героя. Обратитесь к администратору сервера."));
        }
    }

    private void orphan(EntityJoinLevelEvent event) {
        if (!event.loadedFromDisk()) return;
        var dimension = event.getLevel().dimension();
        if ((dimension.equals(MinecraftPlatform.DIMENSION) || dimension.equals(MinecraftPlatform.TIDEWATCH))
                && MinecraftPlatform.transientObject(event.getEntity())) event.setCanceled(true);
    }

    private void handle(ServerPlayer player, Intent intent) {
        if (session != null) {
            session.handle(player, intent);
            return;
        }
        // Keep SYNC and the return path available even when a data pack or gameplay is missing.
        var id = player.getUUID();
        var member = new Member(id, player.getGameProfile().getName(), EMPTY, false, true, Life.ALIVE,
                CombatSnapshot.EMPTY_COMBAT);
        var party = new PartySnapshot(NONE, id, KINGDOM, Difficulty.NORMAL, List.of(member), List.of());
        Payloads.send(player, new View(intent.requestId(), 0, party, RunSnapshot.LOBBY, Panel.NONE,
                intent.verb() == Verb.SYNC ? Result.OK : Result.NO_CONTENT, "", List.of()));
    }
}
