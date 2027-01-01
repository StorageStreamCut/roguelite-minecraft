package dev.lastcitadel.client;

import dev.lastcitadel.LastCitadel;
import java.util.UUID;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.GameType;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

/** Dev-only, three independent loopback clients. Lethal damage comes from the test server console. */
final class RescueProbe {
    private final Minecraft mc;
    private final ProbeControls input;
    private boolean armed, observedDeaths, paid, witness, restored;
    private final Consumer<String> shot;
    private int releaseAt, confirmAt;
    private UUID duplicate;

    RescueProbe(Minecraft mc, ProbeControls input, Consumer<String> shot) {
        this.shot = shot;
        this.mc = mc;
        this.input = input;
    }

    boolean start(View v, Member me, int tick) {
        if (observedDeaths) return true;
        if (mc.screen != null) return false;
        if (!armed) {
            if (me.combat().secondCooldown() == 0) {
                if (tick % 10 == 0) input.bastion();
                return false;
            }
            armed = true;
            LastCitadel.LOG.info("LC_TEST ready for lethal player={} run={}", me.name(), v.run().runId());
        }
        var members = v.party().players();
        if (members.size() != 3 || members.getFirst().life() != Life.ALIVE
                || members.get(1).life() != Life.SPECTATING_DEAD || members.getLast().life() != Life.SPECTATING_DEAD
                || mc.player.isSpectator() != (me.life() == Life.SPECTATING_DEAD)) return false;
        observedDeaths = true;
        LastCitadel.LOG.info("LC_TEST deaths confirmed player={} mode={}", me.name(), mc.gameMode.getPlayerMode());
        return true;
    }

    boolean shop(View v, Member me, int tick, int coins) {
        var roster = v.party().players();
        if (roster.size() != 3 || roster.get(1).life() != Life.SPECTATING_DEAD || mc.screen != null && v.panel() != Panel.SHOP)
            return false;
        var recipient = roster.getLast();
        boolean leader = me.id().equals(v.party().leaderId());
        if (!leader) {
            if (recipient.life() != Life.ALIVE || v.run().wallet() != coins - 15) return false;
            if (me.id().equals(recipient.id()) ? !halfHealth(me) : !mc.player.isSpectator()) return false;
            LastCitadel.LOG.info("LC_TEST market witness player={} mode={} hp={} wallet={}",
                    me.name(), mc.gameMode.getPlayerMode(), mc.player.getHealth(), v.run().wallet());
            return true;
        }
        if (v.panel() != Panel.SHOP) {
            if (input.interact("Торговец")) input.stop();
            return false;
        }
        if (!paid) {
            var options = v.options().stream().filter(o -> o.id().equals(id("revive")) && o.enabled() && o.price() == 15).toList();
            if (v.run().wallet() != coins || options.size() != 2) return false;
            var target = options.getLast();
            if (!target.target().equals(recipient.id()) || !options.getFirst().target().equals(roster.get(1).id()))
                throw new IllegalStateException("Unexpected revive targets");
            var key = ChoiceKey.of(target);
            if (confirmAt == 0) {
                if (!input.tabAndRefresh(b -> b instanceof CitadelScreen.KeyedControl c && key.equals(c.focusKey())))
                    throw new IllegalStateException("Missing second revive button");
                confirmAt = tick + 12;
                return false;
            }
            if (tick < confirmAt) return false;
            if (!(mc.screen instanceof ChoicesScreen shop)
                    || !(shop.getFocused() instanceof CitadelScreen.KeyedControl c) || !key.equals(c.focusKey()))
                throw new IllegalStateException("Changed revive target before Enter");
            input.verifyFocus();
            shot.accept("second-target");
            boolean review = shop.keyPressed(GLFW.GLFW_KEY_ENTER, 0, 0);
            shop.keyReleased(GLFW.GLFW_KEY_ENTER, 0, 0);
            paid = review && input.click("Подтвердить");
            if (!paid) throw new IllegalStateException("Enter did not activate revive");
            LastCitadel.LOG.info("LC_TEST second revive target={} wallet={} cost={}",
                    recipient.name(), coins, target.price());
            return false;
        }
        if (recipient.life() != Life.ALIVE || v.run().wallet() != coins - 15
                || v.options().stream().anyMatch(o -> o.target().equals(recipient.id()))
                || v.options().stream().noneMatch(o -> o.target().equals(roster.get(1).id()) && !o.enabled())) return false;
        if (duplicate == null) {
            var retry = v.intent(Verb.REVIVE, recipient.id(), id("revive"), 0);
            duplicate = retry.requestId();
            ClientNetwork.send(retry);
            return false;
        }
        if (releaseAt == 0) {
            if (!input.rejected(duplicate, Result.UNAVAILABLE)) return false;
            LastCitadel.LOG.info("LC_TEST revive retry denied result={} wallet={}", Result.UNAVAILABLE, v.run().wallet());
            releaseAt = tick + 80;
        }
        return tick >= releaseAt && input.click("Завершить покупки");
    }

    boolean carrier(View v, Member me, int tick, int balance) {
        if (restored) return true;
        if (mc.screen != null) return false;
        var soul = v.party().players().get(1);
        if (soul.life() == Life.ALIVE) {
            if (!witness || v.run().wallet() != balance || soul.combat().hp() != soul.combat().maxHp() / 2
                    || me.id().equals(soul.id()) && !halfHealth(me)) return false;
            LastCitadel.LOG.info("LC_TEST carrier revived player={} hp={} weapon={} wallet={}", soul.name(),
                    soul.combat().hp(), soul.combat().weaponId(), v.run().wallet());
            restored = true;
            input.stop();
            return true;
        }
        var guards = mc.level.getEntitiesOfClass(Mob.class, mc.player.getBoundingBox().inflate(64),
                m -> m.isAlive() && m.isCurrentlyGlowing() && m.getName().getString().equals("Душа · " + soul.name()));
        if (guards.size() == 1) {
            if (!witness) {
                witness = true;
                LastCitadel.LOG.info("LC_TEST carrier seen player={} entity={}", me.name(), guards.getFirst().getUUID());
                releaseAt = tick + 40;
            }
            if (tick >= releaseAt && me.life() == Life.ALIVE) input.melee(guards.getFirst());
        } else if (!witness && me.life() == Life.ALIVE) input.explore();
        else input.stop();
        return false;
    }

    private boolean halfHealth(Member me) {
        var p = mc.player;
        return mc.gameMode.getPlayerMode() == GameType.ADVENTURE && p.getHealth() == p.getMaxHealth() / 2
                && me.combat().weaponId().equals(id("sword_shield"))
                && BuiltInRegistries.ITEM.getKey(p.getMainHandItem().getItem()).equals(id("sword_shield"))
                && BuiltInRegistries.ITEM.getKey(p.getOffhandItem().getItem()).equals(id("citadel_shield"))
                && p.getInventory().countItem(p.getMainHandItem().getItem()) == 1
                && p.getInventory().countItem(p.getOffhandItem().getItem()) == 1;
    }
}
