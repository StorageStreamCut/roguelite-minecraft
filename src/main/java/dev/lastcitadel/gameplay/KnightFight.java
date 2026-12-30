package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.RunContext;
import java.util.UUID;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

/** The only reward signal is completion. NodeCommerce draws the guaranteed rare pool. */
final class KnightFight implements Gameplay.EncounterHandler {
    private RunContext node;
    private Revenant knight;
    private boolean ended;
    private int time;

    public void init(RunContext run) {
        if (ended || node != null || !run.active()) return;
        node = run;
        if (node.type() == NodeType.MINIBOSS)
            knight = run.rooms().stream().filter(r -> r.template().role() == Role.MINIBOSS)
                    .flatMap(r -> r.markers().stream()).filter(m -> m.type() == MarkerType.ENEMY)
                    .findFirst().map(m -> Revenant.spawn(run,Dungeon.feet(m),Bestiary.Kind.KNIGHT,Bestiary.Affix.NONE))
                    .orElse(null);
        if (knight == null) fail("Нет места для Рыцаря Чёрной Стражи");
    }

    private void fail(String message) {
        ended = true;
        node.fail(message);
    }

    public void tick() {
        if (ended || knight == null || !node.active()) return;
        if (node.members().stream().noneMatch(node::alive)) fail("Группа погибла");
        else if (!knight.present()) fail("Рыцарь исчез");
        else if (++time > Dungeon.RULES.timeLimit()) fail("Время дуэли истекло");
        else knight.ai.tick();
    }

    public ObjectiveSnapshot snapshot() {
        if (knight == null) return ObjectiveSnapshot.IDLE;
        String suffix = knight.ai.recovering() ? " · уязвим" : !knight.windingUp() ? ""
                : knight.threat().shape() == Threat.Shape.CHARGE ? " · рывок в линию" : " · удар по кругу";
        return new ObjectiveSnapshot(id("black_guard"),Bestiary.Kind.KNIGHT.title + suffix,
                0,0,Math.max(0,Dungeon.RULES.timeLimit()-time),knight.getHealth()/knight.getMaxHealth(),1);
    }

    public void onDeath(UUID entity, UUID killer) {
        if (ended || knight == null || !node.active() || !node.owns(entity) || !entity.equals(knight.getUUID())) return;
        ended = true;
        if (node.members().stream().anyMatch(node::alive)) node.complete();
        else node.fail("Группа погибла");
    }

    public void cleanup() {
        ended = true;
        if (knight != null) knight.discard();
        knight = null;
        node = null;
    }
}
