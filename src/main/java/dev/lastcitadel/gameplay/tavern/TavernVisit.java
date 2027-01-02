package dev.lastcitadel.gameplay.tavern;

import java.util.List;
import java.util.Optional;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.bus.api.Event;
import net.neoforged.neoforge.common.NeoForge;

/**
 * Local server event, never a payload. A can claim presentation and retain this short-lived
 * capability in its own server-side card. A still checks lobby membership, phase and revision.
 */
public final class TavernVisit extends Event {
    static final int TIMEOUT = 400;
    private final ServerPlayer player;
    private final Patron patron;
    private final String words;
    private final long expires;
    private boolean claimed;

    TavernVisit(ServerPlayer player, Patron patron, String words, long now) {
        this.player = player;
        this.patron = patron;
        this.words = words;
        expires = now + TIMEOUT;
    }

    public ServerPlayer player() { return player; }
    public String npcId() { return patron.role().npcId(); }
    public String name() { return DialogueBook.name(patron.role()); }
    public String words() { return words; } // Empty means deliberate silence. No placeholder bubble.
    public List<Meal> offers() { return Meal.offers(npcId()); }

    public boolean valid(ServerPlayer sender) {
        return sender == player && sender.server.isSameThread() && patron.availableTo(sender)
                && sender.level().getGameTime() < expires && CopperStar.current(sender, this);
    }

    /** Re-resolve by ID against the server catalogue at the time of selection. */
    public Optional<Meal> offer(ServerPlayer sender, String offerId) {
        return claimed && valid(sender) ? Meal.find(npcId(), offerId) : Optional.empty();
    }

    public boolean claim() {
        if (claimed || !valid(player)) return false;
        claimed = true;
        return true;
    }

    public void close() {
        if (player.server.isSameThread()) CopperStar.close(player, this);
    }

    void present() {
        NeoForge.EVENT_BUS.post(this);
        if (claimed) return;
        close();
        if (!words.isEmpty()) player.displayClientMessage(Component.literal(name() + "  ").withColor(0xffcd83)
                .append(Component.literal(words).withColor(0xfff0d7)), true);
    }
}
