package dev.lastcitadel.gameplay;

import net.minecraft.world.item.*;
import net.neoforged.neoforge.common.ItemAbilities;
import net.neoforged.neoforge.common.ItemAbility;
import net.neoforged.neoforge.registries.DeferredItem;
import net.neoforged.neoforge.registries.DeferredRegister;
import static dev.lastcitadel.api.Contract.MOD_ID;

final class Armory {
    private static Item.Properties weapon() {
        return new Item.Properties().component(net.minecraft.core.component.DataComponents.UNBREAKABLE,
                new net.minecraft.world.item.component.Unbreakable(false));
    }

    static boolean owned(ItemStack stack) {
        return !stack.isEmpty() && ITEMS.getEntries().stream().anyMatch(i -> stack.is(i.get()));
    }

    static final DeferredRegister.Items ITEMS = DeferredRegister.createItems(MOD_ID);
    static final DeferredItem<SwordItem> SWORD = sword("sword_shield");
    static final DeferredItem<SwordItem> DAGGER = sword("dagger");
    static final DeferredItem<AxeItem> AXE = ITEMS.register("battle_axe", () -> {
        var config = Gear.SETTINGS.melee().get("battle_axe");
        return new AxeItem(Tiers.IRON, weapon().attributes(AxeItem.createAttributes(Tiers.IRON, config.attack(), config.speed())));
    });
    static final DeferredItem<VolleyItem> BOW = ranged("short_bow", UseAnim.BOW);
    static final DeferredItem<VolleyItem> STAFF = ranged("staff", UseAnim.SPEAR);
    static final DeferredItem<VolleyItem> WAND = ranged("wand", UseAnim.SPEAR);

    static {
        sword("greatsword");
        sword("fallen_crown");
        for (String key : java.util.List.of("arbalest", "swift_bow", "last_order")) ranged(key, UseAnim.BOW);
        for (String key : java.util.List.of("flame_staff", "frost_staff", "holy_sceptre", "light_chain", "rift", "redemption"))
            ranged(key, UseAnim.SPEAR);
    }

    private static DeferredItem<SwordItem> sword(String key) {
        return ITEMS.register(key, () -> {
            var config = Gear.SETTINGS.melee().get(key);
            var properties = weapon().attributes(SwordItem.createAttributes(Tiers.IRON, config.attack(), config.speed()));
            if (!key.equals("greatsword")) return new SwordItem(Tiers.IRON, properties);
            // The configured arc replaces the vanilla sweep. Never resolve a second area hit.
            return new SwordItem(Tiers.IRON, properties) {
                @Override public boolean canPerformAction(ItemStack stack, ItemAbility ability) {
                    return ability != ItemAbilities.SWORD_SWEEP && super.canPerformAction(stack, ability);
                }
            };
        });
    }

    private static DeferredItem<VolleyItem> ranged(String key, UseAnim pose) {
        if (!Balance.SHOTS.containsKey(key)) throw new IllegalStateException("Missing shot: " + key);
        return ITEMS.register(key, () -> new VolleyItem(key, pose));
    }

    static Loadout starter(Hero hero) {
        return switch (hero) {
            case WARRIOR -> new Loadout(SWORD.get(), null, SHIELD.get(), 0);
            case RANGER -> new Loadout(BOW.get(), DAGGER.get(), null, 0);
            case MAGE -> new Loadout(STAFF.get(), null, null, 0);
            case PRIEST -> new Loadout(WAND.get(), null, null, 0);
        };
    }

    static final DeferredItem<ShieldItem> SHIELD = ITEMS.register("citadel_shield",
            () -> new ShieldItem(weapon().durability(480)));
}
