package dev.lastcitadel.fixture;

import dev.lastcitadel.api.Contract;
import dev.lastcitadel.core.profile.PlayerReturn;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

@GameTestHolder(Contract.MOD_ID)
@PrefixGameTestTemplate(false)
public final class ReturnGameTests {
    private ReturnGameTests() {}

    @GameTest(template = "fixture/empty")
    @SuppressWarnings("removal")
    public static void originalPlayerSurvivesTemporaryLoadout(GameTestHelper helper) {
        var p = helper.makeMockServerPlayerInLevel();
        try {
            p.setGameMode(GameType.SURVIVAL);
            p.getInventory().selected = 3;
            p.getInventory().setItem(3, new ItemStack(Items.DIAMOND, 7));
            p.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.GOLDEN_HELMET));
            p.setItemSlot(EquipmentSlot.OFFHAND, new ItemStack(Items.SHIELD));
            p.getEnderChestInventory().setItem(2, new ItemStack(Items.EMERALD, 5));
            p.giveExperiencePoints(123);
            p.setHealth(13);
            var originalFood = p.getFoodData();
            originalFood.setFoodLevel(5);
            originalFood.setSaturation(1.5F);
            originalFood.setExhaustion(3.75F);
            var savedFood = new CompoundTag();
            originalFood.addAdditionalSaveData(savedFood);
            savedFood.putInt("foodTickTimer", 9);
            originalFood.readAdditionalSaveData(savedFood);
            p.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SPEED, 420, 1));
            var pos = p.position();
            var items = p.getInventory().save(new ListTag());
            helper.assertTrue(PlayerReturn.begin(p), "Backup missing");
            helper.assertFalse(PlayerReturn.begin(p), "Double entry would replace the original");
            PlayerReturn.resetForLobby(p);
            helper.assertTrue(p.getInventory().isEmpty() && p.totalExperience == 0 && p.getActiveEffects().isEmpty(),
                    "Ordinary loadout leaked into the lobby");
            p.setHealth(10);
            var food = p.getFoodData();
            for (int tick = 0; tick < 100; tick++) {
                food.setFoodLevel(tick < 10 ? 0 : 17);
                food.eat(20, 1);
                p.causeFoodExhaustion(40);
                food.tick(p);
            }
            helper.assertTrue(food.getFoodLevel() == 20 && food.getSaturationLevel() == 0
                    && food.getExhaustionLevel() == 0 && p.getHealth() == 10, "Food affected the hero");
            p.heal(2);
            helper.assertTrue(p.getHealth() == 12, "Explicit healing blocked");
            PlayerReturn.resetForLobby(p);
            p.getInventory().setItem(0, new ItemStack(Items.WOODEN_SWORD));
            p.giveExperiencePoints(5);
            p.teleportTo(pos.x + 3, pos.y, pos.z);
            var save = p.saveWithoutId(new CompoundTag());
            helper.assertTrue(save.getCompound("NeoForgeData").contains("lastcitadel:return"),
                    "Recovery must be saved alongside the player's temporary inventory");
            PlayerReturn.restore(p);
            helper.assertTrue(!PlayerReturn.pending(p) && p.position().distanceToSqr(pos) < 0.001, "Position");
            helper.assertTrue(p.getInventory().selected == 3 && items.equals(p.getInventory().save(new ListTag())),
                    "Inventory, armor or offhand mismatch");
            helper.assertTrue(p.getEnderChestInventory().getItem(2).getCount() == 5, "Ender chest changed");
            helper.assertTrue(p.totalExperience == 123 && p.getHealth() == 13 && p.getFoodData() == originalFood,
                    "Vitals or XP mismatch");
            var restoredFood = new CompoundTag();
            p.getFoodData().addAdditionalSaveData(restoredFood);
            helper.assertTrue(savedFood.equals(restoredFood), "Food, saturation, exhaustion or timer changed");
            p.causeFoodExhaustion(1);
            p.getFoodData().tick(p);
            helper.assertTrue(p.getFoodData().getSaturationLevel() == .5F, "Vanilla food did not resume");
            helper.assertTrue(p.hasEffect(MobEffects.MOVEMENT_SPEED) && p.gameMode.getGameModeForPlayer() == GameType.SURVIVAL,
                    "Mode or effect mismatch");
            p.getInventory().removeItem(3, 1);
            PlayerReturn.restore(p);
            helper.assertTrue(p.getInventory().getItem(3).getCount() == 6, "Return was replayed");
        } finally {
            p.server.getPlayerList().remove(p);
        }
        helper.succeed();
    }
}
