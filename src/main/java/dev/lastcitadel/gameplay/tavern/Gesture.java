package dev.lastcitadel.gameplay.tavern;

import net.minecraft.nbt.CompoundTag;

/** Transient server decision. No player names, UUIDs or client-selected lines on the wire. */
public record Gesture(Kind kind, long start, int ticks, String words, float look) {
    public enum Kind { NONE, TALK, LISTEN, GREET, SIP, TOAST, LADLE, WATCH }
    static final Gesture NONE = new Gesture(Kind.NONE, 0, 0, "", 0);

    public boolean active(double clock) { return clock >= start && clock < start + ticks; }
    public boolean speaking() { return !words.isEmpty(); }
    public long end() { return start + ticks; }

    CompoundTag pack() {
        var tag = new CompoundTag();
        tag.putByte("kind", (byte)kind.ordinal());
        tag.putLong("start", start);
        tag.putInt("ticks", ticks);
        tag.putString("line", words);
        tag.putFloat("look", look);
        return tag;
    }

    static Gesture unpack(CompoundTag t) {
        return new Gesture(Kind.values()[t.getByte("kind")], t.getLong("start"), t.getInt("ticks"),
                t.getString("line"), t.getFloat("look"));
    }
}
