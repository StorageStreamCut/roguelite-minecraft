package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.api.WorldContentManifest.Point;
import java.util.Comparator;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

import static dev.lastcitadel.api.Contract.*;

/** Dev copy only. Use the existing QA-B02 blocks, never build a replacement gate or yard. */
@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public final class NightServer {
    private static final BlockPos TRAINING = new BlockPos(-37, 83, -30);
    private static final BlockPos GATE = new BlockPos(0, 90, -104);
    private static final TicketType<UUID> TICKET =
            TicketType.create("br05_check", Comparator.<UUID>naturalOrder());

    @GameTest(template = "fixture/lobby", batch = "br05", timeoutTicks = 300)
    public static void midnightKeepsTheGateAndDamageWindow(GameTestHelper h) {
        var server = h.getLevel().getServer();
        var level = server.getLevel(PracticeRange.TIDEWATCH);
        var arena = server.getLevel(ResourceKey.create(Registries.DIMENSION, id("arena")));
        h.assertTrue(level != null && arena != null, "Missing test dimensions");
        boolean before = "br05-before".equals(System.getProperty("lastcitadel.probe"));
        int fixed = before ? 12600 : 18000;
        String effect = before ? "minecraft:overworld" : "lastcitadel:tide_night";
        h.assertTrue(level.dimensionType().fixedTime().orElseThrow() == fixed
                && level.dimensionType().effectsLocation().toString().equals(effect), "Wrong lobby type");
        h.assertTrue(arena.dimensionType().fixedTime().orElseThrow() == 13000
                && arena.dimensionType().effectsLocation().toString().equals("minecraft:overworld"), "Arena");
        h.assertTrue(server.overworld().dimensionType().fixedTime().isEmpty(), "Overworld time");
        System.out.println("BR05 SERVER lastcitadel:tidewatch " + fixed + " " + effect
                + " | lastcitadel:arena 13000 minecraft:overworld | minecraft:overworld unfixed");
        var token = UUID.randomUUID();
        var source = level.getChunkSource();
        var chunks = List.of(new ChunkPos(TRAINING), new ChunkPos(GATE));
        for (var c : chunks) source.addRegionTicket(TICKET, c, 2, token);
        h.runAfterDelay(20, () -> {
            for (var c : chunks) level.getChunk(c.x, c.z);
            play(h, level, before ? .24175866f : .5f, () -> chunks.forEach(c -> source.removeRegionTicket(TICKET, c, 2, token)));
        });
    }

    private static void play(GameTestHelper h, ServerLevel level, float angle, Runnable release) {
        var key = TideGate.anchor(GATE);
        var player = new PracticeTests.Trainee(level);
        var hit = level.clip(new ClipContext(new Vec3(.5, 91.62, -103.5), key.getCenter(),
                ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, player));
        h.assertTrue(level.getBlockEntity(key) instanceof TideGate.Heart && TideGate.targets(level, GATE, hit),
                "Missing gate or failed ray from the hall");
        var yard = new PracticeYard(TRAINING);
        h.assertTrue(yard.stands().size() == 3 && yard.stands().stream().allMatch(s -> s.present(level)), "Stands");
        var center = yard.stands().getFirst().center();
        player.moveTo(center.x + 2.5, center.y, center.z, 90, 0);
        player.setYHeadRot(90);
        var game = new KingdomGameplay();
        var range = PracticeRange.of(game).orElseThrow();
        var station = new Marker(MarkerType.TRAINING, new Point(-37,83,-30), "training");
        h.assertTrue(Armory.starter(Hero.MAGE).restore(player)
                && range.open(player, station, Hero.MAGE.key, () -> true), "Cannot open range");
        var targets = level.getEntitiesOfClass(PracticeTarget.class, new AABB(TRAINING).inflate(9),
                target -> range.owns(player, target));
        h.assertTrue(targets.size() == 3, "Private targets");
        var target = targets.stream().filter(t -> t.stand().equals(yard.stands().getFirst())).findFirst().orElseThrow();
        long start = level.getGameTime();
        h.assertTrue(targets.stream().allMatch(t -> t.board().isEmpty()), "Unexpected board at entry");
        player.getMainHandItem().use(level, player, InteractionHand.MAIN_HAND);
        player.stopUsingItem();
        var first = range.report(player).orElseThrow();
        h.assertTrue(first.total() == 7 && first.weapon() == 7 && first.hits() == 1, "Missing hit");
        System.out.println("BR05 SERVER gate=Heart ray=true stands=3 privateTargets=3");
        class Sample {
            void check(int dt) {
                var report = range.report(player).orElseThrow();
                double expected = dt < 100 ? first.total() / 5 : 0;
                h.assertTrue(level.getGameTime() - start == dt && Math.abs(level.getTimeOfDay(0) - angle) < .000001f,
                        "Elapsed time or phase");
                h.assertTrue(report.hits() == 1 && report.total() == first.total()
                        && Math.abs(report.dps() - expected) < .00001, "DPS " + report);
                System.out.println("BR05 SERVER dt=" + dt + " tick=" + level.getGameTime() + " day=" + level.getDayTime()
                        + " angle=" + level.getTimeOfDay(0) + " total=" + report.total() + " dps=" + report.dps());
            }
        }
        var sample = new Sample();
        sample.check(0);
        h.runAfterDelay(99, () -> {
            sample.check(99);
            h.assertTrue(target.board().startsWith("DPS 1,4\n") && target.board().lines().count() == 2,
                    "Active board " + target.board());
        });
        h.runAfterDelay(100, () -> sample.check(100));
        // PracticeSession refreshes the synchronized two-line board every four ticks.
        h.runAfterDelay(104, () -> {
            try {
                sample.check(104);
                h.assertTrue(target.board().startsWith("DPS 0\n") && target.board().lines().count() == 2
                        && targets.stream().filter(t -> !t.board().isEmpty()).count() == 1, "Expired board");
                System.out.println("BR05 SERVER board99=1.4 board104=0 lines=2 visible=1");
                h.assertTrue(range.reset(player) && range.report(player).orElseThrow().hits() == 0, "Reset");
                range.close(player);
                h.assertTrue(targets.stream().allMatch(t -> t.isRemoved() && !t.shouldBeSaved()), "Cleanup");
                h.assertTrue(level.getBlockEntity(key) instanceof TideGate.Heart, "Lost gate");
            } finally {
                game.stop();
                release.run();
            }
            System.out.println("BR05 SERVER PASS reset=true removed=3 saved=0 gate=Heart");
            h.succeed();
        });
    }
}
