package dev.lastcitadel.core.net;

import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.api.Contract;
import io.netty.handler.codec.DecoderException;
import io.netty.handler.codec.EncoderException;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import java.util.function.BiConsumer;
import java.util.function.Consumer;
import java.util.function.Supplier;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.neoforged.neoforge.network.PacketDistributor;
import net.neoforged.neoforge.network.event.RegisterPayloadHandlersEvent;
import static dev.lastcitadel.api.Contract.*;

/** Small bounded command and snapshot codecs. Data-only payloads also work on the integrated server. */
public final class Payloads {
    private Payloads() {}
    public static void register(RegisterPayloadHandlersEvent event, BiConsumer<ServerPlayer, Intent> server) {
        var registrar = event.registrar(Contract.PROTOCOL);
        registrar.playToServer(Command.TYPE, Command.CODEC,
                (packet, context) -> server.accept((ServerPlayer) context.player(), packet.intent()));
        registrar.playToClient(Snapshot.TYPE, Snapshot.CODEC,
                (packet, context) -> ClientBridge.receive(packet.view()));
    }
    public static void send(ServerPlayer player, View view) {
        PacketDistributor.sendToPlayer(player, new Snapshot(view));
    }

    public record Command(Intent intent) implements CustomPacketPayload {
        public static final Type<Command> TYPE = new Type<>(id("intent"));
        public static final StreamCodec<FriendlyByteBuf, Command> CODEC =
                StreamCodec.ofMember(Command::write, Command::read);
        public Type<Command> type() { return TYPE; }

        private void write(FriendlyByteBuf b) {
            b.writeVarInt(SCHEMA).writeEnum(intent.verb()).writeUUID(intent.requestId())
                    .writeUUID(intent.partyId()).writeUUID(intent.runId()).writeVarInt(intent.nodeId())
                    .writeVarLong(intent.revision()).writeUUID(intent.target());
            key(b, intent.key());
            b.writeVarInt(intent.value());
        }

        private static Command read(FriendlyByteBuf b) {
            schema(b);
            var intent = new Intent(code(b, Verb.values()), b.readUUID(), b.readUUID(), b.readUUID(),
                    b.readVarInt(), b.readVarLong(), b.readUUID(), key(b), b.readVarInt());
            if (intent.revision() < 0 || intent.requestId().equals(NONE)) throw new DecoderException("Invalid intent");
            return new Command(intent);
        }
    }

    public record Snapshot(View view) implements CustomPacketPayload {
        public static final Type<Snapshot> TYPE = new Type<>(id("view"));
        public static final StreamCodec<FriendlyByteBuf, Snapshot> CODEC =
                StreamCodec.ofMember(Snapshot::write, Snapshot::read);
        public Type<Snapshot> type() { return TYPE; }

        private void write(FriendlyByteBuf b) {
            b.writeVarInt(SCHEMA).writeUUID(view.requestId()).writeVarLong(view.revision());
            var p = view.party();
            b.writeUUID(p.partyId()).writeUUID(p.leaderId());
            key(b, p.worldId());
            b.writeEnum(p.difficulty());
            list(b, p.players(), 4, m -> {
                b.writeUUID(m.id()).writeUtf(m.name(), 32);
                key(b, m.classId());
                b.writeBoolean(m.ready()).writeBoolean(m.connected());
                b.writeEnum(m.life());
                var c = m.combat();
                b.writeFloat(c.hp()).writeFloat(c.maxHp());
                key(b, c.weaponId());
                b.writeVarInt(c.firstCooldown()).writeVarInt(c.secondCooldown());
                list(b, c.effects(), 32, effect -> key(b, effect));
            });
            list(b, p.contacts(), 64, c -> b.writeUUID(c.id()).writeUtf(c.name(), 32).writeBoolean(c.invitedMe()));
            var r = view.run();
            b.writeUUID(r.runId()).writeEnum(r.phase()).writeVarInt(r.root()).writeVarInt(r.current())
                    .writeVarInt(r.stage()).writeVarInt(r.wallet());
            var objective = r.objective();
            key(b, objective.id());
            b.writeUtf(objective.title(), 128).writeVarInt(objective.progress()).writeVarInt(objective.goal())
                    .writeVarInt(objective.ticksLeft()).writeFloat(objective.bossFraction());
            b.writeVarInt(objective.bossPhase());
            list(b, r.route(), 96, n -> {
                b.writeVarInt(n.id()).writeVarInt(n.layer()).writeBoolean(n.type() != null);
                if (n.type() != null) b.writeEnum(n.type());
                b.writeBoolean(n.visited()).writeBoolean(n.available());
                list(b, n.edges(), 6, b::writeVarInt);
            });
            b.writeEnum(view.panel()).writeEnum(view.result()).writeUtf(view.message(), 256);
            list(b, view.options(), 64, o -> {
                key(b, o.id());
                b.writeUtf(o.name(), 96).writeUtf(o.description(), 512);
                key(b, o.icon());
                b.writeVarInt(o.price()).writeBoolean(o.enabled());
                b.writeUUID(o.target());
            });
        }

        private static Snapshot read(FriendlyByteBuf b) {
            schema(b);
            UUID request = b.readUUID();
            long revision = b.readVarLong();
            var party = new PartySnapshot(b.readUUID(), b.readUUID(), key(b), code(b, Difficulty.values()),
                    list(b, 4, () -> new Member(b.readUUID(), b.readUtf(32), key(b), b.readBoolean(), b.readBoolean(),
                            code(b, Life.values()), new CombatSnapshot(b.readFloat(), b.readFloat(), key(b),
                                    b.readVarInt(), b.readVarInt(), list(b, 32, () -> key(b))))),
                    list(b, 64, () -> new Contact(b.readUUID(), b.readUtf(32), b.readBoolean())));
            var run = new RunSnapshot(b.readUUID(), code(b, Phase.values()), b.readVarInt(), b.readVarInt(),
                    b.readVarInt(), b.readVarInt(), new ObjectiveSnapshot(key(b), b.readUtf(128), b.readVarInt(),
                    b.readVarInt(), b.readVarInt(), b.readFloat(), b.readVarInt()),
                    list(b, 96, () -> new RouteNode(b.readVarInt(), b.readVarInt(),
                            b.readBoolean() ? code(b, NodeType.values()) : null,
                            b.readBoolean(), b.readBoolean(), list(b, 6, b::readVarInt))));
            return new Snapshot(new View(request, revision, party, run, code(b, Panel.values()), code(b, Result.values()),
                    b.readUtf(256), list(b, 64, () -> new Option(key(b), b.readUtf(96), b.readUtf(512), key(b),
                    b.readVarInt(), b.readBoolean(), b.readUUID()))));
        }
    }

    private static void schema(FriendlyByteBuf b) {
        if (b.readVarInt() != SCHEMA) throw new DecoderException("Unsupported lastcitadel schema");
    }
    private static <T> T code(FriendlyByteBuf b, T[] values) {
        int i = b.readVarInt();
        if (i < 0 || i >= values.length) throw new DecoderException("Invalid enum");
        return values[i];
    }
    private static void key(FriendlyByteBuf b, ResourceLocation id) { b.writeUtf(id.toString(), 128); }
    private static ResourceLocation key(FriendlyByteBuf b) {
        String id = b.readUtf(128);
        ResourceLocation value = ResourceLocation.tryParse(id);
        if (value == null || !value.toString().equals(id)) throw new DecoderException("Invalid resource ID");
        return value;
    }
    private static <T> List<T> list(FriendlyByteBuf b, int max, Supplier<T> read) {
        int count = b.readVarInt();
        if (count < 0 || count > max) throw new DecoderException("Collection outside limit " + max);
        List<T> result = new ArrayList<>(count);
        for (int i = 0; i < count; i++) result.add(read.get());
        return result;
    }
    private static <T> void list(FriendlyByteBuf b, List<T> values, int max, Consumer<T> write) {
        if (values.size() > max) throw new EncoderException("Collection outside limit " + max);
        b.writeVarInt(values.size());
        values.forEach(write);
    }
}
