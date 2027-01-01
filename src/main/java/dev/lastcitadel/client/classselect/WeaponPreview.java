package dev.lastcitadel.client.classselect;

import dev.lastcitadel.client.CitadelUi;
import dev.lastcitadel.gameplay.Hero;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.client.CitadelUi.Art;

/** The only presentation layer to replace when the world artist supplies the 3D previews.
 *  Illustrations identify the class. They never select a loadout or spawn an item. */
enum WeaponPreview {
    SWORD("sword", Art.SWORD, 891, 686, 112),
    BOW("bow", Art.BOW, 937, 690, 96),
    STAFF("staff", Art.STAFF, 950, 688, 100),
    BOOK("book", Art.BOOK, 1033, 695, 213);

    private final ResourceLocation texture;
    final Art mark;
    private final int x, y, radius;

    WeaponPreview(String name, Art mark, int x, int y, int radius) {
        this.texture = CitadelUi.texture("weapons/" + name);
        this.mark = mark;
        this.x = x;
        this.y = y;
        this.radius = radius;
    }

    static WeaponPreview of(Hero hero) {
        return switch (hero) {
            case WARRIOR -> SWORD;
            case RANGER -> BOW;
            case MAGE -> STAFF;
            case PRIEST -> BOOK;
        };
    }

    void draw(CitadelUi ui) {
        ui.shade(x, y, radius, this == BOOK ? 49 : 13, this == BOOK ? .45f : .65f);
        ui.image(texture, 720, 0, 720, 740);
    }
}
