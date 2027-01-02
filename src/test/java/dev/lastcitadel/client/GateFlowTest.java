package dev.lastcitadel.client;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

final class GateFlowTest {
    @Test void readinessChangesSpeedWithoutResettingThePhase() {
        var flow = new GateFlow();
        flow.tick(false);
        assertEquals(0, flow.offset(.5f));
        double end = 0;
        for (int tick = 0; tick < 60; tick++) {
            flow.tick(tick < 20);
            assertEquals(end, flow.offset(0), 1e-8);
            assertEquals((end + flow.offset(1)) / 2, flow.offset(.5f), 1e-8);
            double step = flow.offset(1) - end;
            if (tick >= 11 && tick < 20) assertEquals(.05, step, 1e-8);
            if (tick >= 32) assertEquals(0, step, 1e-8);
            assertTrue(step >= 0 && step <= .050001);
            end = flow.offset(1);
        }
        flow.reset();
        assertEquals(0, flow.offset(1));
    }
}
