package dev.lastcitadel.client;

import java.util.Map;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

/**
 * Inspection studies only. B's combat items and their inventory icons are unchanged.
 * Replace a study by an approved rig explicitly, never by a generated sprite or a missing-model cube.
 */
public final class EquipmentStudies {
    private static final int IRON = 0x435369, STEEL = 0x8999ae, EDGE = 0xd4e2eb, BLACK = 0x242439;
    private static final int WOOD = 0x633f31, LEATHER = 0x985e3a, COPPER = 0xc07b40;
    private static final int GOLD = 0xf0b95c, PALE = 0xffe6aa, WHITE = 0xfff9df, WINE = 0x782842;
    private static final int JADE = 0x338f87, MINT = 0x93f1ca, VIOLET = 0x8955c3, LILAC = 0xf1adff;
    private static final int RED = 0xf8413b, ICE = 0x4abde8;

    private static final Map<ResourceLocation, InspectionModel> STUDIES = Map.ofEntries(
            Map.entry(id("fallen_crown"), sword(true)),
            Map.entry(id("last_order"), bow(true)),
            Map.entry(id("rift"), staff(0)),
            Map.entry(id("redemption"), seal(true)),
            Map.entry(id("greatsword"), sword(false)),
            Map.entry(id("battle_axe"), axe()),
            Map.entry(id("arbalest"), crossbow()),
            Map.entry(id("swift_bow"), bow(false)),
            Map.entry(id("flame_staff"), staff(1)),
            Map.entry(id("frost_staff"), staff(2)),
            Map.entry(id("holy_sceptre"), seal(false)),
            Map.entry(id("light_chain"), flail()));

    private EquipmentStudies() {}

    public static boolean contains(ResourceLocation key) { return STUDIES.containsKey(key); }
    public static void draw(CitadelUi ui, ResourceLocation key, int x, int y, int size, float angle) {
        var study = STUDIES.get(key);
        if (study != null) study.draw(ui, x, y, size, angle);
    }

    private static void grip(InspectionModel m, int from, int to, int color, int trim) {
        m.box(0, (from + to) / 2f, 0, 2.45f, to - from, 2.45f, color);
        for (int i = from; i <= to; i += 2)
            m.box(0, i, 0, 2.64f, .35f, 2.64f, i == from || i == to ? trim : BLACK);
        m.box(0, from, 0, 3.2f, 1, 3.2f, trim);
        m.box(0, to, 0, 3.2f, 1, 3.2f, trim);
    }

    private static InspectionModel sword(boolean crown) {
        var m = new InspectionModel(-24, -10, -26);
        int trim = crown ? GOLD : STEEL, centre = crown ? WINE : IRON;
        grip(m, -23, -12, centre, trim);
        m.jewel(0, -24, 0, 4, 5, trim, crown ? PALE : EDGE);
        m.taper(0, -10, 0, 0, 17, 0, 7, 2, 5, 1.4f, EDGE);
        m.taper(0, 17, 0, 0, 25, 0, 5, 1.4f, .1f, .1f, EDGE);
        m.taper(0, -10, 0, 0, 17, 0, 5.3f, 2.5f, 3.1f, 1.8f, crown ? BLACK : IRON);
        m.taper(0, -10, 0, 0, 20, 0, 2.2f, 3, .2f, .2f, crown ? VIOLET : STEEL);
        m.box(0, -10, 0, 13, 2.5f, 4, crown ? COPPER : IRON);
        for (int s : new int[]{-1, 1}) {
            m.taper(4 * s, -10, 0, 11 * s, crown ? -6 : -12, 0, 3.4f, 4.2f, 1.2f, 2, trim);
            m.box(6 * s, -10, 0, 1.35f, 3, 4.6f, crown ? PALE : GOLD);
            if (crown) {
                m.taper(s * 5, -9, 0, s * 6, -2, 0, 2.7f, 2.7f, .3f, .3f, GOLD);
                m.jewel(10 * s, -6.5f, 0, 2, 3, WINE, LILAC);
            }
            m.jewel(0, -9, s * 2, 5, 8, trim, crown ? PALE : EDGE);
            m.jewel(0, -9, s * 3.2f, 2.7f, 5, crown ? VIOLET : WINE, crown ? LILAC : RED);
            for (int i = 0; i < 3; i++)
                m.jewel(0, -2 + 5 * i, s * (1.3f - .17f * i), .9f, 2.8f, crown ? LILAC : STEEL, WHITE);
        }
        return m.finish();
    }

    private static InspectionModel bow(boolean order) {
        var m = new InspectionModel(-28, -11, -16);
        int wood = order ? BLACK : WOOD, trim = order ? GOLD : COPPER;
        grip(m, -4, 4, order ? WINE : LEATHER, trim);
        for (int k : new int[]{-1, 1}) {
            m.taper(0, 4 * k, 0, -2, 11 * k, 0, 3.8f, 3.3f, 3, 2, wood);
            m.taper(-2, 11 * k, 0, -9, 18 * k, 0, 3, 2.1f, 1.6f, 1.5f, wood);
            m.bar(-9, 18 * k, 0, -8, 21 * k, 0, 1.4f, 1.7f, trim);
            m.bar(-8, 20 * k, 0, -12, 0, 0, .28f, .28f, order ? MINT : PALE);
            for (int s : new int[]{-1, 1}) {
                m.bar(.3f, k * 5, s * 1.5f, -2, 11 * k, s * 1.1f, .7f, .6f, trim);
                m.bar(-2, 11 * k, s * 1.1f, -8.7f, 18 * k, s * .75f, .63f, .54f, trim);
                m.jewel(-2, 11 * k, s * 1.25f, 2.8f, 4, JADE, MINT);
            }
            if (order) for (int n = 0; n < 3; n++)
                m.taper(-.8f - 2 * n, k * (6 + 3 * n), 0, 4 - 2 * n, k * (12 + 3 * n), 0,
                        2, 1.6f, .2f, .3f, n == 1 ? GOLD : PALE);
        }
        m.bar(-13, 0, 1.55f, 11, 0, 1.55f, .68f, .68f, order ? GOLD : EDGE);
        m.taper(9, 0, 1.55f, 16, 0, 1.55f, 4, 2.5f, .1f, .1f, order ? MINT : STEEL);
        for (int s : new int[]{-1, 1}) {
            m.bar(-12, s * 1.45f, 1.55f, -8, 0, 1.55f, 1.2f, .6f, order ? JADE : WINE);
            if (order) m.bar(11, 0, 1.55f, 8, s * 2.5f, 1.55f, 1, 1, GOLD);
        }
        return m.finish();
    }

    private static InspectionModel staff(int kind) {
        var m = new InspectionModel(-21, -8, -23);
        int core = kind == 0 ? VIOLET : kind == 1 ? RED : ICE;
        int light = kind == 0 ? LILAC : kind == 1 ? 0xffc15d : 0xc3ffff;
        int shaft = kind == 0 ? BLACK : kind == 1 ? WOOD : IRON;
        int trim = kind == 0 ? GOLD : kind == 1 ? COPPER : EDGE;
        m.taper(0, -23, 0, 0, 9, 0, 1.6f, 1.6f, 2.8f, 2.8f, shaft);
        m.jewel(0, -23, 0, 3.1f, 5, trim, light);
        grip(m, -10, -3, kind == 1 ? WINE : IRON, trim);
        for (int i = 0; i < 4; i++) m.box(0, i * 1.3f + 5.2f, 0, 3.3f, .73f, 3.3f, i == 2 ? core : trim);
        for (int s : new int[]{-1, 1}) {
            m.taper(0, 8, 0, 5 * s, 12, 0, 3.4f, 3.4f, 2.2f, 2.5f, trim);
            m.jewel(5 * s, 12.4f, 0, 2.6f, 4, core, light);
            if (kind == 0) {
                m.taper(5 * s, 13, 0, 7 * s, 18, 0, 2.6f, 3.8f, 1.7f, 2.4f, shaft);
                m.taper(7 * s, 18, 0, 3 * s, 23, 0, 2, 2.5f, .2f, .24f, trim);
                m.bar(s * 5, 15, 2 * s, -5 * s, 18, -2 * s, .52f, .48f, light);
                m.jewel(s * 8, 15, s, 1.4f, 2.7f, core, light);
            } else if (kind == 1) {
                m.taper(4 * s, 11, 0, 6 * s, 17 + s, 0, 2.9f, 3.8f, .18f, .4f, GOLD);
                m.taper(0, 12, 0, s * 3, 21 + s, 0, 4, 3.7f, .2f, .16f, s == 1 ? light : RED);
            } else {
                m.taper(4 * s, 11, 0, 8 * s, 20, 0, 3, 3, .15f, .15f, ICE);
                m.jewel(4 * s, 17, 0, 2.4f, 11, ICE, light);
                m.jewel(1.5f * s, 12, 1.6f, 2, 6, STEEL, WHITE);
            }
        }
        m.jewel(0, 16, 0, kind == 2 ? 5 : 6, kind == 0 ? 11 : 15, core, light);
        m.jewel(0, 16, 2.2f, 1.7f, 6, light, WHITE);
        return m.finish();
    }

    private static void ring(InspectionModel m, float x, float y, float radius, float width, int pieces, int color) {
        float lastX = x + radius, lastY = y;
        for (int i = 1; i <= pieces; i++) {
            double phase = i * Math.PI * 2 / pieces;
            float nextX = x + radius * (float)Math.cos(phase);
            float nextY = y + radius * (float)Math.sin(phase);
            m.bar(lastX, lastY, 0, nextX, nextY, 0, width, width * 1.5f, color);
            lastX = nextX;
            lastY = nextY;
        }
    }

    private static InspectionModel seal(boolean relic) {
        var m = new InspectionModel(-27, -8, relic ? -10 : -24);
        int y = relic ? 0 : 13;
        if (!relic) {
            m.box(0, -8, 0, 2.3f, 31, 2.3f, WINE);
            grip(m, -15, -8, WINE, COPPER);
            m.jewel(0, -23, 0, 4, 7, GOLD, EDGE);
            m.box(0, 5, 0, 4, 2, 4, GOLD);
        } else {
            ring(m, 0, 15, 2.4f, 1.3f, 8, GOLD);
            ring(m, 0, 0, 12, 2.3f, 16, GOLD);
            ring(m, 0, 0, 10.4f, 1.1f, 16, COPPER);
            for (int i = 0; i < 12; i++) {
                double phase = i * Math.PI / 6;
                float dx = (float)Math.cos(phase), dy = (float)Math.sin(phase);
                m.taper(11 * dx, 11 * dy, 0, 15 * dx, 15 * dy, 0, 2.3f, 3.8f, .3f, .2f, PALE);
                m.jewel(9.8f * dx, 9.8f * dy, 1.4f, 1.1f, 1.8f, WINE, RED);
            }
            for (int s : new int[]{-1, 1}) {
                m.taper(s * 5, -11, 0, s * 4, -18, 0, 3, 1, 4, 1, WINE);
                m.box(4.4f * s, -16.5f, 0, 4, .75f, 1.35f, GOLD);
            }
        }
        ring(m, 0, y, 7.5f, 1, 12, PALE);
        m.box(0, y, 0, 3, 20, 3.4f, GOLD);
        m.box(0, y + 1, 0, 16, 2.8f, 3.8f, GOLD);
        for (int s : new int[]{-1, 1}) {
            m.jewel(7.5f * s, y + 1, 0, 3, 6, GOLD, PALE);
            m.box(0, y, 1.7f * s, 1.2f, 17, .7f, WHITE);
            m.box(0, y + 1, 2 * s, 14, 1.2f, .7f, WHITE);
            m.jewel(0, y + 1, 2.2f * s, 5, 7, WINE, RED);
            m.jewel(0, y + 1, 3.7f * s, 2.1f, 3.6f, GOLD, WHITE);
        }
        m.jewel(0, y + 10, 0, 4.1f, 6, GOLD, WHITE);
        return m.finish();
    }

    private static InspectionModel axe() {
        var m = new InspectionModel(-24, -8, -31);
        m.taper(0, -21, 0, 0, 17, 0, 2.4f, 2.4f, 3.2f, 3.2f, WOOD);
        grip(m, -19, -8, LEATHER, STEEL);
        m.jewel(0, -21, 0, 4, 6, BLACK, COPPER);
        m.box(0, 10, 0, 5, 11, 5, IRON);
        for (int sign : new int[]{-1, 1}) {
            float s = sign;
            m.box(0, 10 + 5.3f * s, 0, 5.5f, 1.15f, 5.5f, GOLD);
            m.taper(0, 11, 0, 8 * s, 11, 0, 5, 5, 10, 2.7f, STEEL);
            m.taper(7 * s, 11, 0, 10 * s, 11, 0, 10, 3, 16, 1.6f, IRON);
            m.taper(10 * s, 11, 0, 12 * s, 11, 0, 16, 1.6f, 12, .3f, EDGE);
            m.jewel(0, 11, s * 2.4f, 3.6f, 6, COPPER, GOLD);
            for (int side : new int[]{-1, 1})
                m.bar(s * 2, 11, 2.5f * side, 8 * s, 11, 1.45f * side, 1, .7f, COPPER);
        }
        m.jewel(0, 17, 0, 3.4f, 7, IRON, EDGE);
        return m.finish();
    }

    private static InspectionModel crossbow() {
        var m = new InspectionModel(-29, -23, -32);
        m.taper(0, -21, 0, 0, -6, 0, 5, 6, 3.4f, 3.8f, WOOD);
        m.box(0, -21, 0, 5.8f, 1.6f, 6.7f, COPPER);
        m.box(0, 3, 0, 4, 24, 4, LEATHER);
        m.box(0, 10, 0, 9, 5, 5, IRON);
        m.box(0, -1, -3.4f, 1.5f, 4.5f, 3.5f, STEEL);
        m.bar(0, -5, -1, 0, -8, -7, 3.1f, 3.5f, WOOD);
        for (int s : new int[]{-1, 1}) {
            m.box(s * 1.52f, 2, 2, .92f, 25, 1.3f, STEEL);
            m.taper(2 * s, 10, 0, 13 * s, 7, 0, 3.7f, 4, 2, 2.2f, IRON);
            m.taper(13 * s, 7, 0, 19 * s, 2, 0, 2, 2.2f, 1.15f, 1.3f, EDGE);
            m.bar(s * 18, 3, 1, 0, -9, 3.2f, .34f, .34f, PALE);
            m.bar(s * 5, 9.2f, 1.84f, s * 13, 7, 1.25f, .8f, 1, COPPER);
            m.jewel(s * 4, 10, 2, 3, 4, COPPER, GOLD);
            m.box(s * 1.4f, -10, 0, 1, 2.3f, 5, GOLD);
            m.taper(0, -4, 3, s * 1.25f, -9, 3, .5f, .52f, 1.2f, 1, WINE);
        }
        m.bar(0, -10, 3, 0, 15, 3, 1, 1, PALE);
        m.taper(0, 13, 3, 0, 20, 3, 3.4f, 3.4f, .1f, .1f, EDGE);
        return m.finish();
    }

    private static InspectionModel flail() {
        var m = new InspectionModel(-25, -9, -23);
        m.box(0, -6, 0, 2.6f, 29, 2.6f, WINE);
        grip(m, -17, -8, WINE, GOLD);
        m.jewel(0, -21, 0, 4, 6, GOLD, WHITE);
        m.box(0, 7, 0, 4, 4, 4, GOLD);
        for (int j = 0; j < 5; j++) {
            float x = 1.5f * j, y = 10 + 2.4f * j;
            for (int s : new int[]{-1, 1}) {
                float dx = j % 2 == 0 ? 1.05f * s : 0;
                float dz = j % 2 == 0 ? 0 : 1.15f * s;
                m.bar(x - .72f + dx, y - 1.1f, dz, x + .72f + dx, y + 1.1f, dz, .63f, .63f, PALE);
                m.bar(x + dx, y, dz, x + 1.05f * s, y + 1.72f * s, 0, .62f, .62f, GOLD);
                m.bar(x - dx, y, -dz, x + 1.05f * s, y + 1.72f * s, 0, .62f, .62f, GOLD);
            }
        }
        m.jewel(9, 23, 0, 10, 11, GOLD, WHITE);
        for (int s : new int[]{-1, 1}) {
            m.jewel(9, 23, 3.7f * s, 3.5f, 8, GOLD, PALE);
            m.taper(9 + 3 * s, 23, 0, 9 + s * 8, 23, 0, 4, 4, .14f, .14f, PALE);
            m.taper(9, 23, s * 3, 9, 23, s * 7, 3, 3, .15f, .15f, WHITE);
        }
        m.jewel(9, 28, 0, 4, 8, COPPER, PALE);
        return m.finish();
    }
}
