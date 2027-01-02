package dev.lastcitadel.client.classselect;

import dev.lastcitadel.client.animation.ClassFigure.Layer;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class RangerExchangeTest {
    @Test void swapsUseOnlyTheApprovedHandOffsAndEnterEachIdleAtZero() {
        var bow = RangerExchange.bow();
        assertEquals(new Layer("idle", 350, 1), bow.sample(350));
        var draw = bow.toggle(350);
        var stow = draw.toggle(1530);
        for (int i = 0; i < 1180; ++i) {
            assertEquals(new Layer("stab", i, 1), draw.sample(350 + i));
            assertEquals(new Layer("stab", 2120 + i, 1), stow.sample(1530 + i));
        }
        assertEquals(new Layer("dagger_idle", 0, 1), draw.sample(1530));
        assertEquals(new Layer("idle", 0, 1), stow.sample(2710));
    }

    @Test void changingOnTheSameFrameDoesNotTeleportTheWeaponOrDelayInput() {
        var draw = RangerExchange.bow().toggle(100);
        for (var swap : new RangerExchange[] {draw, draw.toggle(1280)}) {
            for (int i = 0; i < 1180; i += 17) {
                long t = swap.started() + i;
                var reversed = swap.toggle(t);
                assertNotEquals(swap.dagger(), reversed.dagger());
                if (i > 0) {
                    assertEquals(swap.sample(t), reversed.sample(t));
                    assertEquals(swap.sample(t - i / 2), reversed.sample(t + i / 2));
                    assertEquals(swap.sample(t), reversed.toggle(t).sample(t));
                }
                assertEquals(new Layer(swap.dagger() ? "idle" : "dagger_idle", 0, 1),
                        reversed.sample(t + i));
            }
        }
    }
}
