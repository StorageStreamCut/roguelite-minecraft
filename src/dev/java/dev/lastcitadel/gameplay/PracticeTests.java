package dev.lastcitadel.gameplay;

import com.mojang.authlib.GameProfile;
import dev.lastcitadel.api.WorldContentManifest.*;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ExperienceOrb;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.phys.AABB;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.entity.living.LivingEntityUseItemEvent;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.gameplay.Hero.*;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public final class PracticeTests {
    static final String ROOM = "fixture/lobby";

    static final class Trainee extends FakePlayer {
        Trainee(ServerLevel level) {
            super(level, new GameProfile(UUID.randomUUID(), "BR04"));
        }
        void charge() { attackStrengthTicker = 100; }
        void raiseShield() {
            startUsingItem(InteractionHand.OFF_HAND);
            useItemRemaining -= 6;
        }
    }

    static final class Yard implements AutoCloseable {
        final GameTestHelper h;
        final PracticeRange range;
        final ServerLevel level;
        final BlockPos marker;
        final PracticeYard yard;
        final Marker station;
        boolean authorized = true;
        dev.lastcitadel.api.RunContext current;

        Yard(GameTestHelper h) {
            this.h = h;
            level = h.getLevel();
            marker = h.absolutePos(new BlockPos(13, 2, 10));
            yard = new PracticeYard(marker);
            station = new Marker(MarkerType.TRAINING,
                    new Point(marker.getX(), marker.getY(), marker.getZ()), "training");
            range = new PracticeRange(level.dimension(), p -> Optional.ofNullable(current));
            // Only the disposable test template is changed. The actual island is never written here.
            for (int x = -9; x <= 2; x++) for (int z = -5; z <= 5; z++) {
                level.setBlock(marker.offset(x,-1,z), Blocks.SMOOTH_STONE.defaultBlockState(), 2);
                for (int y = 0; y < 3; y++) level.setBlock(marker.offset(x,y,z), Blocks.AIR.defaultBlockState(), 2);
            }
            var block = BuiltInRegistries.BLOCK.get(id("tide_quintain"));
            for (var post : yard.stands()) {
                var state = block.defaultBlockState().setValue(BlockStateProperties.HORIZONTAL_FACING, post.face());
                level.setBlock(post.feet(), state.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.LOWER), 2);
                level.setBlock(post.feet().above(), state.setValue(BlockStateProperties.DOUBLE_BLOCK_HALF, DoubleBlockHalf.UPPER), 2);
            }
        }

        void position(Trainee player, double distance) {
            var v = yard.stands().getFirst().center().add(distance,0,0);
            player.moveTo(v.x,v.y,v.z,90,0);
            player.setYHeadRot(90);
        }

        Trainee add(Hero hero) {
            var player = new Trainee(level);
            position(player, 2.5);
            h.assertTrue(Armory.starter(hero).restore(player), "Equipment");
            h.assertTrue(range.open(player, station, hero.key, () -> authorized), "Open " + hero);
            return player;
        }

        List<PracticeTarget> targets() {
            return level.getEntitiesOfClass(PracticeTarget.class, new AABB(marker).inflate(9), t -> !t.isRemoved());
        }

        PracticeTarget main(Trainee p) {
            return targets().stream().filter(t -> range.owns(p, t) && t.stand().equals(yard.stands().getFirst()))
                    .findFirst().orElseThrow();
        }

        PracticeReport get(Trainee player) { return range.report(player).orElseThrow(); }

        void fire(Trainee p) {
            p.getMainHandItem().use(level, p, InteractionHand.MAIN_HAND);
        }

        void held(Trainee p) {
            NeoForge.EVENT_BUS.post(new LivingEntityUseItemEvent.Tick(p,p.getMainHandItem(),71000));
        }

        public void close() { range.stop(); }
    }

    @GameTest(template = ROOM)
    public static void noLeaseNoKitNoMarkerNoDrill(GameTestHelper h) {
        try (var y = new Yard(h)) {
            var p = new Trainee(y.level);
            y.position(p, 2);
            h.assertTrue(PracticeRange.kit(null).isEmpty() && PracticeRange.kit(id("other")).isEmpty(),
                    "Unknown class granted equipment");
            h.assertTrue(!y.range.open(p, y.station, WARRIOR.key, () -> true)
                    && p.getInventory().isEmpty(), "Unexpected grant");
            Armory.starter(WARRIOR).restore(p);
            var forged = new Marker(MarkerType.TRAINING, y.station.at(), "another");
            h.assertTrue(!y.range.open(p, forged, WARRIOR.key, () -> true), "Forged marker");
            h.assertTrue(!y.range.open(p, y.station, MAGE.key, () -> true), "Wrong kit");
            h.assertTrue(!y.range.open(p, y.station, WARRIOR.key, () -> false), "Rejected lease");
            var game = new KingdomGameplay();
            try {
                h.assertTrue(!PracticeRange.of(game).orElseThrow().open(p,y.station,WARRIOR.key,()->true),
                        "Production opened outside Tidewatch");
            } finally { game.stop(); }
            y.level.setBlock(y.yard.stands().getLast().feet().above(), Blocks.AIR.defaultBlockState(), 2);
            h.assertTrue(!y.range.open(p, y.station, WARRIOR.key, () -> true)
                    && y.targets().isEmpty(), "Spawned on partial prop");
        }
        h.succeed();
    }

    @GameTest(template = ROOM)
    public static void onlyTheOwnerCanHitWithinReachAndLineOfSight(GameTestHelper h) {
        try (var y = new Yard(h)) {
            var first = y.add(WARRIOR);
            var second = y.add(WARRIOR);
            var a = y.main(first);
            var b = y.main(second);
            h.assertTrue(a != b && y.targets().size() == 6 && a.broadcastToPlayer(first)
                    && !a.broadcastToPlayer(second), "Foreign personal target tracked");
            h.assertTrue(!y.range.open(first,y.station,WARRIOR.key,()->true), "Duplicate session");
            h.assertTrue(!y.range.permitsAttack(first,b) && !y.range.permitsAttack(first,second), "Friendly attack");
            first.attack(b);
            h.assertTrue(!a.hurt(first.damageSources().playerAttack(first), 100), "Unverified source");
            h.assertTrue(!a.hurt(first.damageSources().generic(), 2000), "Environment");
            y.position(first, 5);
            first.attack(a);
            y.position(first, 2.5);
            var wall = a.blockPosition().east().above();
            y.level.setBlock(wall, Blocks.STONE.defaultBlockState(), 2);
            first.attack(a);
            h.assertTrue(y.get(first).hits() == 0 && y.get(second).hits() == 0, "Crossed wall or reach");
            y.level.setBlock(wall, Blocks.AIR.defaultBlockState(), 2);
            first.charge();
            first.attack(a);
            h.assertTrue(y.get(first).total() > 0 && y.get(first).hits() == 1 && y.get(second).hits() == 0,
                    "No confirmed melee or reports mixed");
            h.assertTrue(a.getHealth() == a.getMaxHealth() && !a.shouldBeSaved()
                    && !a.save(new net.minecraft.nbt.CompoundTag()), "Target persistence");
            second.charge();
            second.attack(b);
            h.assertTrue(y.get(second).hits() == 1 && y.range.reset(first) && !y.range.reset(first)
                    && y.get(first).hits() == 0 && y.get(second).hits() == 1, "Reset crossed sessions");
            y.range.close(first);
            h.assertTrue(a.isRemoved() && b.isAlive() && y.targets().size() == 3, "Foreign cleanup");
        }
        h.succeed();
    }

    @GameTest(template = ROOM)
    public static void postMitigationOnlyNoHarmNoXpNoDrops(GameTestHelper h) {
        try (var y = new Yard(h)) {
            var p = y.add(WARRIOR);
            var target = y.main(p);
            class Hook {
                boolean cancelled = true;
                @SubscribeEvent public void onIncoming(LivingIncomingDamageEvent e) {
                    if (e.getEntity() == target && cancelled) e.setCanceled(true);
                }
                @SubscribeEvent public void onDamage(LivingDamageEvent.Pre e) {
                    if (e.getEntity() == target) e.setNewDamage(.625f);
                }
            }
            var hook = new Hook();
            NeoForge.EVENT_BUS.register(hook);
            try {
                p.charge();
                p.attack(target);
                h.assertTrue(y.get(p).hits() == 0, "Cancelled hit counted");
                hook.cancelled = false;
                p.charge();
                p.attack(target);
                h.assertTrue(y.get(p).total() == .625 && y.get(p).hits() == 1, "Pre-mitigation amount recorded");
            } finally { NeoForge.EVENT_BUS.unregister(hook); }
            var bystander = EntityType.VILLAGER.create(y.level);
            bystander.setPos(target.position().add(0,0,1.5));
            float hp = bystander.getHealth();
            p.attack(bystander);
            h.assertTrue(!bystander.hurt(p.damageSources().playerAttack(p), 2) && bystander.getHealth() == hp,
                    "Bystander damage");
            for (int i = 0; i < 32; i++) {
                target.invulnerableTime = 0;
                p.charge();
                p.attack(target);
            }
            var area = new AABB(y.marker).inflate(9);
            h.assertTrue(target.isAlive() && y.get(p).hits() == 33 && !target.shouldDropExperience()
                    && y.level.getEntitiesOfClass(ItemEntity.class, area).isEmpty()
                    && y.level.getEntitiesOfClass(ExperienceOrb.class, area).isEmpty()
                    && p.experienceLevel == 0, "Death, item or experience");
        }
        h.succeed();
    }

    @GameTest(template = ROOM)
    public static void mageDrillReusesCooldownMeteorAndOverload(GameTestHelper h) {
        var y = new Yard(h);
        var p = y.add(MAGE);
        y.fire(p);
        y.held(p);
        h.assertTrue(y.get(p).hits() == 1 && y.get(p).weapon() == 7, "Staff double counted");
        h.assertTrue(y.range.ability(p,0) && !y.range.ability(p,0) && !y.range.ability(p,2), "Cast validation");
        h.assertTrue(y.range.ability(p,1) && y.get(p).controls() > 0, "Ring missed");
        h.runAfterDelay(14, () -> {
            y.held(p);
            h.assertTrue(y.get(p).hits() == 2 && y.get(p).total() == 14, "Early meteor");
        });
        h.runAfterDelay(18, () -> {
            var r = y.get(p);
            h.assertTrue(r.weapon() == 14 && r.first() == 14 && r.passive() == 4 && r.procs() == 1,
                    "Mage attribution " + r);
            h.assertTrue(r.hits() == 4 && r.total() == 32 && Math.abs(r.dps() - 6.4) < .001
                    && r.firstLeft() > 0 && r.secondLeft() > 0, "Cooldown or DPS");
            h.assertTrue(y.range.reset(p) && y.range.ability(p,0), "Cannot recast after reset");
        });
        h.runAfterDelay(30, () -> h.assertTrue(y.range.reset(p), "Reset during meteor"));
        h.runAfterDelay(40, () -> {
            h.assertTrue(y.get(p).hits() == 0 && y.get(p).firstLeft() == 0
                    && y.get(p).secondLeft() == 0, "Old meteor escaped reset");
            y.close();
            h.succeed();
        });
    }

    @GameTest(template = ROOM)
    public static void rangerHoldDaggerFanAndEvasion(GameTestHelper h) {
        var y = new Yard(h);
        var p = y.add(RANGER);
        y.fire(p);
        h.assertTrue(y.get(p).total() == 3.5, "Short bow");
        h.runAfterDelay(5, () -> {
            y.held(p);
            h.assertTrue(y.get(p).hits() == 1, "Early shot");
        });
        h.runAfterDelay(6, () -> {
            y.held(p);
            var r = y.get(p);
            h.assertTrue(r.hits() == 2 && Math.abs(r.passive() - .42) < .001, "Hunter " + r);
            p.stopUsingItem();
            p.getInventory().selected = 1;
            var target = y.main(p);
            target.invulnerableTime = 0;
            p.charge();
            p.attack(target);
            h.assertTrue(y.get(p).hits() == 3 && y.get(p).procs() == 2, "Dagger did not keep the series");
            p.getInventory().selected = 0;
            h.assertTrue(y.range.ability(p,0) && !y.range.ability(p,0) && y.get(p).hits() == 4,
                    "Fan hit one target more than once");
            h.assertTrue(y.range.ability(p,1), "Evasion rejected");
        });
        h.runAfterDelay(16, () -> {
            var r = y.get(p);
            h.assertTrue(r.first() > 0 && r.second() == 0 && r.dodges() == 1
                    && p.getInventory().countItem(Items.ARROW) == 0, "Evasion or arrow leak " + r);
            y.close();
            h.succeed();
        });
    }

    @GameTest(template = ROOM)
    public static void warriorShieldDirectionChargeAndCrit(GameTestHelper h) {
        var y = new Yard(h);
        var p = y.add(WARRIOR);
        var wrong = y.add(WARRIOR);
        h.assertTrue(y.range.ability(p,0) && y.get(p).controls() == 1 && y.get(p).hits() == 0, "Ram");
        h.assertTrue(y.range.ability(p,1) && y.range.ability(wrong,1), "Bastion");
        float hp = p.getHealth();
        p.raiseShield();
        wrong.raiseShield();
        wrong.setYHeadRot(-90);
        h.runAfterDelay(27, () -> {
            var r = y.get(p);
            h.assertTrue(r.blocked() == 4 && r.blocks() == 1 && r.total() == 0
                    && y.get(wrong).blocks() == 0 && p.getHealth() == hp, "Unsafe guard " + r);
            p.stopUsingItem();
            p.charge();
            p.setOnGround(false);
            p.fallDistance = 1;
            p.attack(y.main(p));
            var hit = y.get(p);
            h.assertTrue(hit.criticalHits() == 1 && hit.criticalDamage() == hit.total()
                    && hit.passive() > 0 && hit.procs() == 1 && hit.hits() == 1, "Hardened critical " + hit);
            y.close();
            h.succeed();
        });
    }

    @GameTest(template = ROOM)
    public static void priestSampleNeverHealsRealActors(GameTestHelper h) {
        var y = new Yard(h);
        var p = y.add(PRIEST);
        var ally = y.add(MAGE);
        p.setHealth(8);
        ally.setHealth(6);
        y.fire(p);
        h.assertTrue(y.range.ability(p, 0) && y.range.ability(p, 1), "Priest abilities");
        h.runAfterDelay(11, () -> {
            y.held(p);
            var r = y.get(p);
            h.assertTrue(r.first() == 10 && r.weapon() == 12 && r.total() == 22 && r.procs() == 1,
                    "Grace threshold " + r);
        });
        h.runAfterDelay(24, () -> {
            var r = y.get(p);
            h.assertTrue(r.healed() >= 4 && p.getHealth() == 8 && ally.getHealth() == 6
                    && y.get(ally).total() == 0, "Real HP changed or sample absent " + r);
            y.close();
            h.succeed();
        });
    }

    @GameTest(template = ROOM)
    public static void cleanupRevokesAbilitiesAndRemovesTargets(GameTestHelper h) {
        try (var y = new Yard(h)) {
            var p = y.add(MAGE);
            y.fire(p);
            h.assertTrue(y.range.ability(p,0), "Meteor");
            y.authorized = false;
            h.assertTrue(!y.range.ability(p,1) && !p.isUsingItem() && y.targets().isEmpty(),
                    "Revoked session still alive");
            y.authorized = true;
            var actor = y.add(RANGER);
            y.position(actor, 15);
            h.assertTrue(y.range.report(actor).isEmpty() && y.targets().isEmpty(), "Left bounds");
            var wrong = y.add(WARRIOR);
            wrong.getInventory().setItem(0, Items.STICK.getDefaultInstance());
            h.assertTrue(y.range.report(wrong).isEmpty() && wrong.getMainHandItem().is(Items.STICK),
                    "Kit altered on close");
            var another = y.add(PRIEST);
            y.level.setBlock(y.yard.stands().getFirst().feet().above(),Blocks.AIR.defaultBlockState(),2);
            h.assertTrue(!y.range.ability(another,0) && y.targets().isEmpty(), "Lost prop");
        }
        h.succeed();
    }
}
