package dev.lastcitadel.gameplay;

import com.google.gson.Gson;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Objects;
import java.util.Map;
import com.google.gson.reflect.TypeToken;

/** Server defaults in the mod resources. Fail at startup instead of starting a broken run. */
final class Balance {
    private Balance() {}

    static String number(double value) {
        return java.math.BigDecimal.valueOf(value).setScale(3,java.math.RoundingMode.HALF_UP)
                .stripTrailingZeros().toPlainString().replace('.',',');
    }

    static String seconds(int ticks) { return number(ticks / 20d) + " с"; }

    static final Economy ECONOMY = load("economy", Economy.class);

    static final Map<String,Shot> SHOTS = load("shots", new TypeToken<Map<String,Shot>>() {});

    record Shot(int interval, float damage, int range) {
        Shot {
            Balance.range("interval", interval, 2, 200);
            Balance.range("damage", damage, .1, 100);
            Balance.range("range", range, 2, 48);
        }
    }

    static <T> T load(String name, Class<T> type) { return load(name, TypeToken.get(type)); }

    static <T> T load(String name, TypeToken<T> type) {
        String path = "/data/lastcitadel/gameplay/" + name + ".json";
        try (var in = new InputStreamReader(Objects.requireNonNull(Balance.class.getResourceAsStream(path)),
                StandardCharsets.UTF_8)) {
            return Objects.requireNonNull(new Gson().fromJson(in, type));
        } catch (IOException | RuntimeException e) {
            throw new IllegalStateException("Invalid Last Citadel balance: " + path, e);
        }
    }

    static void range(String field, double value, double min, double max) {
        if (!Double.isFinite(value) || value < min || value > max)
            throw new IllegalArgumentException(field + " must be in [" + min + ", " + max + "]");
    }

    record Economy(int killCredit, int offerTicks, int axeCost, int bronze, int silver, int gold, int chestWait, float rest) {
        Economy {
            range("killCredit", killCredit, 1, 1000);
            range("offerTicks", offerTicks, 20, 72000);
            range("axeCost", axeCost, 1, 10000);
            range("bronze", bronze, 1, 10000);
            range("silver", silver, bronze, 10000);
            range("gold", gold, silver, 10000);
            range("chestWait", chestWait, 40, 600);
            range("rest", rest, .01, 1);
        }
    }
}
