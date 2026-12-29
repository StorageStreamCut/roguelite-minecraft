package dev.lastcitadel.gameplay;

import static dev.lastcitadel.api.Contract.*;

final class Clearance extends Dungeon {
    private int goal;
    @Override void begin() {
        spawnInitial();
        goal = enemies.size();
    }
    @Override void update() {
        // Resolve on tick to give a simultaneous wipe priority.
        if (enemies.isEmpty()) success();
    }
    @Override public ObjectiveSnapshot snapshot() {
        return new ObjectiveSnapshot(id("clearance"), "Зачистка", kills, goal, left(), 0, 0);
    }
}
