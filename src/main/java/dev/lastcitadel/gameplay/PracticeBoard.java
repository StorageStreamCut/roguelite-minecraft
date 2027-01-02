package dev.lastcitadel.gameplay;

import java.util.Locale;

/** Four short lines on the current stand. No change to the A HUD, menus or packet schema. */
final class PracticeBoard {
    private PracticeBoard() {}

    static String number(double value) {
        long tenths = Math.round(value * 10);
        return (tenths % 10 == 0) ? Long.toString(tenths / 10)
                : String.format(Locale.ROOT, "%d,%d", tenths / 10, tenths % 10);
    }

    private static String ready(int ticks) {
        return ticks == 0 ? "готово" : ((ticks + 19L) / 20) + " с";
    }

    static String text(Hero hero, PracticeReport r, boolean recent) {
        String headline = number(r.dps()) + " DPS / 5 с   ·   Урон " + number(r.total())
                + "   ·   Попадания " + r.hits();
        String sources = "Оружие " + number(r.weapon()) + "   ·   " + hero.first + " " + number(r.first())
                + "   ·   " + hero.passive + " " + number(r.passive());
        String detail = switch (hero) {
            case WARRIOR -> "Крит " + r.criticalHits() + " (" + number(r.criticalDamage()) + ")   ·   Блок "
                    + r.blocks() + "   ·   Контроль " + r.controls();
            case RANGER -> "Крит " + r.criticalHits() + "   ·   Бонусов " + r.procs()
                    + "   ·   Уклонений " + r.dodges();
            case MAGE -> "Взрывов " + r.procs() + "   ·   Заморозок " + r.controls();
            case PRIEST -> "Благодать ×" + r.procs() + "   ·   Учебное лечение +" + number(r.healed());
        };
        String status = recent && !r.effect().isEmpty() ? r.effect() :
                "I " + ready(r.firstLeft()) + "   ·   II " + ready(r.secondLeft()) + "   ·   Shift + ПКМ сброс";
        return String.join("\n", headline, sources, detail, status);
    }
}
