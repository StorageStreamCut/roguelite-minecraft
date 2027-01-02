package dev.lastcitadel.gameplay;

import net.minecraft.core.component.DataComponents;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.living.LivingIncomingDamageEvent;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.Contract.MOD_ID;
import static dev.lastcitadel.gameplay.Hero.*;
import static dev.lastcitadel.gameplay.PracticeTests.*;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public final class PracticeBoundaryTests {
    @GameTest(template = ROOM)
    public static void realRunTakesPriorityWithoutConsumingItsFirstInput(GameTestHelper h) {
        try (var run = new BattleFixture(h); var y = new Yard(h)) {
            var player = y.add(MAGE);
            y.fire(player);
            h.assertTrue(y.get(player).hits() == 1 && player.isUsingItem(), "No practice shot");
            player.stopUsingItem();
            y.current = run;
            // Do not let a stale visitor entry stop this new use, cancel an attack or own damage.
            player.startUsingItem(InteractionHand.MAIN_HAND);
            var mob = EntityType.ZOMBIE.create(y.level);
            var attack = NeoForge.EVENT_BUS.post(new AttackEntityEvent(player, mob));
            h.assertTrue(player.isUsingItem() && !attack.isCanceled() && y.targets().isEmpty()
                    && y.range.report(player).isEmpty() && !y.range.ability(player, 0), "Session survived run");
            h.assertTrue(!y.range.open(player, y.station, MAGE.key, () -> true), "Opened during a run");
            y.current = null;
            player.stopUsingItem();
            h.assertTrue(y.range.open(player, y.station, MAGE.key, () -> true)
                    && y.get(player).hits() == 0, "Previous series leaked into a later visit");
        }
        h.succeed();
    }

    @GameTest(template = ROOM)
    public static void onlyUnmodifiedStarterSlotsCanBeUsed(GameTestHelper h) {
        try (var y = new Yard(h)) {
            var p = y.add(WARRIOR);
            var altered = p.getOffhandItem();
            altered.set(DataComponents.CUSTOM_NAME, Component.literal("foreign item"));
            h.assertTrue(!y.range.ability(p, 1) && y.targets().isEmpty()
                    && p.getOffhandItem() == altered, "Changed shield accepted or destroyed");
            var ranger = y.add(RANGER);
            ranger.getInventory().getItem(1).setCount(2);
            h.assertTrue(y.range.report(ranger).isEmpty() && y.targets().isEmpty(), "Duplicate dagger");
            var priest = y.add(PRIEST);
            priest.getInventory().selected = 2;
            h.assertTrue(!y.range.reset(priest) && y.targets().isEmpty(), "Missing weapon");
        }
        h.succeed();
    }

    @GameTest(template = ROOM)
    public static void resetRequiresOwnerCrouchReachAndAim(GameTestHelper h) {
        try (var y = new Yard(h)) {
            var mage = y.add(MAGE);
            var other = y.add(WARRIOR);
            var front = y.main(mage);
            y.fire(mage);
            mage.stopUsingItem();
            var main = InteractionHand.MAIN_HAND;
            h.assertTrue(mage.interactOn(front, main) == InteractionResult.PASS, "Plain use swallowed");
            mage.setShiftKeyDown(true);
            other.setShiftKeyDown(true);
            other.interactOn(front, main);
            mage.interactOn(front, InteractionHand.OFF_HAND);
            y.position(mage, 7);
            mage.interactOn(front, main);
            y.position(mage, 2.5);
            mage.setYRot(-90);
            mage.interactOn(front, main);
            h.assertTrue(y.get(mage).hits() == 1, "Unverified reset");
            mage.setYRot(90);
            h.assertTrue(mage.interactOn(front, main).consumesAction() && y.get(mage).hits() == 0
                    && !front.isRemoved() && y.targets().size() == 6, "Reset missed or removed a stand");
        }
        h.succeed();
    }

    @GameTest(template = ROOM)
    public static void onlyTheCurrentDamageSourcePassesTheLobbyGuard(GameTestHelper h) {
        try (var y = new Yard(h)) {
            var sword = y.add(WARRIOR);
            var staff = y.add(MAGE);
            var own = y.main(sword);
            var other = y.main(staff);
            class Guard {
                DamageSource last;
                int accepted;

                @SubscribeEvent public void onIncoming(LivingIncomingDamageEvent e) {
                    var src = e.getSource();
                    if (src.getEntity() != sword && src.getEntity() != staff) return;
                    boolean melee = src.getEntity() == sword;
                    var actor = melee ? sword : staff;
                    var target = melee ? own : other;
                    if (!y.range.permitsDamage(actor, e.getEntity(), src)) {
                        e.setCanceled(true);
                        return;
                    }
                    h.assertTrue(e.getEntity() == target
                            && !y.range.permitsDamage(actor, melee ? other : own, src)
                            && !y.range.permitsDamage(melee ? staff : sword, target, src)
                            && !y.range.permitsDamage(actor, target, actor.damageSources().playerAttack(actor)),
                            "Damage exemption extended to the wrong entity, owner or source");
                    last = src;
                    accepted++;
                }
            }
            var guard = new Guard();
            NeoForge.EVENT_BUS.register(guard);
            try {
                h.assertTrue(y.range.permitsAttack(sword, own) && !y.range.permitsAttack(staff, other)
                        && !y.range.permitsDamage(sword, own, null), "Wrong melee exemption");
                sword.charge();
                sword.attack(own);
                h.assertTrue(guard.accepted == 1 && y.get(sword).hits() == 1
                        && !y.range.permitsDamage(sword, own, guard.last)
                        && !own.hurt(guard.last, 40), "Source reused after melee");
                y.fire(staff);
                h.assertTrue(guard.accepted == 2 && y.get(staff).hits() == 1
                        && !y.range.permitsDamage(staff, other, guard.last)
                        && !other.hurt(guard.last, 40), "Source reused after ranged hit");
                h.assertTrue(!sword.hurt(staff.damageSources().playerAttack(staff), 5)
                        && !staff.hurt(staff.damageSources().generic(), 5), "Lobby player injured");
            } finally { NeoForge.EVENT_BUS.unregister(guard); }
        }
        h.succeed();
    }

    @GameTest(template = ROOM)
    public static void fourIndependentVisitsAndLogoutBeforeImpact(GameTestHelper h) {
        var y = new Yard(h);
        var mage = y.add(MAGE);
        var ranger = y.add(RANGER);
        var priest = y.add(PRIEST);
        var warrior = y.add(WARRIOR);
        h.assertTrue(y.targets().size() == 12 && y.targets().stream().allMatch(t -> t.board().isEmpty()),
                "Unexpected stand or label at entry");
        y.fire(mage);
        y.fire(ranger);
        y.fire(priest);
        warrior.charge();
        warrior.attack(y.main(warrior));
        h.assertTrue(y.range.ability(mage, 0) && y.range.reset(priest), "Cast or local reset failed");
        var old = y.main(mage);
        y.range.logout(new PlayerEvent.PlayerLoggedOutEvent(mage));
        h.assertTrue(old.isRemoved() && y.range.report(mage).isEmpty()
                && !y.range.ability(mage, 1) && y.targets().size() == 9, "Logout leaked a session");
        h.runAfterDelay(22, () -> {
            try (y) {
                h.assertTrue(y.get(priest).total() == 0 && y.get(priest).hits() == 0
                        && y.get(ranger).weapon() == 3.5 && y.get(ranger).hits() == 1
                        && y.get(warrior).hits() == 1 && y.targets().size() == 9,
                        "Reset or pending meteor crossed players");
                for (var player : java.util.List.of(priest, ranger, warrior)) {
                    var boards = y.targets().stream().filter(t -> t.broadcastToPlayer(player)
                            && !t.board().isEmpty()).toList();
                    h.assertTrue(boards.size() == 1 && boards.getFirst() == y.main(player),
                            "Personal board leaked or missing");
                }
            }
            h.assertTrue(y.targets().isEmpty(), "Targets left on stop");
            h.succeed();
        });
    }

    @GameTest(template = ROOM)
    public static void facingAndEveryStandAreCheckedAgainBeforeUse(GameTestHelper h) {
        try (var y = new Yard(h)) {
            var mage = y.add(MAGE);
            var side = y.yard.stands().get(1);
            var upper = side.feet().above();
            var state = y.level.getBlockState(upper);
            y.level.setBlock(upper, state.setValue(BlockStateProperties.HORIZONTAL_FACING,
                    side.face().getOpposite()), 2);
            h.assertTrue(!y.range.ability(mage, 0) && y.targets().isEmpty()
                    && !y.range.open(mage, y.station, MAGE.key, () -> true),
                    "A rotated half left the range open");
        }
        h.succeed();
    }
}
