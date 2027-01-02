package dev.lastcitadel.gameplay;

import net.minecraft.core.component.DataComponents;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.EntityType;
import net.neoforged.neoforge.common.NeoForge;
import net.neoforged.neoforge.event.entity.player.AttackEntityEvent;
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
}
