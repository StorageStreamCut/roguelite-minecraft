package dev.lastcitadel.core.instance;

import dev.lastcitadel.api.Contract;
import dev.lastcitadel.api.ProfileStore.Profile;
import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.profile.PlayerReturn;
import dev.lastcitadel.core.profile.ProfileData;
import dev.lastcitadel.core.run.RunEngine;
import dev.lastcitadel.fixture.FixtureGameplay;
import dev.lastcitadel.fixture.Fixtures;
import java.io.IOException;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.gametest.framework.GameTestServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.core.instance.RoomPlacement.pos;

@GameTestHolder(Contract.MOD_ID)
@PrefixGameTestTemplate(false)
public final class LobbyGameTests {
    private LobbyGameTests() {}

    @GameTest(template = "fixture/empty", timeoutTicks = 4000)
    @SuppressWarnings("removal")
    public static void lobbyArrivalUsesPlacedSpawnAndCurrentProfile(GameTestHelper helper) throws IOException {
        var level = helper.getLevel();
        if (!(level.getServer() instanceof GameTestServer server)) throw new IllegalStateException("Use runGameTestServer");
        var rules = Rules.load(server.getResourceManager());
        var world = Fixtures.manifest();
        var expected = Plans.lobby(world, AreaLedger.origin(0)).markers().stream()
                .filter(m -> m.type() == MarkerType.SPAWN).findFirst().orElseThrow();
        var store = new ProfileData();
        var seen = new ArrayList<Profile>();
        var game = new FixtureGameplay() {
            @Override public void lobby(ServerPlayer player, Marker marker, Profile profile) {
                helper.assertTrue(marker.equals(expected) && player.blockPosition().equals(pos(marker.at())),
                        "SPAWN must match the placed lobby after teleport");
                helper.assertTrue(player.gameMode.getGameModeForPlayer() == GameType.ADVENTURE
                        && player.getInventory().isEmpty(), "Lobby callback ran before reset");
                seen.add(profile);
            }
        };
        var platform = new MinecraftPlatform(level, rules, new AreaLedger(), world, true,
                (player, spawn) -> game.lobby(player, spawn, store.read(player.getUUID())));
        var engine = new RunEngine(platform, rules, store, game, true);
        helper.onEachTick(() -> {
            platform.tick(engine);
            if (!platform.ready()) return;
            var player = helper.makeMockServerPlayerInLevel();
            var id = player.getUUID();
            try {
                helper.assertFalse(platform.enter(id), "Already in arena dimension");
                helper.assertTrue(seen.isEmpty(), "Rejected entry announced a visit");
                var home = server.getLevel(Level.NETHER);
                player.teleportTo(home, 0.5, 96, 0.5, 0, 0);
                var cape = Contract.id("test_cape");
                var selected = new Profile(Set.of(), Set.of(cape), Set.of(), cape);
                store.write(id, selected);
                helper.assertTrue(platform.enter(id) && PlayerReturn.pending(player), "Entry failed");
                helper.assertTrue(seen.equals(List.of(selected)), "Missing cosmetic on arrival");
                helper.assertFalse(platform.enter(id), "Double entry would replace the original");
                platform.disconnected(id);
                store.write(id, Profile.NEW);
                platform.lobby(id);
                helper.assertTrue(seen.equals(List.of(selected, Profile.NEW)), "Reused stale profile on return");
                platform.exit(id);
                helper.assertTrue(seen.size() == 2 && !PlayerReturn.pending(player) && player.level() == home,
                        "Unexpected visit or failed return on exit");
            } finally {
                server.getPlayerList().remove(player);
                platform.close();
            }
            helper.succeed();
        });
    }
}
