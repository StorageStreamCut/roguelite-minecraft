package dev.lastcitadel.gameplay;

import java.util.ArrayDeque;
import java.util.Random;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.gameplay.PracticeMeter.Source.*;
import static org.junit.jupiter.api.Assertions.*;

final class PracticeMeterTest {
    private static final Skills IDLE = Skills.start(Hero.MAGE);

    @Test void fixedWindowDropsTheLeftBoundaryButKeepsTheSession() {
        var meter = new PracticeMeter();
        meter.hit(0, WEAPON, 5, 1, false);
        meter.hit(0, WEAPON, 10, 1, false);
        meter.hit(1, FIRST, 15, 1, true);
        assertEquals(3, meter.report(0, IDLE).dps());
        assertEquals(6, meter.report(99, IDLE).dps());
        assertEquals(3, meter.report(100, IDLE).dps());
        assertEquals(0, meter.report(101, IDLE).dps());
        assertEquals(30, meter.report(101, IDLE).total());
        meter.hit(200, PASSIVE, 4, 1, false);
        var r = meter.report(200, IDLE);
        assertEquals(.8, r.dps(), 1e-10);
        assertEquals(34, r.total());
        assertEquals(4, r.hits());
    }

    @Test void oneConfirmedHitCountsOnceEvenWhenCriticalAndBoosted() {
        var meter = new PracticeMeter();
        meter.hit(7, WEAPON, 12, 1.5, true);
        meter.hit(7, FIRST, 7.5, 1.25, false);
        meter.hit(7, SECOND, .5, 1, false);
        var r = meter.report(8, IDLE);
        assertEquals(8, r.weapon());
        assertEquals(6, r.first());
        assertEquals(.5, r.second());
        assertEquals(5.5, r.passive());
        assertEquals(20, r.total());
        assertEquals(4, r.dps());
        assertEquals(3, r.hits());
        assertEquals(1, r.criticalHits());
        assertEquals(12, r.criticalDamage());
        assertEquals(2, r.procs());
    }

    @Test void rejectsInvalidDeltasAndSeparatesNonDamageActions() {
        var m = new PracticeMeter();
        for (double d : new double[]{0, -2, Double.NaN, Double.POSITIVE_INFINITY}) {
            m.hit(100, FIRST, d, 1, true);
            m.hit(100, WEAPON, 10, d, false);
            m.heal(d, true);
            m.block(d);
        }
        m.cast(0);
        m.cast(1);
        m.cast(2);
        m.block(3);
        m.dodge();
        m.control();
        m.heal(.25, false);
        m.heal(1, true);
        var r = m.report(100, IDLE.cast(0, 100, 1));
        assertEquals(0, r.dps());
        assertEquals(0, r.hits());
        assertEquals(0, r.criticalHits());
        assertEquals(1, r.firstCasts());
        assertEquals(1, r.secondCasts());
        assertEquals(1, r.blocks());
        assertEquals(3, r.blocked());
        assertEquals(1, r.dodges());
        assertEquals(1, r.controls());
        assertEquals(1.25, r.healed());
        assertEquals(1, r.graceHealing());
        assertEquals(Hero.MAGE.baseCooldown(0), r.firstLeft());
        assertEquals(0, r.secondLeft());
    }

    @Test void boundedRingMatchesIndependentFiveSecondSumAcrossWraparoundAndPauses() {
        record Hit(long tick, double damage) {}
        var history = new ArrayDeque<Hit>();
        var random = new Random(401);
        var m = new PracticeMeter();
        double total = 0;
        long tick = (long) Integer.MAX_VALUE - 10;
        for (int i = 0; i < 10_000; i++) {
            tick += random.nextInt(i % 100 == 0 ? 1500 : 5);
            double damage = (1 + random.nextInt(20)) * .25;
            total += damage;
            history.add(new Hit(tick, damage));
            while (history.getFirst().tick() <= tick - 100) history.removeFirst();
            m.hit(tick, WEAPON, damage, 1, false);
            var report = m.report(tick, IDLE);
            assertEquals(history.stream().mapToDouble(Hit::damage).sum() / 5, report.dps(), 1e-9);
            assertEquals(total, report.total());
        }
    }
}
