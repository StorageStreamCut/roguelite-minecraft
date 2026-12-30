package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.RunContext;
import dev.lastcitadel.fixture.FixtureContext;
import java.lang.reflect.Proxy;
import java.util.Set;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import static dev.lastcitadel.api.Contract.*;
import static org.junit.jupiter.api.Assertions.*;

class MarketTest {
    private final FixtureContext base = new FixtureContext();
    private final UUID guest = new UUID(0, 4);
    private final RunContext node = (RunContext) Proxy.newProxyInstance(RunContext.class.getClassLoader(),
            new Class<?>[]{RunContext.class}, (proxy, method, args) -> switch (method.getName()) {
                case "type" -> NodeType.MERCHANT;
                case "members" -> Set.of(base.playerId, guest);
                case "alive" -> base.active() && (base.playerId.equals(args[0]) || guest.equals(args[0]));
                default -> method.invoke(base, args);
            });

    @Test void onlyLeaderCanLeaveOnce() {
        Market shop = new Market();
        shop.init(node);
        assertTrue(shop.choices(NONE).isEmpty());
        assertTrue(shop.choices(guest).getFirst().leaderOnly());
        assertFalse(shop.choose(guest, Market.LEAVE));
        assertFalse(shop.choose(base.playerId, id("battle_axe")));
        assertTrue(base.active());
        assertTrue(shop.choose(base.playerId, Market.LEAVE));
        assertFalse(base.active());
        assertFalse(shop.choose(base.playerId, Market.LEAVE));
        shop.cleanup();
        shop.init(node);
        assertTrue(shop.choices(base.playerId).isEmpty());
    }

    @Test void expiryDoesNotSpendCurrency() {
        Market shop = new Market();
        shop.init(node);
        assertTrue(node.wallet().credit(UUID.randomUUID(), 20));
        shop.expired();
        shop.expired();
        assertFalse(base.active());
        assertEquals(20, base.balance());
    }

    @Test void firstBattlePaysForAnOffer() {
        var e = Balance.ECONOMY;
        assertTrue(2 * e.killCredit() >= e.axeCost());
        assertThrows(IllegalArgumentException.class, () -> new Balance.Economy(2, 0, 4, 1, 2, 3, 200, 1));
        assertThrows(IllegalArgumentException.class, () -> new Balance.Economy(2, 50, 4, 2, 1, 3, 200, 1));
        assertThrows(IllegalArgumentException.class, () -> new Balance.Economy(2, 50, 4, 1, 2, 3, 200, Float.NaN));
    }
}
