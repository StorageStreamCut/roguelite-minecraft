package dev.lastcitadel.client;

import dev.lastcitadel.gameplay.Hero;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** Visual aliases only. Equipment, benefits, rarity, names and availability come from the game. */
public final class MenuArt {
    private MenuArt() {}

    /** The same silhouette on the class screen, hotkeys and passive indicator. */
    public static Art skill(Hero hero, int index) {
        return switch (hero) {
            case WARRIOR -> index == 0 ? Art.RAM : index == 1 ? Art.BASTION : Art.HARD;
            case RANGER -> index == 0 ? Art.ARROWS : index == 1 ? Art.DASH : Art.HUNT;
            case MAGE -> index == 0 ? Art.METEOR : index == 1 ? Art.ICE : Art.CHARGE;
            case PRIEST -> index == 0 ? Art.SMITE : index == 1 ? Art.SANCTIFY : Art.GRACE;
        };
    }

    public static Art icon(ResourceLocation key) {
        if (!key.getNamespace().equals(MOD_ID)) return null;
        return switch (key.getPath()) {
            case "short_bow" -> Art.BOW;
            case "dagger" -> Art.DAGGER;
            case "staff" -> Art.STAFF;
            case "wand" -> Art.BOOK;
            case "sword_shield" -> Art.SWORD_SHIELD;
            case "battle_axe" -> Art.BATTLE_AXE;
            case "arbalest" -> Art.ARBALEST;
            case "swift_bow" -> Art.SWIFT_BOW;
            case "greatsword", "execution" -> Art.JUDGE;
            case "chill", "frost_staff" -> Art.CHILL;
            case "flame_staff", "wildfire" -> Art.METEOR;
            case "holy_sceptre", "consecration" -> Art.SANCTIFY;
            case "light_chain" -> Art.SMITE;
            case "royal_guard" -> Art.GUARD;
            case "ricochet" -> Art.REBOUND;
            case "last_order" -> Art.ORDER;
            case "fallen_crown" -> Art.KING;
            case "redemption" -> Art.GRACE;
            case "rift" -> Art.RIFT;
            case "vitality" -> Art.VITAL;
            case "might" -> Art.MIGHT;
            case "momentum" -> Art.BREATH;
            case "stride" -> Art.STRIDE;
            case "focus" -> Art.GLASS;
            case "bleed" -> Art.WOUND;
            case "weakness", "curse", "sacrifice" -> Art.WARNING;
            case "mirror_first", "mirror_second" -> Art.STAR;
            case "marked" -> Art.ORDER;
            case "bastion" -> Art.BASTION;
            case "ram_wave" -> Art.RAM;
            case "dodge" -> Art.DASH;
            case "tempered", "hardened" -> Art.HARD;
            case "overload_1", "overload_2" -> Art.CHARGE;
            case "no_merchants" -> Art.MERCHANT;
            case "dawn_wreath" -> Art.CROWN;
            case "pilgrim_trail" -> Art.DASH;
            case "revive" -> Art.GRACE;
            case "no_deaths" -> Art.BANNER;
            default -> key.getPath().startsWith("hunter_") ? Art.HUNT : crest(key);
        };
    }

    static Art optionArt(Option o) {
        var art = icon(o.id());
        if (art != null || !MOD_ID.equals(o.icon().getNamespace())) return art;
        // Deal IDs can include a slot and weapon. The server supplies a stable icon for each event.
        return switch (o.icon().getPath()) {
            case "textures/gui/decline.png" -> Art.LEFT;
            case "textures/gui/evt_01.png" -> Art.WOUND;
            case "textures/gui/evt_02.png" -> Art.BOOK;
            case "textures/gui/evt_03.png" -> Art.HARD;
            case "textures/gui/evt_04.png" -> Art.RIFT;
            case "textures/gui/evt_05.png" -> Art.BATTLE;
            case "textures/gui/evt_08.png" -> Art.VITAL;
            case "textures/gui/evt_10.png" -> Art.REBOUND;
            case "textures/gui/evt_11.png" -> Art.GRACE;
            case "textures/gui/evt_12.png" -> Art.BRONZE;
            default -> null;
        };
    }

    public static void option(CitadelUi ui, Option o, int x, int y, int size) {
        var art = optionArt(o);
        if (art != null) ui.art(art, x, y, size);
        else if (!o.icon().equals(EMPTY) && Minecraft.getInstance().getResourceManager().getResource(o.icon()).isPresent())
            ui.image(o.icon(), x - size / 2, y - size / 2, size, size);
        else ui.art(Art.ROSE, x, y, size);
    }
}
