package dev.lastcitadel.gameplay.tavern;

import com.google.gson.Gson;
import java.io.IOException;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Random;

/** F-R01 76d1418 is immutable. Its older figure placeholders are deliberately not deserialized. */
public final class DialogueBook {
    record Rules(int maxCharsPerLine, double[] displayDurationSec, double[] dialogueTurnGapSec,
                 double listenRadiusBlocks, double playerGreetRadiusBlocks, boolean requireLineOfSight,
                 int maxConcurrentBubblesInRadius, double bubbleCapRadiusBlocks, int npcGlobalCooldownSec,
                 boolean noImmediateRepeatVariant, double defaultNoReactionChance,
                 double noReactionDuringDialogueChance, boolean hostileInSafeLobby) {}
    record Turn(String speaker, String addressee, List<String> variants) {
        Role role() { return Role.of(speaker); }
        Role other() { return addressee.startsWith(Role.PREFIX) ? Role.of(addressee) : null; }
    }
    record Entry(String id, String category, String trigger, int priority, int cooldownSec, String repeatLimit,
                 double weight, Double noReactionChance, List<Turn> turns) {}
    private record Person(String id, String name) {}
    private record Catalog(int schema, String sceneId, Rules rules, List<Person> characters, List<Entry> dialogues) {}

    static final DialogueBook BOOK = load();
    final Rules rules;
    final Map<String, Entry> entries = new LinkedHashMap<>();
    private final Map<Role, String> names = new java.util.EnumMap<>(Role.class);

    private DialogueBook(Catalog catalog) {
        rules = catalog.rules();
        if (catalog.schema() != 1 || !"lastcitadel:scene/copper_star_evening".equals(catalog.sceneId())
                || rules.hostileInSafeLobby() || !rules.requireLineOfSight())
            throw new IllegalStateException("Unsupported tavern rules");
        for (var person : catalog.characters()) names.put(Role.of(person.id()), person.name());
        for (Entry entry : catalog.dialogues()) {
            if (entries.put(entry.id(), entry) != null || entry.turns().isEmpty() != entry.category().equals("player_ignore"))
                throw new IllegalArgumentException(entry.id());
            for (var turn : entry.turns()) {
                turn.role();
                turn.other();
                if (turn.variants().size() < 2 || turn.variants().stream().anyMatch(
                        s -> s.isBlank() || s.length() > rules.maxCharsPerLine()))
                    throw new IllegalArgumentException(entry.id());
            }
        }
        if (names.size() != Role.values().length || entries.size() != 28)
            throw new IllegalArgumentException("Incomplete F-R01");
    }

    private static DialogueBook load() {
        String path = "/data/lastcitadel/gameplay/copper-star-catalog.json";
        try (var in = new InputStreamReader(Objects.requireNonNull(DialogueBook.class.getResourceAsStream(path),
                path), StandardCharsets.UTF_8)) {
            return new DialogueBook(new Gson().fromJson(in, Catalog.class));
        } catch (IOException e) {
            throw new IllegalStateException(path, e);
        }
    }

    public static double hearing() { return BOOK.rules.listenRadiusBlocks(); }
    public static String name(Role role) { return BOOK.names.get(role); }
    int duration(String line) {
        return (int) Math.round(20 * Math.clamp(1.75 + .052 * line.length(),
                rules.displayDurationSec()[0], rules.displayDurationSec()[1]));
    }
    int gap(Random random) {
        return random.nextInt((int)(rules.dialogueTurnGapSec()[0] * 20), (int)(rules.dialogueTurnGapSec()[1] * 20) + 1);
    }
}
