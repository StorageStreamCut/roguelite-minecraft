package dev.lastcitadel;

import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.world.entity.Interaction;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;

/** Local presentation hints on vanilla Interaction entities. They never authorize a server action. */
public enum StationFocus {
    MERCHANT("lastcitadel.station.merchant", "Торговец"),
    ROUTE("lastcitadel.station.route", "Выбор маршрута");

    public static final double REACH = 4.5;

    private final String key, title;

    StationFocus(String key, String title) {
        this.key = key;
        this.title = title;
    }

    /** The vanilla Interaction eye can be near the floor. A gap there must not expose the counter. */
    public static boolean counterVisible(Player viewer, Interaction hit) {
        var face = hit.position().add(0, 1.5, 0);
        return viewer.hasLineOfSight(hit) && viewer.level().clip(new ClipContext(viewer.getEyePosition(), face,
                ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, viewer)).getType() == HitResult.Type.MISS;
    }

    public void mark(Interaction hit) {
        hit.setCustomName(Component.translatableWithFallback(key, title));
        hit.setCustomNameVisible(false);
    }

    public boolean matches(Interaction hit) {
        var name = hit.getCustomName();
        return name != null && name.getContents() instanceof TranslatableContents text && key.equals(text.getKey());
    }
}
