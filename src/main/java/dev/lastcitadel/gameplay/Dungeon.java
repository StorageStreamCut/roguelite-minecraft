package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.RunContext;
import java.util.*;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.*;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

/** One handler per arena generation. Only confirmed deaths of the tracked set grant credit. */
abstract class Dungeon implements Gameplay.ObjectiveHandler {
    record Rules(int maxAlive, int waves, int waveDelay, int altarHealth, int altarDamage,
                 int attackInterval, int riftInterval, int riftLimit, double reach, int timeLimit,
                 int stagesPerGuard, int siegeBase, double riftWake, double altarRadius) {
        Rules {
            Balance.range("maxAlive",maxAlive,6,40);
            Balance.range("waves",waves,2,10);
            Balance.range("waveDelay",waveDelay,20,600);
            Balance.range("altarHealth",altarHealth,10,5000);
            Balance.range("altarDamage",altarDamage,1,altarHealth);
            Balance.range("attackInterval",attackInterval,20,200);
            Balance.range("riftInterval",riftInterval,30,600);
            Balance.range("riftLimit",riftLimit,1,40);
            Balance.range("reach",reach,1,5);
            Balance.range("timeLimit",timeLimit,1200,72000);
            Balance.range("stagesPerGuard",stagesPerGuard,1,10);
            Balance.range("siegeBase",siegeBase,1,maxAlive);
            Balance.range("riftWake",riftWake,reach,24);
            Balance.range("altarRadius",altarRadius,1,4);
        }
    }
    static final Rules RULES = Balance.load("objectives",Rules.class);
    final Map<UUID,Revenant> enemies = new LinkedHashMap<>();
    final List<Marker> spawns = new ArrayList<>();
    final List<Marker> reserves = new ArrayList<>();
    final List<Marker> objectives = new ArrayList<>();
    private final Map<Marker,Landmark> scenery = new HashMap<>();

    final void place(Marker marker, Landmark.Form form) {
        var model = Landmark.place(node,marker,form);
        if (model != null) scenery.put(marker,model);
    }

    final void display(Marker marker, int value) {
        var model = scenery.get(marker);
        if (model != null) model.state(value);
    }
    RunContext node;
    private boolean ended;
    int time, kills;
    private int sequence;

    static Dungeon select(long seed, int rooms) {
        return select(seed, rooms, enemy -> null);
    }

    static Dungeon select(long seed, int rooms, java.util.function.Function<Revenant,ServerPlayer> taunt) {
        // M1 A plans always have 3 rooms. Full dungeons have 4–7.
        if (rooms <= 3) return new Clearance();
        return switch (new SplittableRandom(seed).nextInt(4)) {
            case 1 -> new Siege(taunt);
            case 2 -> new Ritual();
            case 3 -> new Rifts();
            default -> new Clearance();
        };
    }

    final boolean active() { return !ended && node != null && node.active(); }

    @Override public final void init(RunContext context) {
        if (ended || node != null || !context.active()) return;
        node = context;
        if (node.level().isEmpty() || node.type() != NodeType.BATTLE) {
            fail("Задача вне боевой арены");
            return;
        }
        for (var room : node.rooms()) for (var marker : room.markers()) {
            if (marker.type() == MarkerType.ENEMY) {
                if ("reserve".equals(marker.tag())) reserves.add(marker);
                else spawns.add(marker);
            }
            if (room.template().role() == Role.OBJECTIVE && marker.type() == MarkerType.OBJECTIVE)
                objectives.add(marker);
        }
        if (spawns.isEmpty()) fail("Нет маркеров ENEMY");
        else if (objectives.isEmpty() && !(this instanceof Clearance)) fail("Нет маркеров цели");
        else if (objectives.stream().map(Marker::at).distinct().count() != objectives.size())
            fail("Совпадающие цели");
        else begin();
    }

    abstract void begin();
    abstract void update();
    boolean huntsPlayers(Revenant enemy) { return true; }

    static int reinforcements(int stage, Difficulty difficulty, int players) {
        return Math.max(0,stage-1)/RULES.stagesPerGuard + difficulty.ordinal() + players-1;
    }

    final int reinforcements() {
        return reinforcements(node.stage(), node.difficulty(), node.partySize());
    }

    final void spawnInitial() {
        for (var marker : spawns) if (!spawn(marker)) {
            fail("Не удалось разместить стража в " + marker.at());
            return;
        }
        // Keep the two-guard M1 fixture and never fail a room over an occupied optional pad.
        if (node.rooms().size() <= 3) return;
        int extra = reinforcements();
        for (var marker : reserves) {
            if (extra == 0 || enemies.size() >= RULES.maxAlive) break;
            if (spawn(marker)) extra--;
        }
    }

    static Vec3 feet(Marker m) {
        var p = m.at();
        return new Vec3(p.x()+.5,p.y(),p.z()+.5);
    }

    boolean spawn(Marker marker) {
        if (!active() || enemies.size() >= RULES.maxAlive) return false;
        int threat = Bestiary.threat(node.stage(), node.difficulty(), node.partySize());
        var spawn = Bestiary.roll(node.seed(),sequence,threat);
        var mob = Revenant.spawn(node,feet(marker),spawn.kind(),spawn.affix());
        if (mob == null) return false;
        sequence++;
        enemies.put(mob.getUUID(),mob);
        return true;
    }

    @Override public final void tick() {
        if (!active()) return;
        if (node.members().stream().noneMatch(node::alive)) fail("Группа погибла");
        else if (++time > RULES.timeLimit) fail("Время задачи истекло");
        else if (enemies.values().stream().anyMatch(m -> m.isRemoved() || !node.owns(m.getUUID())
                || m.level() != node.level().orElse(null) || node.level().orElseThrow().getEntity(m.getUUID()) != m))
            fail("Обязательный противник исчез");
        else {
            for (var enemy : List.copyOf(enemies.values())) {
                if (!active()) return;
                if (huntsPlayers(enemy)) enemy.ai.tick();
            }
            if (active()) update();
        }
    }

    @Override public void onDeath(UUID entity, UUID killer) {
        if (!active() || !node.owns(entity) || enemies.remove(entity) == null) return;
        kills++;
        node.wallet().credit(entity, Balance.ECONOMY.killCredit());
    }

    final boolean nearby(UUID id, Marker marker) {
        return active() && reachable(node,id,marker);
    }

    static boolean reachable(RunContext node, UUID id, Marker marker) {
        if (!node.active() || !node.members().contains(id) || !node.alive(id)) return false;
        ServerPlayer p = node.player(id).orElse(null);
        if (p == null || p.isSpectator() || p.level() != node.level().orElse(null) || !p.isAlive()
                || p.distanceToSqr(feet(marker)) > RULES.reach * RULES.reach) return false;
        return p.level().clip(new ClipContext(p.getEyePosition(),feet(marker).add(0,1,0),
                ClipContext.Block.COLLIDER,ClipContext.Fluid.NONE,p)).getType() == HitResult.Type.MISS;
    }

    final void indicate(Marker marker, ParticleOptions dust) {
        if (time % 8 != 0) return;
        var at = feet(marker);
        node.level().orElseThrow().sendParticles(dust, at.x, at.y+1, at.z, 14, .25,.6,.25,0);
    }

    final void success() {
        if (!active()) return;
        ended = true;
        node.complete();
    }

    final void fail(String message) {
        if (!active()) return;
        ended = true;
        node.fail(message);
    }

    int left() { return ended ? 0 : Math.max(0,RULES.timeLimit - time); }

    @Override public void cleanup() {
        ended = true;
        scenery.values().forEach(Entity::discard);
        scenery.clear();
        enemies.values().forEach(Entity::discard);
        enemies.clear();
        node = null;
    }
}
