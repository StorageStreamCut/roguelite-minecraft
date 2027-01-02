package dev.lastcitadel.core;

import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.api.WorldContentManifest.Point;
import dev.lastcitadel.core.profile.PlayerReturn;
import dev.lastcitadel.gameplay.PracticeFixture;
import dev.lastcitadel.gameplay.PracticeRange;
import dev.lastcitadel.gameplay.PracticeTarget;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.ListTag;
import net.minecraft.network.protocol.game.ServerboundContainerClickPacket;
import net.minecraft.network.protocol.game.ServerboundPickItemPacket;
import net.minecraft.network.protocol.game.ServerboundPlayerActionPacket;
import net.minecraft.network.protocol.game.ServerboundSetCarriedItemPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.Contract.*;
import static net.minecraft.network.protocol.game.ServerboundPlayerActionPacket.Action.*;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public final class PracticeGameTests {
    private PracticeGameTests() {}

    private static Marker marker(BlockPos at) {
        return new Marker(MarkerType.TRAINING, new Point(at.getX(), at.getY(), at.getZ()), "training");
    }

    private static void lobby(GameTestHelper h, ServerPlayer p, BlockPos at) {
        p.setGameMode(GameType.SURVIVAL);
        p.getInventory().selected = 7;
        p.getInventory().setItem(7, new ItemStack(Items.DIAMOND, 12));
        p.giveExperiencePoints(123);
        h.assertTrue(PlayerReturn.begin(p), "No ordinary-world ticket");
        PlayerReturn.resetForLobby(p);
        p.moveTo(at.getX() - 4.5, at.getY(), at.getZ() + .5, 90, 0);
        p.getInventory().selected = 5;
        p.getInventory().setItem(5, new ItemStack(Items.EMERALD, 9));
        p.setItemSlot(EquipmentSlot.OFFHAND, new ItemStack(Items.TORCH, 3));
        p.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.GOLDEN_HELMET));
        p.giveExperiencePoints(11);
    }

    @GameTest(template = "fixture/lobby")
    @SuppressWarnings("removal")
    public static void loanCopiesLobbyAndCannotOverwriteRunOrHome(GameTestHelper h) {
        var at = h.absolutePos(new BlockPos(10, 1, 10));
        var marker = marker(at);
        var p = h.makeMockServerPlayerInLevel();
        var id = p.getUUID();
        try (var fixture = new PracticeFixture(h.getLevel(), at)) {
            var loans = new PracticeLoans(p.server, player -> marker, fixture.range);
            lobby(h, p, at);
            var expected = p.getInventory().save(new ListTag());
            for (var role : List.of("warrior", "ranger", "mage", "priest")) {
                var old = p.getInventory().getItem(5);
                var kit = PracticeRange.kit(id(role)).orElseThrow();
                loans.update(id, id(role), () -> true);
                old.shrink(1);
                h.assertTrue(p.getInventory().selected == 0 && p.getMainHandItem().is(kit.primary())
                        && p.getMainHandItem().getCount() == 1 && p.getMainHandItem().getComponentsPatch().isEmpty()
                        && (kit.offhand() == null ? p.getOffhandItem().isEmpty() : p.getOffhandItem().is(kit.offhand()))
                        && p.getInventory().getItem(5).isEmpty(), "Unexpected loan for " + role);
                h.assertTrue(fixture.range.report(p).isPresent(), "Range did not open for " + role);
                h.assertTrue(loans.act(id, Verb.WEAPON, 1) == (kit.secondary() == null ? Result.UNAVAILABLE : Result.OK),
                        "Wrong slot permission");
                loans.update(id, id(role), () -> true);
                h.assertTrue(h.getLevel().getEntitiesOfClass(PracticeTarget.class, p.getBoundingBox().inflate(12)).size() == 3,
                        "Not exactly three hitboxes");
                fixture.range.close(p);
                loans.update(id, id(role), () -> true);
                h.assertTrue(expected.equals(p.getInventory().save(new ListTag())) && p.getInventory().selected == 5
                        && p.totalExperience == 11 && PlayerReturn.pending(p), "Snapshot was lost or aliased");
            }
            p.getInventory().setItem(0, new ItemStack(Items.IRON_SWORD));
            loans.close(p);
            h.assertTrue(p.getInventory().getItem(0).is(Items.IRON_SWORD), "Late close replaced next loadout");
            PlayerReturn.restore(p);
            h.assertTrue(!PlayerReturn.pending(p) && p.totalExperience == 123 && p.getInventory().selected == 7
                    && p.getMainHandItem().is(Items.DIAMOND) && p.getMainHandItem().getCount() == 12,
                    "Return ticket changed during practice");
        } finally { p.server.getPlayerList().remove(p); }
        h.succeed();
    }

    @GameTest(template = "fixture/lobby")
    @SuppressWarnings("removal")
    public static void noTransferEvenWithSeveralPacketsInOneTick(GameTestHelper h) {
        var at = h.absolutePos(new BlockPos(10, 1, 10));
        var marker = marker(at);
        var p = h.makeMockServerPlayerInLevel();
        try (var fixture = new PracticeFixture(h.getLevel(), at)) {
            lobby(h, p, at);
            var loans = new PracticeLoans(p.server, player -> marker, fixture.range);
            var expected = p.getInventory().save(new ListTag());
            loans.update(p.getUUID(), id("ranger"), () -> true);
            var issued = p.getInventory().save(new ListTag());
            var c = p.connection;
            c.handleSetCarriedItem(new ServerboundSetCarriedItemPacket(1));
            h.assertTrue(p.getInventory().selected == 1, "Valid hotbar switch failed");
            c.handleSetCarriedItem(new ServerboundSetCarriedItemPacket(6));
            for (var action : List.of(SWAP_ITEM_WITH_OFFHAND, DROP_ITEM, DROP_ALL_ITEMS))
                c.handlePlayerAction(new ServerboundPlayerActionPacket(action, BlockPos.ZERO, Direction.DOWN));
            c.handlePickItem(new ServerboundPickItemPacket(5));
            for (var click : List.of(ClickType.PICKUP, ClickType.QUICK_MOVE, ClickType.THROW, ClickType.SWAP))
                c.handleContainerClick(new ServerboundContainerClickPacket(0, 0, 36, 0, click, ItemStack.EMPTY,
                        new Int2ObjectOpenHashMap<>()));
            h.assertTrue(p.getInventory().selected == 1 && issued.equals(p.getInventory().save(new ListTag()))
                    && p.inventoryMenu.getCarried().isEmpty() && p.inventoryMenu.getCraftSlots().isEmpty(),
                    "A vanilla packet moved the loan");
            loans.close(p);
            h.assertTrue(expected.equals(p.getInventory().save(new ListTag())), "Lobby inventory changed");
            c.handleSetCarriedItem(new ServerboundSetCarriedItemPacket(6));
            h.assertTrue(p.getInventory().selected == 6, "Lock leaked after close");
        } finally { p.server.getPlayerList().remove(p); }
        h.succeed();
    }

    @GameTest(template = "fixture/lobby")
    @SuppressWarnings("removal")
    public static void rejectBusyAndBrokenYardRevokeChangedKitAndLostLease(GameTestHelper h) {
        var at = h.absolutePos(new BlockPos(10, 1, 10));
        var marker = marker(at);
        var p = h.makeMockServerPlayerInLevel();
        try (var fixture = new PracticeFixture(h.getLevel(), at)) {
            lobby(h, p, at);
            var expected = p.getInventory().save(new ListTag());
            var loans = new PracticeLoans(p.server, player -> marker, fixture.range);
            boolean[] eligible = {true};
            Runnable visit = () -> loans.update(p.getUUID(), id("mage"), () -> eligible[0]);
            p.inventoryMenu.setCarried(new ItemStack(Items.APPLE));
            visit.run();
            h.assertTrue(fixture.range.report(p).isEmpty() && p.inventoryMenu.getCarried().is(Items.APPLE), "Cursor lost");
            p.inventoryMenu.setCarried(ItemStack.EMPTY);
            p.inventoryMenu.getCraftSlots().setItem(0, new ItemStack(Items.STICK));
            visit.run();
            h.assertTrue(fixture.range.report(p).isEmpty() && !p.inventoryMenu.getCraftSlots().isEmpty(), "Craft lost");
            p.inventoryMenu.clearCraftingContent();
            visit.run();
            h.assertTrue(fixture.range.report(p).isPresent(), "No practice");
            p.getInventory().setItem(4, p.getMainHandItem().copy());
            visit.run();
            h.assertTrue(fixture.range.report(p).isEmpty() && expected.equals(p.getInventory().save(new ListTag())),
                    "Changed kit survived");
            visit.run();
            eligible[0] = false;
            h.assertTrue(loans.act(p.getUUID(), Verb.ABILITY, 0) != Result.OK, "Stale action accepted");
            visit.run();
            h.assertTrue(expected.equals(p.getInventory().save(new ListTag())), "Lost lease did not restore");
            eligible[0] = true;
            var upper = at.west(7).above();
            var lower = h.getLevel().getBlockState(upper.below());
            var original = h.getLevel().getBlockState(upper);
            h.getLevel().setBlock(upper, Blocks.AIR.defaultBlockState(), 2);
            visit.run();
            h.assertTrue(fixture.range.report(p).isEmpty() && expected.equals(p.getInventory().save(new ListTag()))
                    && p.getInventory().selected == 5, "Failed range.open did not roll back");
            var restored = p.getMainHandItem();
            // Removing one half of a Tidewatch prop removes its partner, too.
            h.getLevel().setBlock(upper.below(), lower, 2);
            h.getLevel().setBlock(upper, original, 2);
            visit.run();
            h.assertTrue(p.getMainHandItem() == restored && fixture.range.report(p).isEmpty(),
                    "Repeated a failed inventory swap immediately");
            var inside = p.position();
            p.setPos(at.getX() + 4, at.getY(), at.getZ());
            visit.run();
            p.setPos(inside);
            visit.run();
            h.assertTrue(fixture.range.report(p).isPresent(), "Retry delay leaked into a new visit");
            loans.close(p);
            h.assertTrue(expected.equals(p.getInventory().save(new ListTag())), "Second visit lost inventory");
        } finally { p.server.getPlayerList().remove(p); }
        h.succeed();
    }
}
