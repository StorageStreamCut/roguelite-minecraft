package dev.lastcitadel.gameplay;

import dev.lastcitadel.TidewatchLobby;
import dev.lastcitadel.api.WorldContentManifest;
import dev.lastcitadel.api.WorldContentManifest.*;
import dev.lastcitadel.core.RulesFixture;
import dev.lastcitadel.core.instance.Plans;
import java.io.IOException;
import java.util.List;
import java.util.Set;
import java.util.stream.Collectors;
import net.minecraft.nbt.NbtAccounter;
import net.minecraft.nbt.NbtIo;
import net.minecraft.nbt.Tag;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

final class TidewatchLobbyTest {
    @Test void onlyTheApprovedIslandReplacesTheLegacyCourtyard() {
        var base = Kingdom.manifest();
        var published = TidewatchLobby.attach(base);
        assertEquals(base.rooms(), published.rooms());
        assertEquals(id("citadel/tidewatch"), published.lobby().structure());
        var plan = Plans.lobby(published, TidewatchLobby.origin());
        assertEquals(new Point(-72, 74, -143), plan.origin());
        assertEquals(new Point(0, 83, -24), plan.spawn());
        assertEquals(new Point(72, 170, 49), Plans.bounds(plan.rooms().getFirst()).max());
        assertEquals(21, plan.markers().size());
        assertEquals(11, plan.markers().stream().filter(m -> m.type() == MarkerType.NPC).count());
        var stations = plan.markers().stream().filter(m -> m.type() != MarkerType.NPC)
                .collect(Collectors.toMap(Marker::type, Marker::at));
        assertEquals(new Point(0, 90, -104), stations.get(MarkerType.PORTAL));
        assertEquals(new Point(0, 83, -17), stations.get(MarkerType.EXIT));
        assertEquals(new Point(-3, 81, 30), stations.get(MarkerType.TAVERN));
        var lobby = published.lobby();
        assertThrows(IllegalArgumentException.class, () -> Plans.validate(new RoomTemplate(id("other"),
                lobby.role(), lobby.size(), lobby.doors(), lobby.markers(), lobby.tags())));
        assertThrows(IllegalArgumentException.class, () -> Plans.validate(new RoomTemplate(lobby.structure(),
                Role.LOBBY, new Point(144, 96, 193), lobby.doors(), lobby.markers(), lobby.tags())));
    }

    @Test void completeNbtRetainsPropsSignsAndEmptyBlockEntities() throws IOException {
        try (var stream = getClass().getResourceAsStream("/data/lastcitadel/structure/citadel/tidewatch.nbt")) {
            assertNotNull(stream);
            var tag = NbtIo.readCompressed(stream, NbtAccounter.create(192L << 20));
            var blocks = tag.getList("blocks", Tag.TAG_COMPOUND);
            var palette = tag.getList("palette", Tag.TAG_COMPOUND);
            assertEquals(220877, blocks.size());
            assertEquals(1165, palette.size());
            assertTrue(tag.getList("entities", Tag.TAG_COMPOUND).isEmpty());
            int custom = 0, signs = 0, blockEntities = 0;
            for (int i = 0; i < blocks.size(); i++) {
                var block = blocks.getCompound(i);
                var name = palette.getCompound(block.getInt("state")).getString("Name");
                if (name.startsWith("lastcitadel:")) custom++;
                if (name.startsWith("lastcitadel:tide_way_")) signs++;
                if (block.contains("nbt")) {
                    var nbt = block.getCompound("nbt");
                    assertFalse(nbt.contains("LootTable") || nbt.contains("Command"));
                    assertTrue(nbt.getList("Items", Tag.TAG_COMPOUND).isEmpty());
                    blockEntities++;
                }
            }
            assertEquals(75919, custom);
            assertEquals(14, signs);
            assertEquals(39, blockEntities);
        }
    }

    @Test void hallJoinsAtFeetHeightAcrossTheFourBlockRiseInEveryOrientation() {
        // Only B's socket dimensions. No unapproved structures or runtime catalogue entries.
        var size = new Point(55, 48, 55);
        var high = new Door("hall", Face.EAST, new Point(54, 12, 27));
        var low = new Door("hall", Face.WEST, new Point(0, 8, 27));
        var start = new RoomTemplate(id("test/start"), Role.START, size, List.of(high),
                List.of(new Marker(MarkerType.SPAWN, new Point(27,8,27), "")), Set.of());
        var levelExit = new Door("hall", Face.EAST, new Point(54, 8, 27));
        var link = new RoomTemplate(id("test/link"), Role.BATTLE, size, List.of(low, levelExit),
                List.of(new Marker(MarkerType.ENEMY, new Point(27,8,27), "")), Set.of());
        var end = new RoomTemplate(id("test/end"), Role.OBJECTIVE, size, List.of(low),
                List.of(new Marker(MarkerType.OBJECTIVE, new Point(27,8,27), "")), Set.of());
        var world = new WorldContentManifest(SCHEMA, KINGDOM, TidewatchLobby.attach(Kingdom.manifest()).lobby(),
                List.of(start, link, end));
        var rotations = new java.util.HashSet<Integer>();
        var rules = RulesFixture.defaults();
        for (int seed = 0; seed < 32 && rotations.size() < 4; seed++) {
            var rooms = Plans.dungeon(world, new Point(1024,80,0), NodeType.BATTLE, seed, rules, true).rooms();
            var first = rooms.getFirst();
            rotations.add(first.rotation());
            var exit = Plans.door(first, high);
            var second = rooms.get(1);
            var entrance = second.template().doors().stream().map(d -> Plans.door(second, d))
                    .filter(d -> d.at().equals(exit.at().plus(Plans.outward(exit.face())))).findFirst().orElseThrow();
            assertEquals(exit.socket(), entrance.socket());
            assertEquals(92, entrance.at().y());
            assertFalse(Plans.bounds(first).overlaps(Plans.bounds(second)));
            assertEquals(first.min().y() + 4, second.min().y());
        }
        assertEquals(Set.of(0,1,2,3), rotations);
    }
}
