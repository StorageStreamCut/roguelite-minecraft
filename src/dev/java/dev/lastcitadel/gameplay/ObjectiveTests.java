package dev.lastcitadel.gameplay;

import java.util.*;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;

@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public class ObjectiveTests {
    private static void defeat(BattleFixture run, Dungeon task) {
        for (var enemy : List.copyOf(task.enemies.values())) {
            task.onDeath(enemy.getUUID(),run.leaderId());
            task.onDeath(enemy.getUUID(),run.leaderId());
            enemy.discard();
        }
    }

    @GameTest(template = "kingdom/throne")
    public static void interact(GameTestHelper h) {
        for (Dungeon task : List.of(new Ritual(), new Rifts())) {
            try (var run = new BattleFixture(h)) {
                var player = run.add("mage");
                run.mark(MarkerType.OBJECTIVE,6,6);
                run.mark(MarkerType.OBJECTIVE,14,7);
                task.init(run);
                var first = task.objectives.getFirst();
                task.onInteract(player.getUUID(),first);
                h.assertTrue(task.snapshot().progress() == 0,"Distance");
                if (task instanceof Rifts) {
                    for (int i = 0; i < Dungeon.RULES.riftInterval(); i++) task.tick();
                    h.assertTrue(task.enemies.size() == 5, "Three rift summons");
                    for (int i = 0; i < Dungeon.RULES.riftInterval(); i++) task.tick();
                    h.assertTrue(task.enemies.size() == 5, "Overlapping spawn");
                }
                int count = 0;
                for (var marker : task.objectives) {
                    player.setPos(Dungeon.feet(marker));
                    task.onInteract(UUID.randomUUID(),marker);
                    task.onInteract(player.getUUID(),new Marker(marker.type(),marker.at(),"foreign"));
                    h.assertTrue(task.snapshot().progress() == count, "Spoofed interaction");
                    task.onInteract(player.getUUID(),marker);
                    task.onInteract(player.getUUID(),marker);
                    h.assertTrue(task.snapshot().progress() == ++count, "Repeat");
                }
                task.tick();
                if (task instanceof Rifts) {
                    h.assertTrue(run.active && run.ends == 0,"Unfinished enemies");
                    defeat(run,task);
                    h.assertTrue(run.wallet.balance() == 5 * Balance.ECONOMY.killCredit(),"Rift double credit");
                }
                task.tick();
                task.tick();
                h.assertTrue(run.ends == 1 && run.failure == null, "Completion");
                task.cleanup();
                task.cleanup();
                h.assertTrue(run.entities.values().stream().allMatch(e -> e.isRemoved()), "Leftovers");
            }
        }
        h.succeed();
    }

    @GameTest(template = "kingdom/throne")
    public static void siege(GameTestHelper h) {
        for (boolean defend : List.of(true,false)) {
            try (var run = new BattleFixture(h)) {
                var p = run.add("warrior");
                var task = new Siege();
                task.init(run);
                var at = Dungeon.feet(task.objectives.getFirst());
                task.tick();
                h.assertTrue(run.entities.values().stream().noneMatch(Revenant.class::isInstance),"Waves before arrival");
                p.setPos(at);
                task.tick();
                for (int wave = 0; wave < Dungeon.RULES.waves(); wave++) {
                    for (int i = 0; i < Dungeon.RULES.waveDelay(); i++) task.tick();
                    h.assertTrue(task.enemies.size() == 2, "Wave " + wave);
                    if (!defend) {
                        for (var mob : task.enemies.values()) mob.setPos(at);
                        for (int i = 0; i < Dungeon.RULES.attackInterval()-1; i++) task.tick();
                        h.assertTrue(task.snapshot().progress() == Dungeon.RULES.altarHealth(), "No warning");
                        for (int i = 0; i < 1000 && run.active; i++) task.tick();
                        break;
                    }
                    defeat(run,task);
                }
                task.tick();
                task.tick();
                h.assertTrue(run.ends == 1 && (defend ? run.failure == null :
                        "Алтарь уничтожен".equals(run.failure)), "Siege result " + run.failure);
                task.cleanup();
            }
        }
        h.succeed();
    }

    @GameTest(template = "kingdom/throne")
    public static void eliteSiege(GameTestHelper h) {
        var rules = Dungeon.RULES;
        for (var affix : Bestiary.Affix.values()) {
            try (var run = new BattleFixture(h); var other = new BattleFixture(h)) {
                var player = run.add("warrior");
                var stranger = other.add("mage");
                int threat = Bestiary.threat(run.stage(),run.difficulty(),run.partySize());
                run.seed = java.util.stream.LongStream.range(0,10000)
                        .filter(seed -> Bestiary.roll(seed,0,threat).affix()==affix).findFirst().orElseThrow();
                var task = new Siege();
                task.init(run);
                var at = Dungeon.feet(task.objectives.getFirst());
                player.setPos(at.add(1,0,0));
                stranger.setPos(player.position());
                for (int i=0; i<=rules.waveDelay(); i++) task.tick();
                var wave = List.copyOf(task.enemies.values());
                var attacker = wave.getFirst();
                h.assertTrue(attacker.affix()==affix,"Unexpected elite");
                for (var mob : wave) mob.setPos(at.add(0,0,-5));
                attacker.setPos(at);
                attacker.setHealth(3);
                boolean push = affix==Bestiary.Affix.REPULSE;
                for (int i=0;i<rules.attackInterval()-1;i++) task.tick();
                h.assertTrue(attacker.windingUp()==push && task.snapshot().progress()==rules.altarHealth(),
                        "Early hit or missing altar warning " + affix);
                // Interrupting a nearly completed strike must restart the entire warning.
                attacker.setPos(at.add(0,0,-4));
                task.tick();
                h.assertTrue(!attacker.windingUp(),"Stale altar warning");
                attacker.setPos(at);
                for (int i=0;i<rules.attackInterval()-1;i++) task.tick();
                h.assertTrue(task.snapshot().progress()==rules.altarHealth(),"Windup did not reset");
                task.tick();
                int hp = rules.altarHealth()-rules.altarDamage();
                h.assertTrue(task.snapshot().progress()==hp && !attacker.windingUp(),"Missing altar hit");
                h.assertTrue(attacker.getHealth()==3+(affix==Bestiary.Affix.SIPHON ? Bestiary.DATA.siphon() : 0),
                        "Altar siphon");
                h.assertTrue((player.getDeltaMovement().x>0)==push && stranger.getDeltaMovement().lengthSqr()==0,
                        "Knockback escaped the siege");
                player.setDeltaMovement(net.minecraft.world.phys.Vec3.ZERO);
                player.setPos(at.add(5,0,0));
                int delay = affix==Bestiary.Affix.HASTE ?
                        (int)Math.round(rules.attackInterval()*Bestiary.DATA.haste()) : rules.attackInterval();
                for (int i=0;i<delay-1;i++) task.tick();
                h.assertTrue(task.snapshot().progress()==hp,"Early second strike");
                task.tick();
                h.assertTrue(task.snapshot().progress()==hp-rules.altarDamage()
                        && player.getDeltaMovement().lengthSqr()==0,"Wrong repeat or distant knockback " + affix);
                task.tick();
                defeat(run,task);
                h.assertTrue(!attacker.windingUp(),"Dead attacker still winding up");
                task.cleanup();
            }
        }
        h.succeed();
    }

    @GameTest(template = "kingdom/throne")
    public static void wipeAndInvalid(GameTestHelper h) {
        for (int mode = 0; mode < 3; mode++) for (Dungeon task : List.of(new Clearance(),new Ritual(),new Rifts(),new Siege())) {
            try (var run = new BattleFixture(h)) {
                var p = run.add("warrior");
                if (mode == 0) run.marks.clear();
                task.init(run);
                if (mode == 1) run.lethal(p.getUUID());
                if (mode == 2) {
                    if (task instanceof Siege) {
                        p.setPos(Dungeon.feet(task.objectives.getFirst()));
                        for (int i = 0; i <= Dungeon.RULES.waveDelay(); i++) task.tick();
                    }
                    task.enemies.values().iterator().next().discard();
                }
                task.tick();
                task.tick();
                task.cleanup();
                h.assertTrue(run.failure != null && run.ends == 1 && run.wallet.balance() == 0,"False result " + mode);
            }
        }
        h.succeed();
    }
}
