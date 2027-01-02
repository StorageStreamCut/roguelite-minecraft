package dev.lastcitadel;

import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.world.entity.Interaction;

/** Local presentation hints on vanilla Interaction entities. They never authorize a server action. */
public enum StationFocus {
    MERCHANT("lastcitadel.station.merchant", "Торговец");

    private final String key, title;

    StationFocus(String key, String title) {
        this.key = key;
        this.title = title;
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
