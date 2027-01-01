package dev.lastcitadel.exhibit;

import dev.lastcitadel.client.animation.ClassFigure;

/** A single opt-in development recording. */
interface Film {
    String hero();
    String title();
    int tint();
    double duration();
    Study.Frame pose(ClassFigure figure, double seconds);

    default String filename() {
        return hero();
    }
}
