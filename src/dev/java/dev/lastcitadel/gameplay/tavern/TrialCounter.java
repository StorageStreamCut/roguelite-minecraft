package dev.lastcitadel.gameplay.tavern;

import java.util.IdentityHashMap;
import java.util.Map;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.ClickType;
import net.minecraft.world.inventory.DataSlot;
import net.minecraft.world.inventory.MenuType;
import net.minecraft.world.item.ItemStack;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.entity.player.PlayerEvent;
import net.neoforged.neoforge.event.server.ServerStoppedEvent;
import net.neoforged.neoforge.registries.RegisterEvent;
import static dev.lastcitadel.api.Contract.*;

/** Dev only. Vanilla menu buttons and server data slots, no inventory, custom payload or shared verb. */
@EventBusSubscriber(modid = MOD_ID)
public final class TrialCounter extends AbstractContainerMenu {
    public static final String PROBE = "copper-star";
    private static final Map<MinecraftServer, TrialOrders> STANDS = new IdentityHashMap<>();
    private static MenuType<TrialCounter> type;
    private final DataSlot revision = addDataSlot(DataSlot.standalone());
    private final DataSlot state = addDataSlot(DataSlot.standalone());
    private final TavernVisit visit;

    public static MenuType<TrialCounter> type() { return type; }

    @SubscribeEvent public static void register(RegisterEvent event) {
        if (PROBE.equals(System.getProperty("lastcitadel.probe")) && event.getRegistryKey().equals(Registries.MENU)) {
            type = new MenuType<>((id, inv) -> new TrialCounter(id, null), FeatureFlags.DEFAULT_FLAGS);
            event.register(Registries.MENU, id("dev_holt"), () -> type);
        }
    }

    @SubscribeEvent public static void open(TavernVisit visit) {
        if (type == null || visit.offers().isEmpty() || !visit.claim()) return;
        var player = visit.player();
        var provider = new SimpleMenuProvider((id, inv, p) -> new TrialCounter(id, visit),
                Component.literal(visit.words()));
        if (player.openMenu(provider).isEmpty()) visit.close();
    }

    static TrialOrders orders(ServerPlayer player) {
        return STANDS.computeIfAbsent(player.server, unused -> new TrialOrders());
    }

    @SubscribeEvent public static void stopped(ServerStoppedEvent event) { STANDS.remove(event.getServer()); }
    @SubscribeEvent public static void left(PlayerEvent.PlayerLoggedOutEvent event) { clear(event.getEntity()); }
    @SubscribeEvent public static void moved(PlayerEvent.PlayerChangedDimensionEvent event) { clear(event.getEntity()); }

    private static void clear(Player player) {
        if (player instanceof ServerPlayer p && STANDS.containsKey(p.server)) STANDS.get(p.server).clear(p.getUUID());
    }

    private TrialCounter(int id, TavernVisit visit) {
        super(type, id);
        this.visit = visit;
        if (visit != null) sync(visit.player());
    }

    private void sync(ServerPlayer player) {
        var slot = orders(player).get(player.getUUID());
        revision.set(slot.revision());
        state.set(slot.choice() == null ? 0 : (slot.choice().ordinal() + 1) | (slot.replaced() ? 4 : 0));
    }

    public Meal choice() {
        int n = state.get() & 3;
        return n == 0 ? null : Meal.values()[n - 1];
    }
    public boolean replaced() { return (state.get() & 4) != 0; }

    /** Only this local menu knows about button numbers. Zero cancels the reservation. */
    public int button(Meal meal) { return (revision.get() << 3) | (meal == null ? 0 : meal.ordinal() + 1); }

    @Override public boolean clickMenuButton(Player player, int action) {
        if (!(player instanceof ServerPlayer sender) || sender.containerMenu != this || !stillValid(sender)
                || (action >>> 3) != revision.get()) return false;
        int n = action & 7;
        if (n > visit.offers().size()) return false;
        var stand = orders(sender);
        boolean accepted;
        if (n == 0) accepted = stand.cancel(sender.getUUID(), revision.get());
        else {
            var offer = visit.offer(sender, visit.offers().get(n - 1).offerId);
            accepted = offer.isPresent() && stand.select(sender.getUUID(), revision.get(),
                    visit.npcId(), offer.get().offerId);
        }
        sync(sender);
        return accepted;
    }

    @Override public boolean stillValid(Player player) {
        return visit == null ? player.level().isClientSide : player instanceof ServerPlayer p && visit.valid(p);
    }
    @Override public void clicked(int id, int button, ClickType type, Player p) {}
    @Override public ItemStack quickMoveStack(Player player, int index) { return ItemStack.EMPTY; }
    @Override public void removed(Player player) {
        if (visit != null) visit.close();
        super.removed(player);
    }
}
