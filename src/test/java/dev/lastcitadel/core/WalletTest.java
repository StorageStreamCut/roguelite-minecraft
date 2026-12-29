package dev.lastcitadel.core;

import dev.lastcitadel.core.economy.Wallet;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.*;

class WalletTest {
    @Test void onlyOneGrantAndNoNegativeTotals() {
        var wallet = new Wallet(Integer.MAX_VALUE);
        var income = UUID.randomUUID();
        assertTrue(wallet.credit(income, Integer.MAX_VALUE));
        assertFalse(wallet.credit(income, 1));
        assertFalse(wallet.credit(UUID.randomUUID(), 1));
        assertFalse(wallet.purchase(UUID.randomUUID(), -1, () -> true));
        var grants = new AtomicInteger();
        var command = UUID.randomUUID();
        for (var id : new UUID[]{command, UUID.randomUUID(), command}) {
            wallet.purchase(id, Integer.MAX_VALUE, () -> {
                grants.incrementAndGet();
                assertFalse(wallet.purchase(UUID.randomUUID(), 1, () -> true));
                return true;
            });
        }
        assertEquals(1, grants.get());
        assertEquals(0, wallet.balance());
    }
    @Test void failedOrThrowingGrantIsNotCharged() {
        var wallet = new Wallet(100);
        assertTrue(wallet.credit(UUID.randomUUID(), 20));
        var key = UUID.randomUUID();
        assertFalse(wallet.purchase(key, 3, () -> false));
        assertThrows(ArithmeticException.class, () -> wallet.purchase(key, 3, () -> { throw new ArithmeticException(); }));
        assertEquals(20, wallet.balance());
        assertTrue(wallet.purchase(key, 3, () -> true));
        assertFalse(wallet.purchase(key, 3, () -> true));
        assertEquals(17, wallet.balance());
    }
}
