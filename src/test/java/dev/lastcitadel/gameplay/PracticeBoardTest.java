package dev.lastcitadel.gameplay;

import org.junit.jupiter.api.Test;
import static dev.lastcitadel.gameplay.Hero.*;
import static dev.lastcitadel.gameplay.PracticeMeter.Source.*;
import static org.junit.jupiter.api.Assertions.*;

final class PracticeBoardTest {
    @Test void compactRowsShowOnlyTheWindowAndSessionTotals() {
        var m = new PracticeMeter();
        m.hit(0, WEAPON, 7, 1, false);
        m.hit(16, FIRST, 14, 1, false);
        m.hit(16, PASSIVE, 4, 1, false);
        m.effect("Метеор · удар");
        var skills = Skills.start(MAGE).cast(0, 0, 1);
        var r = m.report(16, skills);
        String normal = "DPS 5\nУрон 25  ·  Попадания 3";
        assertEquals(normal, PracticeBoard.text(MAGE, r, false));
        assertEquals(normal + "\nПосох 7 · Метеор 14 · Перегрузка 4", PracticeBoard.text(MAGE, r, true));
        assertEquals("DPS 0\nУрон 25  ·  Попадания 3", PracticeBoard.text(MAGE, m.report(116, skills), false));
        assertEquals(r, m.report(16, skills));
    }

    @Test void detailsNeverLabelAHealBlockOrControlAsDamage() {
        var m = new PracticeMeter();
        m.cast(1);
        m.heal(4, false);
        m.proc();
        m.heal(2, true);
        String zero = "DPS 0\nУрон 0  ·  Попадания 0";
        assertEquals(zero + "\nУчебное лечение +6 · Благодать ×1",
                PracticeBoard.text(PRIEST, m.report(1, Skills.start(PRIEST)), false));

        m = new PracticeMeter();
        m.control();
        m.block(4);
        var skills = Skills.start(WARRIOR);
        assertEquals(zero + "\nБлоки 1 (4) · Контроль 1", PracticeBoard.text(WARRIOR, m.report(1, skills), true));
        m.hit(2, WEAPON, 10.5, 1.5, true);
        var hit = m.report(2, skills);
        String summary = "DPS 2,1\nУрон 10,5  ·  Попадания 1";
        assertEquals(summary, PracticeBoard.text(WARRIOR, hit, false));
        assertEquals(summary + "\nМеч 7 · Закалённый 3,5\nКриты 1 (10,5) · Блоки 1 (4) · Контроль 1",
                PracticeBoard.text(WARRIOR, hit, true));
    }

    @Test void noTitlesHintsOrEmptySourcesOnReset() {
        for (Hero hero : Hero.values()) {
            var empty = new PracticeMeter().report(0, Skills.start(hero));
            assertEquals("DPS 0\nУрон 0  ·  Попадания 0", PracticeBoard.text(hero, empty, true));
        }
    }
}
