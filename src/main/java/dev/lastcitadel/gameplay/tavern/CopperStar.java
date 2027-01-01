package dev.lastcitadel.gameplay.tavern;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Random;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.event.level.LevelEvent;
import net.neoforged.neoforge.event.tick.LevelTickEvent;
import static dev.lastcitadel.api.Contract.*;

/** Each Tidewatch level has one clock and one cast, even with multiple parties in sight. */
@EventBusSubscriber(modid = MOD_ID)
public final class CopperStar {
    private static final java.util.Map<ServerLevel, CopperStar> HOUSES = new java.util.IdentityHashMap<>();
    private static final BlockPos STOOL = new BlockPos(-4, 81, 31);
    private static final Vec3 HALL = new Vec3(.5, 81, 28.5);
    final EnumMap<Role, Routine> people = new EnumMap<>(Role.class);
    final EnumMap<FloorPlan.Place, Role> seats = new EnumMap<>(FloorPlan.Place.class);
    private final Conversations conversations;

    CopperStar(long now, long seed) {
        var rolls = new Random(seed);
        for (Role role : Role.values()) people.put(role, new Routine(role, now, rolls.nextLong()));
        conversations = new Conversations(people, rolls.nextLong());
    }

    void tick(long now, List<Conversations.Visitor> visitors) {
        for (var actor : people.values()) {
            actor.advance(now, seats);
            actor.giveWay(now, people.values());
        }
        conversations.update(now, visitors);
        for (var actor : people.values()) actor.work(now);
    }

    @SubscribeEvent public static void unload(LevelEvent.Unload event) {
        if (event.getLevel() instanceof ServerLevel level) HOUSES.remove(level);
    }

    @SubscribeEvent public static void update(LevelTickEvent.Post event) {
        if (!(event.getLevel() instanceof ServerLevel level) || !id("tidewatch").equals(level.dimension().location())) return;
        long now = level.getGameTime();
        if (level.players().isEmpty()) {
            if (HOUSES.remove(level) != null)
                for (Role role : Role.values()) if (level.getEntity(role.uuid) instanceof Patron p) p.discard();
            return;
        }
        // A's permanent lease loads the complete island. Wait for actual placement, never generate it.
        if (!level.isLoaded(STOOL)) return;
        if (!HOUSES.containsKey(level) && !net.minecraft.core.registries.BuiltInRegistries.BLOCK
                .getKey(level.getBlockState(STOOL).getBlock()).equals(id("bar_stool"))) return;
        var scene = HOUSES.computeIfAbsent(level, key -> new CopperStar(now, key.getRandom().nextLong()));
        var visitors = new ArrayList<Conversations.Visitor>();
        if (now % 5 == 0) for (var player : level.players()) {
            if (!player.isAlive() || player.isSpectator() || !player.position().closerThan(HALL, 28)) continue;
            var eye = player.getEyePosition();
            visitors.add(new Conversations.Visitor(player.getUUID(), eye, head ->
                    level.clip(new ClipContext(eye, head, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE,
                            player)).getType() == HitResult.Type.MISS));
        }
        scene.tick(now, visitors);
        for (Routine actor : scene.people.values()) {
            var entity = level.getEntity(actor.role.uuid);
            if (entity instanceof Patron p) p.sync(actor, now);
            else if (entity == null && level.isLoaded(BlockPos.containing(actor.feet(now))))
                Patron.spawn(level, actor, now);
        }
    }
}
