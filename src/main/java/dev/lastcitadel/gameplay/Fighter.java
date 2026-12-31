package dev.lastcitadel.gameplay;

import java.util.UUID;
import net.minecraft.server.level.ServerLevel;
import static dev.lastcitadel.gameplay.Hero.*;

/** Run-scoped mutable state, copied on death. No world or entity references. */
final class Fighter {
    final Hero hero;
    Build build = new Build();
    Skills skills;
    Loadout kit;
    long nextShot, nextFeedback;
    int magicHits;
    long nextRelic, nextHeal, markUntil;
    UUID mark;
    private UUID prey;
    private int chain;
    private long expires;

    Fighter(Hero hero, Loadout kit) {
        this.hero = hero;
        this.kit = kit;
        skills = Skills.start(hero);
    }

    Fighter copy() {
        var copy = new Fighter(hero, kit);
        copy.skills = skills;
        copy.build = build.copy();
        copy.magicHits = magicHits;
        copy.nextShot = nextShot;
        copy.nextRelic = nextRelic;
        copy.nextHeal = nextHeal;
        copy.markUntil = markUntil;
        copy.mark = mark;
        copy.prey = prey;
        copy.chain = chain;
        copy.expires = expires;
        return copy;
    }

    void clearMark(ServerLevel level, UUID owner) {
        if (mark != null && level.getEntity(mark) instanceof Revenant target) target.order(owner, 0);
        mark = null;
        markUntil = 0;
    }

    void resetTargets(ServerLevel level, UUID owner) {
        clearMark(level, owner);
        prey = null;
        chain = 0;
        expires = 0;
    }

    void lost(UUID target) {
        if (target.equals(mark)) {
            mark = null;
            markUntil = 0;
        }
        if (target.equals(prey)) {
            prey = null;
            chain = 0;
            expires = 0;
        }
    }

    float hunt(UUID target, long tick) {
        return hero == RANGER && target.equals(prey) && tick < expires ? 1 + chain * RANGER.value("bonus") : 1;
    }

    int hunter(long tick) { return hero == RANGER && tick < expires ? chain : 0; }

    boolean hit(UUID target, long tick) {
        if (hero == RANGER) {
            chain = tick < expires && target.equals(prey) ? Math.min(chain + 1, RANGER.ticks("cap")) : 1;
            prey = target;
            expires = tick + RANGER.ticks("combo");
        }
        if (hero != MAGE) return false;
        magicHits = (magicHits + 1) % 3;
        return magicHits == 0;
    }
}
