package dev.lastcitadel.core.run;

import dev.lastcitadel.api.Gameplay.*;
import dev.lastcitadel.api.WorldContentManifest.MarkerType;
import dev.lastcitadel.core.run.Party.Seat;
import java.nio.charset.StandardCharsets;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.SplittableRandom;
import java.util.UUID;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;

/** Per-node catalogs. Selection never trusts amounts, class, TTL or lists sent from a client. */
final class NodeCommerce {
    private final Journey run;
    private final Map<UUID, Map<ResourceLocation, OfferDef>> offers = new HashMap<>();
    private final Map<UUID, ArrayDeque<List<RewardDef>>> pending = new HashMap<>();
    private final Set<Claim> sources = new HashSet<>();
    private record Claim(UUID player, UUID source) {}
    private final Set<Decision> decisions = new HashSet<>();
    private record Decision(UUID player, ResourceLocation choice) {}
    private long opened;
    private int chestIncome;

    int chestIncome() { return chestIncome; }

    NodeCommerce(Journey run) { this.run = run; }

    void open() {
        opened = run.now;
        if (run.type() != NodeType.MERCHANT) return;
        for (Seat seat : run.party.seats.values()) {
            var byId = new java.util.LinkedHashMap<ResourceLocation, OfferDef>();
            for (OfferDef o : run.game.content().offers(run.context, seat.id)) {
                if (o.cost() < 0 || o.cost() > run.rules.maxBalance() || o.ttlTicks() < 1
                        || byId.size() >= 48 || byId.putIfAbsent(o.display().id(), o) != null)
                    throw new IllegalArgumentException("Invalid shop offer " + o.display().id());
            }
            offers.put(seat.id, byId);
        }
    }

    private boolean matches(Seat seat, ResourceLocation required) {
        return required.equals(EMPTY) || required.equals(seat.role);
    }
    private boolean allowed(Seat seat, RewardDef r) {
        if (r.weight() < 1 || r.weight() > 1000000 || !matches(seat, r.classId())) return false;
        var unique = run.game.content().uniques(run.party.world).values().stream()
                .filter(u -> u.display().id().equals(r.display().id())).findFirst();
        if (r.tier() == Tier.UNIQUE || unique.isPresent()) {
            if (unique.isEmpty() || !unique.get().equals(r) || run.type() != NodeType.CHEST_GOLD
                    || !run.profiles.read(seat.id).relics().contains(r.display().id())) return false;
        }
        boolean tier = switch (run.type()) {
            case CHEST_BRONZE -> r.tier() == Tier.COMMON && r.kind() == Kind.UPGRADE;
            case CHEST_SILVER -> r.tier() == Tier.RARE || (r.kind() == Kind.WEAPON && r.tier() == Tier.COMMON);
            case MINIBOSS -> r.tier() == Tier.RARE;
            case CHEST_GOLD -> r.tier() == Tier.GOLD || r.tier() == Tier.UNIQUE;
            case FINAL_BOSS -> false;
            default -> r.tier() != Tier.UNIQUE;
        };
        return tier && run.game.content().eligible(run.context, seat.id, r);
    }

    boolean offer(UUID player, UUID source, List<RewardDef> choices) {
        Seat seat = run.party.seats.get(player);
        if (seat == null || !seat.alive() || choices.isEmpty() || choices.size() > 3 || source == null
                || pending.containsKey(player) && pending.get(player).size() >= 8) return false;
        var ids = new HashSet<ResourceLocation>();
        for (var r : choices) if (!allowed(seat, r) || !ids.add(r.display().id())) return false;
        if (!sources.add(new Claim(player, source))) return false;
        pending.computeIfAbsent(player, k -> new ArrayDeque<>()).addLast(List.copyOf(choices));
        seat.panel = Panel.REWARD;
        run.changed();
        return true;
    }
    void complete() {
        if (!run.type().chest() && run.type() != NodeType.MINIBOSS) return;
        int chest = run.type().chest() ? run.game.content().chestCredit(run.context) : 0;
        if (chest < 0 || chest > run.rules.maxBalance()) throw new IllegalArgumentException("Bad chest income");
        for (Seat seat : run.party.seats.values()) {
            if (!seat.alive() || !seat.started) continue;
            var pool = new ArrayList<RewardDef>();
            var distinct = new HashSet<ResourceLocation>();
            var source = new ArrayList<>(run.game.content().rewards(run.context, seat.id));
            if (run.type() == NodeType.CHEST_GOLD) {
                source.addAll(run.game.content().uniques(run.party.world).values().stream()
                        .sorted(java.util.Comparator.comparing(r -> r.display().id())).toList());
            }
            if (source.size() > 512) throw new IllegalArgumentException("Excessive reward pool");
            for (RewardDef r : source) if (allowed(seat, r) && distinct.add(r.display().id())) pool.add(r);
            // A capped build can exhaust this tier. Other players and the shared chest still resolve.
            if (pool.isEmpty()) continue;
            var choices = new ArrayList<RewardDef>();
            var rng = new SplittableRandom(run.context.seed() ^ seat.id.getMostSignificantBits() ^ seat.id.getLeastSignificantBits());
            while (!pool.isEmpty() && choices.size() < 3) {
                int roll = rng.nextInt(pool.stream().mapToInt(RewardDef::weight).sum());
                for (int i = 0; i < pool.size(); i++) {
                    if ((roll -= pool.get(i).weight()) < 0) { choices.add(pool.remove(i)); break; }
                }
            }
            if (!offer(seat.id, source("choices"), choices))
                throw new IllegalArgumentException("No valid personal rewards for " + run.type());
        }
        if (chest > 0 && !run.wallet.credit(source("chest"), chest))
            throw new IllegalStateException("Chest credit refused");
        chestIncome = chest;
    }
    private UUID source(String purpose) {
        return UUID.nameUUIDFromBytes((run.id + "/" + run.current + "/" + purpose).getBytes(StandardCharsets.UTF_8));
    }
    boolean pending() { return !pending.isEmpty(); }
    boolean pending(UUID id) { return pending.containsKey(id); }
    void clear() { pending.clear(); }

    /** SHOP in a snapshot is a nearby catalog, not a modal state on the seat. */
    Panel panel(Seat seat) {
        if (seat.panel != Panel.NONE || !seat.alive() || run.type() != NodeType.MERCHANT
                || !run.context.active() || !run.arena.near(seat.id, MarkerType.MERCHANT)) return seat.panel;
        return Panel.SHOP;
    }

    List<Option> options(Seat seat, Panel panel) {
        var list = new ArrayList<Option>();
        if (panel == Panel.REWARD && pending.containsKey(seat.id)) {
            for (var reward : pending.get(seat.id).getFirst()) {
                var d = reward.display();
                // Presentation only. Keep the v1 display field readable on older clients as well.
                String rarity = switch (reward.tier()) {
                    case COMMON -> "Бронзовая";
                    case RARE -> "Серебряная";
                    case GOLD -> "Золотая";
                    case UNIQUE -> "Уникальная";
                };
                String label = rarity + " · " + (reward.kind() == Kind.WEAPON ? "Оружие" : "Усиление");
                String description = label + "\n" + d.description();
                list.add(new Option(d.id(), d.name(), description.length() <= 512 ? description : d.description(),
                        d.icon(), 0, seat.alive(), NONE));
            }
        }
        if (panel == Panel.SHOP) {
            for (OfferDef o : offers.getOrDefault(seat.id, Map.of()).values()) {
                if (!matches(seat, o.classId()) || run.now - opened >= o.ttlTicks()) continue;
                var d = o.display();
                list.add(new Option(d.id(), d.name(), d.description(), d.icon(), o.cost(),
                        run.wallet.balance() >= o.cost(), NONE));
            }
            for (Seat dead : run.party.seats.values()) {
                if (!revivable(dead)) continue;
                int price = run.rules.revivePrice();
                String effect = "Возврат с " + Math.round(run.rules.reviveFraction() * 100) + "% здоровья";
                list.add(new Option(id("revive"), "Возродить · " + dead.name, effect, id("textures/gui/revival.png"),
                        price, run.wallet.balance() >= price, dead.id));
            }
        }
        if (panel == Panel.EVENT && run.handler != null && run.phase == Phase.ACTIVE_NODE) {
            for (Choice c : run.handler.choices(seat.id)) {
                var d = c.display();
                if (list.size() >= 64) break;
                list.add(new Option(d.id(), d.name(), d.description(), d.icon(), c.cost(),
                        seat.alive() && (!c.leaderOnly() || seat.id.equals(run.party.leader))
                                && run.wallet.balance() >= c.cost(), run.id));
            }
        }
        return List.copyOf(list);
    }

    Result reward(Seat seat, ResourceLocation key) {
        var queue = pending.get(seat.id);
        if (queue == null || !seat.alive()) return Result.UNAVAILABLE;
        var found = queue.getFirst().stream().filter(r -> r.display().id().equals(key)).findFirst();
        if (found.isEmpty() || !allowed(seat, found.get())) return Result.INCOMPATIBLE;
        boolean granted = found.get().kind() == Kind.WEAPON
                ? run.game.combat().equip(run.context, seat.id, key)
                : run.game.combat().upgrade(run.context, seat.id, key);
        if (!granted) return Result.FAILED;
        queue.removeFirst();
        if (queue.isEmpty()) {
            pending.remove(seat.id);
            seat.panel = Panel.NONE;
        }
        return Result.OK;
    }
    private static boolean revivable(Seat seat) {
        return seat != null && seat.online && !seat.expired && seat.life == Life.SPECTATING_DEAD && seat.memory != null;
    }

    Result trade(Seat seat, Intent intent) {
        if (run.type() != NodeType.MERCHANT || run.phase != Phase.ACTIVE_NODE || !seat.alive())
            return Result.WRONG_PHASE;
        if (!run.arena.near(seat.id, MarkerType.MERCHANT)) return Result.TOO_FAR;
        if (intent.verb() == Verb.REVIVE) {
            if (!intent.key().equals(id("revive"))) return Result.INVALID;
            Seat target = run.party.seats.get(intent.target());
            if (!revivable(target)) return Result.UNAVAILABLE;
            if (run.wallet.balance() < run.rules.revivePrice()) return Result.NO_FUNDS;
            return run.wallet.purchase(intent.requestId(), run.rules.revivePrice(),
                    () -> run.souls.restore(target)) ? Result.OK : Result.FAILED;
        }
        var shop = offers.get(seat.id);
        OfferDef o = shop == null ? null : shop.get(intent.key());
        if (o == null || run.now - opened >= o.ttlTicks()) return Result.NOT_FOUND;
        if (!matches(seat, o.classId())) return Result.INCOMPATIBLE;
        if (run.game.content().uniques(run.party.world).values().stream()
                .anyMatch(u -> u.display().id().equals(o.item()))) return Result.INCOMPATIBLE;
        if (run.wallet.balance() < o.cost()) return Result.NO_FUNDS;
        boolean success = run.wallet.purchase(intent.requestId(), o.cost(),
                () -> run.game.combat().equip(run.context, seat.id, o.item()));
        if (!success) return Result.FAILED;
        shop.remove(intent.key());
        return Result.OK;
    }

    Result choose(Seat seat, Intent intent) {
        if (run.phase != Phase.ACTIVE_NODE || run.handler == null || !seat.alive()) return Result.WRONG_PHASE;
        MarkerType marker = run.actionMarker();
        if (!run.arena.near(seat.id, marker)) return Result.TOO_FAR;
        var choice = run.handler.choices(seat.id).stream().filter(c -> c.display().id().equals(intent.key())).findFirst();
        if (choice.isEmpty()) return Result.NOT_FOUND;
        var c = choice.get();
        if (c.leaderOnly() && !seat.id.equals(run.party.leader)) return Result.FORBIDDEN;
        if (c.cost() < 0) return Result.INVALID;
        if (run.wallet.balance() < c.cost()) return Result.NO_FUNDS;
        var decision = new Decision(c.leaderOnly() ? NONE : seat.id, intent.key());
        if (decisions.contains(decision)) return Result.DUPLICATE;
        boolean granted = run.wallet.purchase(intent.requestId(), c.cost(),
                () -> run.handler.choose(seat.id, intent.key()));
        if (!granted) return Result.FAILED;
        decisions.add(decision);
        // A shared decision can start combat immediately. Keep other players' personal
        // choices and any REWARD opened by the grant, but release empty event screens.
        for (Seat member : run.party.seats.values()) {
            if (member.panel == Panel.EVENT && (run.resolving || run.handler.choices(member.id).isEmpty()))
                member.panel = Panel.NONE;
        }
        return Result.OK;
    }
}
