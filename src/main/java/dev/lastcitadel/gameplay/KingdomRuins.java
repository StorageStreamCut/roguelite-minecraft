package dev.lastcitadel.gameplay;

import dev.lastcitadel.gameplay.CitadelArchitecture.Mount;
import javax.annotation.Nullable;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.phys.shapes.VoxelShape;

import static dev.lastcitadel.gameplay.CitadelArchitecture.Mount.HANGING;
import static dev.lastcitadel.gameplay.CitadelArchitecture.Mount.SCATTER;
import static dev.lastcitadel.gameplay.CitadelArchitecture.Mount.STANDING;
import static dev.lastcitadel.gameplay.CitadelArchitecture.Mount.WALL;
import static net.minecraft.world.level.block.Block.box;
import static net.minecraft.world.level.block.SoundType.CANDLE;
import static net.minecraft.world.level.block.SoundType.METAL;
import static net.minecraft.world.level.block.SoundType.STONE;
import static net.minecraft.world.level.block.SoundType.WOOD;
import static net.minecraft.world.level.block.SoundType.WOOL;
import static net.minecraft.world.phys.shapes.Shapes.or;

/** C-R03. Passive decoration only. Shapes are in sixteenths relative to each occupied cell. */
final class KingdomRuins {
    private KingdomRuins() {}

    static void register() {
        monuments();
        abbey();
        sanctuary();
        prison();
        siege();
        carts();
        heraldry();
    }

    private static void monuments() {
        stone("plinth", or(box(0,0,0,16,3,16), box(1,3,1,15,16,15)));
        part("oath", STONE, 0, STANDING, box(2,0,2,14,16,14),
                or(box(1,0,2,15,6,14), box(4,6,4,12,14,12)));
        part("mourner", STONE, 8, STANDING, box(2,0,3,14,16,14),
                or(box(0,0,3,16,6,14), box(3,6,4,13,14,13)));
        pair("wing_left", "wing_right", box(2,6,6,13,16,13), box(2,0,7,16,14,14));
        pair("wing_right", "wing_left", box(3,6,6,14,16,13), box(0,0,7,14,13,14));
        part("helm", METAL, 0, STANDING, box(4,0,3,12,9,11), null);
        stone("epitaph", or(box(1,0,4,15,3,12), box(3,3,6,13,14,10)));
        part("cross", STONE, 0, STANDING, or(box(1,0,1,15,10,15), box(6,10,6,10,16,10)),
                or(box(6,0,6,10,15,10), box(1,4,6,15,10,10)));
        stone("slab", box(0,0,0,16,9,16));
    }

    private static void abbey() {
        stone("foot", or(box(0,0,0,16,4,16), box(1,4,1,15,16,15)));
        stone("flute", box(2.5,0,2.5,13.5,16,13.5));
        stone("break", or(box(3,0,3,13,7,13), box(3,7,4,9,12,12)));
        stone("drum", or(box(1,0,4,15,12,12), box(1,3,2,15,10,14)));
        stone("cap", or(box(2,0,2,14,9,14), box(0,9,0,16,16,16)));
        stone("shard", or(box(2,0,2,14,7,14), box(5,7,5,11,13,11)));
        // Each springer starts three cells above the floor. The keystone starts at four.
        var left = or(box(0,0,3,4,8,13), box(0,8,2,8,13,14), box(0,13,2,11,16,14));
        var right = or(box(12,0,3,16,8,13), box(8,8,2,16,13,14), box(5,13,2,16,16,14));
        pair("span_left", "span_right", left,
                or(box(2,0,2,13,6,14), box(8,6,2,16,11,14)));
        pair("span_right", "span_left", right,
                or(box(3,0,2,14,6,14), box(0,6,2,8,11,14)));
        pair("spur_left", "spur_right", left, box(2,0,3,10,7,13));
        pair("spur_right", "spur_left", right, box(6,0,3,14,5,13));
        stone("key", or(box(0,6,2,16,15,14), box(5,2,4,11,16,12)));
        stone("crown", or(box(2,0,3,14,6,13), box(5,6,5,11,14,11)));
    }

    private static void sanctuary() {
        part("chalice", STONE, 12, STANDING,
                or(box(0,0,0,16,4,16), box(3,4,3,13,16,13)), box(1,0,1,15,6,15));
        part("lectern", WOOD, 0, STANDING, box(2,0,3,14,16,13),
                or(box(0,0,2,16,5,14), box(1,5,8,15,9,14)));
        part("votive", CANDLE, 12, STANDING,
                or(box(2,0,2,14,5,14), box(4,5,4,12,11,12)), null);
        stone("root", or(box(0,0,0,16,5,16), box(2,5,2,14,16,14)));
        part("rune", STONE, 4, STANDING, box(3,0,3,13,16,13), null);
        part("eye", METAL, 9, STANDING, box(1,0,4,15,16,12), null);
        stone("point", or(box(3,0,3,13,7,13), box(5,7,5,11,13,11)));
        stone("split", or(box(3,0,3,13,6,13), box(4,6,5,8,14,11)));
    }

    private static void prison() {
        part("gibbet", METAL, 0, HANGING, box(1,0,1,15,16,15),
                or(box(1,0,1,15,8,15), box(4,8,4,12,14,12), box(7,14,7,9,16,9)));
        part("cage", METAL, 0, STANDING, box(2,0,2,14,13,14), null);
        part("chain", SoundType.CHAIN, 0, Mount.CHAIN,
                or(box(6,0,6,10,15,10), box(4,15,4,12,16,12)), null);
        part("fetters", SoundType.CHAIN, 0, HANGING,
                or(box(1,2,7,15,8,9), box(3,8,7,13,14,9), box(7,14,7,9,16,9)), null);
        part("manacles", SoundType.CHAIN, 0, WALL, box(0,2,9,16,15,16), null);
    }

    private static void siege() {
        var rack = or(box(0,0,2,16,3,14), box(1,3,4,15,16,11));
        part("blades", WOOD, 0, STANDING, rack,
                or(box(1,0,5,15,5,10), box(6,5,5,10,14,8)));
        part("pikes", WOOD, 0, STANDING, rack, box(2,0,5,15,12,8));
        part("stakes", WOOD, 0, STANDING,
                or(box(0,0,6,16,7,13), box(1,7,4,15,12,10)), null);
        part("mantlet", WOOD, 0, STANDING,
                or(box(0,0,2,16,16,7), box(1,0,7,4,5,15), box(12,0,7,15,5,15)),
                or(box(1,0,3,15,6,7), box(4,6,3,12,11,7)));
        part("chips", STONE, 0, SCATTER, box(1,0,2,15,4,14), null);
        part("scrap", METAL, 0, SCATTER, box(2,0,2,15,2,14), null);
    }

    private static void carts() {
        for (boolean near : new boolean[]{true, false}) {
            String side = near ? "_near" : "_far";
            var bed = box(0,6,near ? 4 : 0,16,16,near ? 16 : 12);
            var wheel = box(1,0,near ? 1 : 12,15,13,near ? 4 : 15);
            var tilt = box(0,0,near ? 5 : 0,16,13,near ? 16 : 11);
            part("axle" + side, WOOD, 0, STANDING, or(bed, wheel), tilt);
            part("bed" + side, WOOD, near ? 7 : 0, STANDING, or(bed, wheel),
                    or(box(0,0,near ? 5 : 0,8,13,near ? 16 : 11),
                            box(8,0,near ? 4 : 0,16,4,near ? 16 : 12)));
            part("yoke" + side, WOOD, 0, STANDING,
                    or(box(0,7,6,16,10,10), box(11,7,near ? 6 : 0,14,10,near ? 16 : 10)), null);
        }
        part("tumbril", WOOD, 0, STANDING,
                or(box(0,6,3,16,15,13), box(2,0,1,14,11,4), box(2,0,12,14,11,15)),
                box(2,0,5,9,4,11));
        part("shafts", WOOD, 0, STANDING,
                or(box(1,0,4,4,8,12), box(0,6,4,16,8,6), box(0,6,10,16,8,12)), null);
    }

    private static void heraldry() {
        for (String house : new String[]{"crown", "stag"}) {
            part("banner_" + house, WOOL, 0, WALL, box(1,1,10,15,16,12), box(0,0,9,16,16,16));
            part("arms_" + house, METAL, 0, WALL, box(1,1,10,15,16,16), null);
        }
    }

    private static void stone(String name, VoxelShape shape) {
        part(name, STONE, 0, STANDING, shape, null);
    }

    private static void part(String name, SoundType sound, int light, Mount mount,
                             VoxelShape lower, @Nullable VoxelShape upper) {
        CitadelArchitecture.add("ash_" + name, sound, light, mount, null, lower, upper);
    }

    private static void pair(String name, String other, VoxelShape lower, VoxelShape upper) {
        CitadelArchitecture.add("ash_" + name, STONE, 0, STANDING, "ash_" + other, lower, upper);
    }
}
