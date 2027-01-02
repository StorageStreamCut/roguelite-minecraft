package dev.lastcitadel.gameplay;

import java.util.Locale;
import java.util.StringJoiner;

/** Only the personal measurements above the focused stand. */
final class PracticeBoard {
    private PracticeBoard() {}

    static String number(double value) {
        long tenths = Math.round(value * 10);
        return (tenths % 10 == 0) ? Long.toString(tenths / 10)
                : String.format(Locale.ROOT, "%d,%d", tenths / 10, tenths % 10);
    }

    static String text(Hero hero, PracticeReport r, boolean details) {
        var rows = new StringJoiner("\n");
        rows.add("DPS " + number(r.dps()));
        rows.add("Урон " + number(r.total()) + "  ·  Попадания " + r.hits());

        if (!details && r.hits() > 0) return rows.toString();

        var damage = new StringJoiner(" · ");
        if (r.weapon() > 0) damage.add(switch (hero) {
            case WARRIOR -> "Меч ";
            case RANGER -> "Оружие ";
            case MAGE -> "Посох ";
            case PRIEST -> "Жезл ";
        } + number(r.weapon()));
        if (r.first() > 0) damage.add((hero == Hero.RANGER ? "Шквал" : hero.first) + " " + number(r.first()));
        if (r.second() > 0) damage.add(hero.second + " " + number(r.second()));
        if (r.passive() > 0) damage.add(hero.passive + " " + number(r.passive()));
        if (damage.length() > 0) rows.add(damage.toString());

        // These are not damage sources. Grace is already included in the sample heal.
        var effects = new StringJoiner(" · ");
        if (r.criticalHits() > 0) effects.add("Криты " + r.criticalHits() + " (" + number(r.criticalDamage()) + ")");
        if (r.blocks() > 0) effects.add("Блоки " + r.blocks() + " (" + number(r.blocked()) + ")");
        if (r.dodges() > 0) effects.add("Уклонения " + r.dodges());
        if (r.controls() > 0) effects.add("Контроль " + r.controls());
        if (r.healed() > 0) effects.add("Учебное лечение +" + number(r.healed()));
        if (hero == Hero.PRIEST && r.procs() > 0) effects.add("Благодать ×" + r.procs());
        if (effects.length() > 0) rows.add(effects.toString());
        return rows.toString();
    }
}
