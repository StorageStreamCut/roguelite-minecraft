package dev.lastcitadel.api;

import java.util.List;
import java.util.Objects;
import java.util.UUID;
import net.minecraft.resources.ResourceLocation;

/** Immutable wire model. Content IDs always have a namespace. A hidden RouteNode has a null type. */
public final class Contract {
    private Contract() {}

    public static final String MOD_ID = "lastcitadel";
    public static final String PROTOCOL = "1";
    public static final int SCHEMA = 1;
    public static final UUID NONE = new UUID(0, 0);
    public static final ResourceLocation EMPTY = id("none");
    public static final ResourceLocation KINGDOM = id("cursed_kingdom");

    public static ResourceLocation id(String path) {
        return ResourceLocation.fromNamespaceAndPath(MOD_ID, path);
    }

    public enum Phase {
        LOBBY, READY, STARTING, ACTIVE_NODE, NODE_CLEARED, ROUTE_SELECTION, TRANSITION,
        VICTORY, DEFEAT, RETURNING;
        public boolean lobby() { return this == LOBBY || this == READY; }
    }

    public enum Life { ALIVE, SPECTATING_DEAD, REVIVING }
    public enum Difficulty { NORMAL, HARD, NIGHTMARE }
    public enum NodeType {
        BATTLE, CHEST_BRONZE, CHEST_SILVER, CHEST_GOLD, MERCHANT, REST, EVENT, MINIBOSS, FINAL_BOSS;
        public boolean combat() { return this == BATTLE || this == MINIBOSS || this == FINAL_BOSS; }
        public boolean chest() { return this == CHEST_BRONZE || this == CHEST_SILVER || this == CHEST_GOLD; }
    }
    public enum Verb {
        SYNC, ENTER, EXIT, INVITE, JOIN, LEAVE, SELECT_CLASS, READY, WORLD, DIFFICULTY, START,
        OPEN, SELECT_NODE, BUY, REVIVE, REWARD, EVENT, ABILITY, WEAPON, COSMETIC, CHALLENGE, CLOSE
    }
    public enum Panel {
        NONE, PARTY, CLASS, ARMORY, RELICS, TAILOR, CHALLENGES, TRAINING, TAVERN, PORTAL, ROUTE,
        SHOP, REWARD, EVENT, TRAVEL, RESULT, DIRECTORY
    }
    public enum Result {
        OK, STALE, DUPLICATE, FORBIDDEN, WRONG_PHASE, NOT_FOUND, NOT_READY, FULL, NO_INVITE,
        UNAVAILABLE, INVALID, TOO_FAR, NO_FUNDS, INCOMPATIBLE, BUSY, TIMEOUT, FAILED, RATE_LIMIT,
        VICTORY, DEFEAT, DISCONNECTED, NO_CONTENT, NO_SPACE, INVALID_ROOM
    }

    /** Sender identity comes only from IPayloadContext.player(). */
    public record Intent(Verb verb, UUID requestId, UUID partyId, UUID runId, int nodeId, long revision,
                         UUID target, ResourceLocation key, int value) {
        public static Intent sync() {
            return new Intent(Verb.SYNC, UUID.randomUUID(), NONE, NONE, -1, 0, NONE, EMPTY, 0);
        }
    }

    public record CombatSnapshot(float hp, float maxHp, ResourceLocation weaponId, int firstCooldown,
                                 int secondCooldown, List<ResourceLocation> effects) {
        public CombatSnapshot {
            effects = List.copyOf(effects);
            if (!Float.isFinite(hp) || !Float.isFinite(maxHp) || maxHp < 0 || hp < 0 || hp > maxHp
                    || firstCooldown < 0 || secondCooldown < 0 || effects.size() > 32) {
                throw new IllegalArgumentException("Invalid combat snapshot");
            }
        }
        public static final CombatSnapshot EMPTY_COMBAT = new CombatSnapshot(0, 0, EMPTY, 0, 0, List.of());
    }

    public record Member(UUID id, String name, ResourceLocation classId, boolean ready, boolean connected,
                         Life life, CombatSnapshot combat) {}
    public record Contact(UUID id, String name, boolean invitedMe) {}
    public record PartySnapshot(UUID partyId, UUID leaderId, ResourceLocation worldId, Difficulty difficulty,
                                List<Member> players, List<Contact> contacts) {
        public PartySnapshot { players = List.copyOf(players); contacts = List.copyOf(contacts); }
    }

    public record ObjectiveSnapshot(ResourceLocation id, String title, int progress, int goal,
                                    int ticksLeft, float bossFraction, int bossPhase) {
        public static final ObjectiveSnapshot IDLE = new ObjectiveSnapshot(EMPTY, "", 0, 0, 0, 0, 0);
        public ObjectiveSnapshot {
            if (!Float.isFinite(bossFraction) || bossFraction < 0 || bossFraction > 1 || progress < 0
                    || goal < 0 || ticksLeft < 0 || bossPhase < 0) throw new IllegalArgumentException("Invalid objective");
        }
    }

    /** No run seed, event ID or unopened reward data is present on the wire. */
    public record RouteNode(int id, int layer, NodeType type, boolean visited, boolean available,
                            List<Integer> edges) {
        public RouteNode { edges = List.copyOf(edges); }
    }
    public record RunSnapshot(UUID runId, Phase phase, int root, int current, int stage, int wallet,
                              ObjectiveSnapshot objective, List<RouteNode> route) {
        public RunSnapshot { route = List.copyOf(route); }
        public static final RunSnapshot LOBBY = new RunSnapshot(NONE, Phase.LOBBY, -1, -1, 0, 0,
                ObjectiveSnapshot.IDLE, List.of());
    }
    public record Option(ResourceLocation id, String name, String description, ResourceLocation icon,
                         int price, boolean enabled, UUID target) {}
    public record View(UUID requestId, long revision, PartySnapshot party, RunSnapshot run, Panel panel,
                       Result result, String message, List<Option> options) {
        public View {
            options = List.copyOf(options);
            Objects.requireNonNull(party);
            Objects.requireNonNull(run);
        }
        public Intent intent(Verb action, UUID player, ResourceLocation key, int value) {
            return new Intent(action, UUID.randomUUID(), party.partyId(), run.runId(), run.current(),
                    revision, player, key, value);
        }
    }
}
