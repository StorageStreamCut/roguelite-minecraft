package dev.lastcitadel.api;

import java.util.Optional;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

/** Register B's class screen and HUD from the physical client. Contains no client-only class references. */
public final class ClientBridge {
    private ClientBridge() {}
    private static Consumer<View> observer = snapshot -> {};
    private static Consumer<View> screens = snapshot -> {};
    private static Consumer<Intent> transport = intent -> {};
    private static View last;

    public static void onSnapshot(Consumer<View> receiver) { observer = receiver; }
    public static Optional<View> current() { return Optional.ofNullable(last); }
    public static void send(Verb verb, UUID target, ResourceLocation key, int value) {
        if (last != null) transport.accept(last.intent(verb, target, key, value));
    }
    public static void install(Consumer<View> handler, Consumer<Intent> send) {
        screens = handler;
        transport = send;
    }
    public static void receive(View view) {
        last = view;
        screens.accept(view);
        observer.accept(view);
    }
    public static void clear() { last = null; }
}
