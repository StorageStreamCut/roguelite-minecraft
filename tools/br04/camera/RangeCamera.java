package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.ServerBridge;
import dev.lastcitadel.api.WorldContentManifest.*;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.BackupConfirmScreen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.AABB;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import static dev.lastcitadel.gameplay.Hero.*;

/** Isolated B-R04 client demonstration. Equipped only in an empty, one-use copy, never in the mod JAR. */
@EventBusSubscriber(modid="lastcitadel",value=Dist.CLIENT)
public final class RangeCamera {
    private static final Point POINT = new Point(-37, 83, -30);
    private static final Marker STATION = new Marker(MarkerType.TRAINING, POINT, "training");
    private static final BlockPos FRONT = new BlockPos(-44, 83, -30);
    private static final String[] SHOTS = {"yard", "mage", "reset", "ranger", "priest", "warrior", "idle"};
    private static final double[] DISTANCE = {8.4, 4.7, 2.85, 6.8, 4.5, 2.65, 2.65};
    private static final float[] PITCH = {2, 4, 4, 3, 5, 8, 8};
    private static final int[] WAIT = {110, 44, 28, 39, 31, 60, 104};
    private static volatile int stage = -1;
    private static volatile int ready = -2;
    private static volatile Exception failure;
    private static volatile UUID user;
    private static volatile boolean holding, crouch, useOnce, strike;
    private static boolean started, backup, finished;
    private static Path root;
    private static int ticks, frames;

    private static PracticeRange range;
    private static int action = -1;
    private static long start;
    private static boolean enabled() { return "br04".equals(System.getProperty("lastcitadel.probe")); }

    private static void require(boolean ok, String message) {
        if (!ok) throw new IllegalStateException(message);
    }

    private static void shoot(ServerPlayer p) {
        p.getMainHandItem().use(p.level(), p, InteractionHand.MAIN_HAND);
        p.stopUsingItem();
    }

    private static void equip(ServerPlayer p, Hero hero) {
        range.close(p);
        var inv = p.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            if (Armory.owned(inv.getItem(i))) inv.removeItemNoUpdate(i);
        }
        require(inv.isEmpty(), "Test inventory is not empty");
        require(Armory.starter(hero).restore(p), "Loan failed");
        require(range.open(p, STATION, hero.key, () -> p.getUUID().equals(user)), "Cannot start " + hero);
        System.out.println("BR04 OPEN " + hero + " " + p.position());
    }

    private static void setup(ServerPlayer p, int i) {
        var world = p.server.getLevel(PracticeRange.TIDEWATCH);
        require(world != null, "Missing A dimension");
        if (range == null) {
            require(p.getInventory().isEmpty(), "Unexpected inventory in isolated save");
            range = new PracticeRange(PracticeRange.TIDEWATCH, ServerBridge::current);
            p.setGameMode(GameType.ADVENTURE);
            for (var stand : new PracticeYard(Court.pos(POINT)).stands()) {
                world.getChunkAt(stand.feet());
                require(stand.present(world), "Unknown stand " + stand);
            }
        }
        p.teleportTo(world, FRONT.getX()+.5+DISTANCE[i], FRONT.getY(), FRONT.getZ()+.5, 90, PITCH[i]);
        p.connection.resetPosition();
        p.setYHeadRot(90);
        switch (i) {
            case 0 -> equip(p, MAGE);
            case 3 -> equip(p, RANGER);
            case 4 -> equip(p, PRIEST);
            case 5 -> equip(p, WARRIOR);
        }
    }

    private static void perform(ServerPlayer p, int i, int age) {
        switch (i) {
            case 1 -> {
                if (age == 2 || age == 17) shoot(p);
                if (age == 18) require(range.ability(p,0) && !range.ability(p,0), "Meteor cooldown");
                if (age == 38) require(range.ability(p,1), "Ice ring");
            }
            case 2 -> {
                if (age == 2) crouch = true;
                if (age == 10) useOnce = true;
                if (age == 18) crouch = false;
            }
            case 3 -> {
                if (age == 3) holding = true;
                if (age >= 4 && (range.report(p).orElseThrow().hits() >= 4 || age == 31)) holding = false;
                if (age == 34) require(range.ability(p,0), "Fan");
            }
            case 4 -> {
                if (age == 3 || age == 15) shoot(p);
                if (age == 5) require(range.ability(p,0), "Wave");
                if (age == 6) require(range.ability(p,1), "Sanctuary");
            }
            case 5 -> {
                if (age == 2) {
                    require(range.ability(p,1), "Bastion");
                    holding = true;
                }
                if (age > 0 && age < 32 && age % 4 == 0) System.out.println("BR04 GUARD age=" + age
                        + " active=" + p.getUseItem() + " ticks=" + p.getTicksUsingItem()
                        + " blocking=" + p.isBlocking() + " yaw=" + p.getYRot());
                if (age == 30) holding = false;
                if (age == 50) {
                    var mob = p.serverLevel().getEntitiesOfClass(PracticeTarget.class, new AABB(FRONT).inflate(.1))
                            .stream().filter(t -> range.owns(p,t)).findFirst().orElseThrow();
                    require(range.permitsAttack(p, mob), "Attack rejected");
                    require(p.getAttackStrengthScale(.5f) == 1, "Sword not ready");
                    strike = true;
                }
            }
        }
    }

    private static void check(ServerPlayer p, int i) {
        var r = range.report(p).orElseThrow();
        System.out.println("BR04 RESULT " + SHOTS[i] + " " + r);
        boolean ok = switch (i) {
            case 0 -> r.hits() == 0 && r.total() == 0;
            case 2 -> r.hits() == 0 && r.total() == 0 && r.firstCasts() == 0 && !p.isUsingItem();
            case 1 -> r.hits() == 4 && r.total() == 32 && r.passive() == 4 && r.controls() > 0;
            case 3 -> r.hits() == 5 && r.passive() > 0 && r.first() > 0;
            case 4 -> r.hits() == 3 && r.healed() > 0 && r.procs() == 1;
            case 5 -> r.hits() == 1 && r.weapon() == 7 && r.passive() == 3.5 && r.blocks() == 1;
            case 6 -> r.hits() == 1 && r.total() > 0 && r.dps() == 0;
            default -> false;
        };
        require(ok, "Unexpected measurement " + SHOTS[i]);
    }

    @SubscribeEvent public static void server(ServerTickEvent.Post event) {
        if (!enabled() || stage < 0 || failure != null || !event.getServer().isSingleplayer()) return;
        try {
            int i = stage;
            if (ready == i) return;
            var p = event.getServer().getPlayerList().getPlayer(user);
            require(p != null && p.server.getWorldData().getLevelName().equals("Tidewatch"), "Wrong world");
            if (i == SHOTS.length) {
                range.stop();
                require(p.serverLevel().getEntitiesOfClass(PracticeTarget.class, new AABB(FRONT).inflate(10),
                        t -> !t.isRemoved()).isEmpty(), "Target leak");
                ready = i;
                return;
            }
            long tick = event.getServer().getTickCount();
            if (action != i) {
                setup(p,i);
                start = tick;
                action = i;
            }
            int age = (int)(tick - start);
            perform(p,i,age);
            if (age >= WAIT[i]) {
                check(p,i);
                ready = i;
            }
        } catch (Exception ex) { failure = ex; }
    }

    @SubscribeEvent public static void client(ClientTickEvent.Post event) {
        if (!enabled() || finished) return;
        var mc = Minecraft.getInstance();
        try {
            if (failure != null) throw failure;
            if (++ticks > 2900) throw new IOException("Timeout " + mc.screen);
            if (ticks % 400 == 0) System.out.println("BR04 WAIT " + ticks + " " + stage + " " + mc.screen);
            if (!started) {
                if (mc.getOverlay()!=null || !(mc.screen instanceof TitleScreen) || !mc.isGameLoadFinished()) return;
                root = mc.gameDirectory.toPath().toRealPath();
                require(root.getParent().endsWith("BR04") && root.getFileName().toString().startsWith("view-"),
                        "Not a training test copy");
                started = true;
                mc.createWorldOpenFlows().openWorld("Tidewatch", () -> failure = new IOException("Cannot open copy"));
                return;
            }
            if (!backup && mc.screen instanceof BackupConfirmScreen screen
                    && screen.getTitle().getString().equals(Component.translatable("selectWorld.backupQuestion.experimental").getString())) {
                String label = Component.translatable("selectWorld.backupJoinConfirmButton").getString();
                for (var w: screen.children()) if (w instanceof Button b && b.getMessage().getString().equals(label)) {
                    backup = true;
                    b.onPress();
                    return;
                }
            }
            if (mc.getSingleplayerServer() == null || mc.level == null || mc.player == null) return;
            if (stage < 0) {
                user = mc.player.getUUID();
                stage = 0;
                return;
            }
            if (stage == SHOTS.length) {
                if (ready == stage) {
                    System.out.println("BR04 PASS frames " + stage + " cleanup=true");
                    finished = true;
                    mc.stop();
                }
                return;
            }
            if (mc.level.dimension() != PracticeRange.TIDEWATCH || mc.screen != null || mc.getOverlay() != null) return;
            var target = mc.getMainRenderTarget();
            if (target.width != 1600 || target.height != 900) {
                mc.getWindow().setWidth(1600);
                mc.getWindow().setHeight(900);
                mc.resizeDisplay();
                frames = 0;
                return;
            }
            mc.options.fov().set(68);
            if (stage == 3 || stage == 5) mc.options.keyUse.setDown(holding);
            if (stage == 2) mc.options.keyShift.setDown(crouch);
            if (useOnce || strike) {
                System.out.println("BR04 CLICK " + stage + " shift=" + mc.player.isShiftKeyDown() + " " + mc.hitResult);
                require(mc.hitResult instanceof EntityHitResult hit && hit.getEntity() instanceof PracticeTarget
                        && hit.getEntity().blockPosition().equals(FRONT), "Pick missed " + mc.hitResult);
                if (useOnce) {
                    require(mc.player.isShiftKeyDown(), "No crouch");
                    KeyMapping.click(mc.options.keyUse.getKey());
                    useOnce = false;
                } else {
                    KeyMapping.click(mc.options.keyAttack.getKey());
                    strike = false;
                }
            }
            mc.player.setYRot(90);
            mc.player.setXRot(PITCH[stage]);
            if (ready != stage || ++frames < 9 || !mc.levelRenderer.hasRenderedAllSections() && frames < 23) return;
            var dummies = mc.level.getEntitiesOfClass(PracticeTarget.class, new AABB(FRONT).inflate(10));
            require(dummies.size() == 3, "Unexpected target count on client " + dummies.size());
            var active = dummies.stream().filter(t -> !t.board().isEmpty()).toList();
            require(active.size() == 1, "Incorrect number of boards " + active.size());
            require(active.getFirst().blockPosition().equals(FRONT), "Board moved off the aimed target");
            String name = SHOTS[stage];
            try (var image = Screenshot.takeScreenshot(target)) {
                require(image.getWidth()==1600 && image.getHeight()==900, "Wrong viewport");
                image.writeToFile(root.resolve(name+".png"));
            }
            System.out.println("BR04 SHOT " + name + " " + mc.player.position() + " "
                    + active.getFirst().board().replace('\n','|'));
            frames = 0;
            stage++;
        } catch (Exception ex) {
            if (stage >= 0) {
                mc.options.keyUse.setDown(false);
                mc.options.keyShift.setDown(false);
            }
            System.out.println("BR04 FAIL " + ex);
            ex.printStackTrace();
            finished = true;
            mc.stop();
        }
    }
}
