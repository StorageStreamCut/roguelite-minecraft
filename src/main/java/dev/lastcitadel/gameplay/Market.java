package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.RunContext;
import java.util.List;
import java.util.UUID;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

/** BUY and REVIVE are handled by A. This choice closes the scene for the entire party. */
final class Market implements Gameplay.EncounterHandler {
    static final ResourceLocation LEAVE = id("leave_market");
    private static final Gameplay.Choice FINISH = new Gameplay.Choice(new Gameplay.Display(LEAVE,
            "Завершить покупки", "Открыть порталы для всей группы. Вернуться к торговцу будет нельзя.",
            id("textures/gui/leave_market.png")), 0, true);
    private RunContext node;
    private boolean done;

    public void init(RunContext context) {
        if (!done && node == null && context.active() && context.type() == NodeType.MERCHANT) node = context;
    }

    private boolean available() { return !done && node != null && node.active(); }

    public List<Gameplay.Choice> choices(UUID player) {
        return available() && node.members().contains(player) && node.alive(player) ? List.of(FINISH) : List.of();
    }

    public boolean choose(UUID player, ResourceLocation choice) {
        if (!LEAVE.equals(choice) || !available() || !node.leaderId().equals(player)
                || !node.members().contains(player) || !node.alive(player)) return false;
        done = node.complete();
        return done;
    }

    public void expired() {
        if (available()) done = node.complete();
    }

    public ObjectiveSnapshot snapshot() {
        return available() ? new ObjectiveSnapshot(id("market"), "Торговец · лидер завершает покупки",
                0, 0, 0, 0, 0) : ObjectiveSnapshot.IDLE;
    }

    public void tick() {}
    public void cleanup() { done = true; node = null; }
}
