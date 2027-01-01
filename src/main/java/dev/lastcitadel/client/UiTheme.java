package dev.lastcitadel.client;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;

/** Local display preferences. IDs are stable folder names, independent of the UI language. */
public enum UiTheme {
    GRAPHITE("graphite", "Графит",
            0xfff5f4ed, 0xffd2d5d4, 0xffb5bbb9, 0xffe6d3ac, 0xffffffff, 0xff121516, 0xff171b1c,
            0xff335b50, 0xff426e5f, 0x704d9283,
            0xff8a9196, 0xffe0877e, 0xffb34e4c, 0xff823b3b, 0xffdb8177, 0xffa94e49),
    NIGHT("night", "Полярная ночь",
            0xfff1f5fa, 0xffccd7df, 0xffadbfc8, 0xffb9d6e5, 0xffffffff, 0xff13191e, 0xff13202f,
            0xff294e70, 0xff38658d, 0x705482b2,
            0xff507fa8, 0xffe68183, 0xffbd4959, 0xff7c2d42, 0xffa8d7f0, 0xff5783b4);

    public final String id, title;
    public final int paper, label, subtle, key, highlight, base, tint, steel;
    public final int action, actionHot, selection;
    public final int healthLight, health, healthDark, allyLight, ally;
    public static final int SUCCESS = 0xffaddfc8, DANGER = 0xffffa69f;

    UiTheme(String id, String title, int paper, int label, int subtle, int key, int highlight,
            int base, int tint, int action, int actionHot, int selection, int steel, int healthLight, int health, int healthDark, int allyLight, int ally) {
        this.id = id;
        this.title = title;
        this.paper = paper;
        this.label = label;
        this.subtle = subtle;
        this.key = key;
        this.highlight = highlight;
        this.base = base;
        this.tint = tint;
        this.action = action;
        this.actionHot = actionHot;
        this.selection = selection;
        this.steel = steel;
        this.healthLight = healthLight;
        this.health = health;
        this.healthDark = healthDark;
        this.allyLight = allyLight;
        this.ally = ally;
    }

    public UiTheme other() { return this == GRAPHITE ? NIGHT : GRAPHITE; }

    static UiTheme read(Path path) throws IOException {
        if (Files.isRegularFile(path) && Files.size(path) < 64) {
            String name = Files.readString(path).strip();
            for (var theme : values()) if (theme.id.equals(name)) return theme;
        }
        return GRAPHITE;
    }

    void save(Path path) throws IOException {
        Files.createDirectories(path.getParent());
        Files.writeString(path, id + "\n");
    }
}
