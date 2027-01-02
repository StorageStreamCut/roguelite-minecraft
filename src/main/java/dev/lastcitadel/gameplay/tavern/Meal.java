package dev.lastcitadel.gameplay.tavern;

import java.util.List;
import java.util.Optional;

/** Server catalogue for Holt. Values are proposals for the first fight, never lobby modifiers. */
public enum Meal {
    STEW("copper_pot", "Похлёбка «Медный котёл»", Effect.SHIELD_HP, 2, 600),
    BREW("fair_wind", "Взвар «Попутный ветер»", Effect.MOVE_PERCENT, 4, 400),
    PIE("second_watch", "Пирог «Вторая вахта»", Effect.FIRST_COOLDOWN_PERCENT, 10, 600);

    public enum Effect { SHIELD_HP, MOVE_PERCENT, FIRST_COOLDOWN_PERCENT }

    private static final List<Meal> MENU = List.of(values());
    public final String offerId;
    public final String title;
    public final Effect effect;
    public final int amount;
    public final int durationTicks;

    Meal(String key, String title, Effect effect, int amount, int durationTicks) {
        this.offerId = "lastcitadel:copper_star/" + key;
        this.title = title;
        this.effect = effect;
        this.amount = amount;
        this.durationTicks = durationTicks;
    }

    public String description() {
        int seconds = durationTicks / 20;
        return switch (effect) {
            case SHIELD_HP -> "Щит на " + amount + " HP до " + seconds + " с";
            case MOVE_PERCENT -> "+" + amount + "% к скорости на " + seconds + " с";
            case FIRST_COOLDOWN_PERCENT -> "−" + amount + "% к откату первого умения за " + seconds + " с";
        };
    }

    public static List<Meal> offers(String npcId) {
        return Role.HOLT.npcId().equals(npcId) ? MENU : List.of();
    }

    /** Catalogue lookup is not permission. Recheck the live visit before reserving. */
    public static Optional<Meal> find(String npcId, String offerId) {
        return offers(npcId).stream().filter(meal -> meal.offerId.equals(offerId)).findFirst();
    }
}
