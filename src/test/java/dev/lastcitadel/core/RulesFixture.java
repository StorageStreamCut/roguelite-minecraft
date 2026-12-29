package dev.lastcitadel.core;

import java.io.IOException;
import java.io.StringReader;
import java.nio.file.Files;
import java.nio.file.Path;

public final class RulesFixture {
    public static String json() {
        try {
            return Files.readString(Path.of("src/main/resources/data/lastcitadel/run/rules.json"));
        } catch (IOException e) { throw new AssertionError(e); }
    }
    public static Rules defaults() { return Rules.read(new StringReader(json())); }
}
