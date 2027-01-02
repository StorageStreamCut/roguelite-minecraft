package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.ServerBridge;
import dev.lastcitadel.api.WorldContentManifest.*;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;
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
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.AABB;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.event.entity.living.LivingDamageEvent;
import net.neoforged.neoforge.event.tick.ServerTickEvent;
import static dev.lastcitadel.gameplay.Hero.*;

/** Isolated B-R04 client demonstration. Equipped only in an empty, one-use copy, never in the mod JAR. */
@EventBusSubscriber(modid="lastcitadel",value=Dist.CLIENT)
public final class RangeCamera {
    private static final Point POINT = new Point(-37, 83, -30);
    private static final Marker STATION = new Marker(MarkerType.TRAINING, POINT, "training");
    private static final BlockPos FRONT = new BlockPos(-44, 83, -30);
    private enum Shot {
        YARD(8.4, 2, 110), FIRST(3.35, 7, 16), MAGE(3.35, 7, 43), IDLE(3.35, 7, 103),
        SOURCES(3.35, 7, 16), RESET(2.85, 7, 28),
        RANGER(6.8, 3, 42), EVADE(6.8, 3, 22), DAGGER(2.7, 8, 74),
        PRIEST(3.45, 7, 77), HEAL(3.45, 7, 45), WARRIOR(2.65, 8, 62), RAM(4.5, 6, 40),
        NORTH(4.1, 5, 45), SOUTH(4.1, 5, 32);

        final double distance;
        final float pitch;
        final int waitTicks;

        Shot(double distance, float pitch, int waitTicks) {
            this.distance = distance;
            this.pitch = pitch;
            this.waitTicks = waitTicks;
        }

        String file() { return name().toLowerCase(Locale.ROOT); }
        int yaw() { return this == NORTH ? 180 : this == SOUTH ? 0 : 90; }
        BlockPos feet() {
            return switch (this) {
                case NORTH -> FRONT.offset(3, 0, -4);
                case SOUTH -> FRONT.offset(3, 0, 4);
                default -> FRONT;
            };
        }
    }

    private static final Shot[] SHOTS = Shot.values();
    private static volatile int stage = -1;
    private static volatile int ready = -2;
    private static volatile Exception failure;
    private static volatile UUID user;
    private static volatile boolean holding, crouch, useOnce, strike, switchHand, back;
    private static volatile PracticeReport checked;
    private static PracticeReport previous;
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

    private static void returnKit(ServerPlayer p) {
        range.close(p);
        var inv = p.getInventory();
        for (int i = 0; i < inv.getContainerSize(); i++) {
            if (Armory.owned(inv.getItem(i))) inv.removeItemNoUpdate(i);
        }
        require(inv.isEmpty(), "Test inventory is not empty");
    }

    private static void equip(ServerPlayer p, Hero hero) {
        returnKit(p);
        require(Armory.starter(hero).restore(p), "Loan failed");
        require(range.open(p, STATION, hero.key, () -> p.getUUID().equals(user)), "Cannot start " + hero);
        System.out.println("BR04 OPEN " + hero + " " + p.position());
    }

    private static void setup(ServerPlayer p, Shot shot) {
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
        var feet = shot.feet();
        double x = feet.getX() + .5 + (shot.yaw() == 90 ? shot.distance : 0);
        double z = feet.getZ() + .5 + (shot == Shot.NORTH ? shot.distance : shot == Shot.SOUTH ? -shot.distance : 0);
        p.teleportTo(world, x, feet.getY(), z, shot.yaw(), shot.pitch);
        p.connection.resetPosition();
        p.setYHeadRot(shot.yaw());
        switch (shot) {
            case YARD, NORTH -> equip(p, MAGE);
            case RANGER -> equip(p, RANGER);
            case PRIEST -> equip(p, PRIEST);
            case WARRIOR -> equip(p, WARRIOR);
        }
    }

    // Only the two ability slots use a dev adapter. All attacks go through Minecraft input.
    private static void perform(ServerPlayer p, Shot shot, int age) {
        switch (shot) {
            case FIRST, NORTH, SOUTH -> holding = age >= 3 && age < 9;
            case MAGE -> {
                holding = age >= 3 && age < 9;
                if (age == 13) require(range.ability(p,0) && !range.ability(p,0), "Meteor cooldown");
                if (age == 35) require(range.ability(p,1), "Ice ring");
            }
            case SOURCES -> crouch = true;
            case RESET -> {
                if (age == 2) crouch = true;
                if (age == 10) useOnce = true;
                if (age == 18) crouch = false;
            }
            case RANGER -> {
                if (age == 3) holding = true;
                if (age >= 4 && (range.report(p).orElseThrow().hits() >= 4 || age == 31)) holding = false;
                if (age == 34) require(range.ability(p,0), "Fan");
            }
            case EVADE -> {
                if (age == 3) require(range.ability(p,1), "Evasion");
                if (age == 14) crouch = true;
            }
            case DAGGER -> {
                crouch = false;
                if (age == 3) switchHand = true;
                if (age == 26) {
                    require(p.getMainHandItem().is(Armory.DAGGER.get()), "Secondary weapon not selected");
                    require(p.getAttackStrengthScale(.5f) == 1, "Dagger not ready");
                    strike = true;
                }
            }
            case PRIEST -> {
                crouch = false;
                holding = age >= 3 && age < 19;
                if (age == 7) require(range.ability(p,0), "Wave");
                if (age == 8) require(range.ability(p,1), "Sanctuary");
            }
            case HEAL -> crouch = true;
            case WARRIOR -> {
                crouch = false;
                if (age == 5) {
                    require(range.ability(p,1), "Bastion");
                    holding = true;
                }
                if (age == 34) holding = false;
                if (age == 50) {
                    var mob = p.serverLevel().getEntitiesOfClass(PracticeTarget.class, new AABB(FRONT).inflate(.1))
                            .stream().filter(t -> range.owns(p,t)).findFirst().orElseThrow();
                    require(range.permitsAttack(p, mob), "Attack rejected");
                    require(p.getAttackStrengthScale(.5f) == 1, "Sword not ready");
                    strike = true;
                }
            }
            case RAM -> {
                if (age == 3) require(range.ability(p,0), "Ram");
                back = age >= 12 && age < 20;
                if (age == 28) crouch = true;
            }
        }
        if (shot == Shot.NORTH) crouch = false;
    }

    private static void check(ServerPlayer p, Shot shot) {
        var r = range.report(p).orElseThrow();
        System.out.println("BR04 RESULT " + shot.file() + " tick=" + p.level().getGameTime() + " " + r);
        boolean ok = switch (shot) {
            case YARD -> r.hits() == 0 && r.total() == 0;
            case FIRST, NORTH -> r.hits() == 1 && r.weapon() == 7 && r.dps() == 1.4;
            case SOUTH -> r.hits() == 2 && r.weapon() == 14 && r.dps() == 2.8;
            case RESET -> r.hits() == 0 && r.total() == 0 && r.firstCasts() == 0 && !p.isUsingItem();
            case MAGE -> r.hits() == 4 && r.total() == 32 && r.passive() == 4 && r.controls() > 0 && r.dps() == 6.4;
            case IDLE, SOURCES -> r.hits() == 4 && r.total() == 32 && r.dps() == 0;
            case RANGER -> r.hits() == 5 && r.passive() > 0 && r.first() > 0;
            case EVADE -> r.hits() == 5 && r.dodges() == 1 && r.second() == 0;
            case DAGGER -> r.hits() == 6 && r.weapon() > 14.01 && r.total() > 25.41;
            case PRIEST, HEAL -> r.hits() == 3 && r.total() == 22 && r.graceHealing() == 2 && r.procs() == 1;
            case WARRIOR -> r.hits() == 1 && r.weapon() == 7 && r.passive() == 3.5 && r.blocks() == 1;
            case RAM -> r.hits() == 1 && r.total() == 10.5 && r.controls() > 3 && r.blocks() == 1;
        };
        require(ok, "Unexpected measurement " + shot);
        checked = r;
    }

    /** Observe the actual damage tick independently of the next server tick's meter sample. */
    @SubscribeEvent public static void impact(LivingDamageEvent.Post event) {
        if (!enabled() || !(event.getEntity() instanceof PracticeTarget target)
                || !(event.getSource().getDirectEntity() instanceof ServerPlayer p)
                || !p.getUUID().equals(user) || !p.server.isSingleplayer()) return;
        System.out.println("BR04 IMPACT " + p.level().getGameTime() + " " + target.blockPosition().toShortString()
                + " " + (target.getMaxHealth() - target.getHealth()));
    }

    @SubscribeEvent public static void server(ServerTickEvent.Post event) {
        if (!enabled() || stage < 0 || failure != null || !event.getServer().isSingleplayer()) return;
        try {
            int i = stage;
            if (ready == i) return;
            var p = event.getServer().getPlayerList().getPlayer(user);
            require(p != null && p.server.getWorldData().getLevelName().equals("Tidewatch"), "Wrong world");
            if (i == SHOTS.length) {
                returnKit(p);
                range.stop();
                require(p.serverLevel().getEntitiesOfClass(PracticeTarget.class, new AABB(FRONT).inflate(10),
                        t -> !t.isRemoved()).isEmpty(), "Target leak");
                ready = i;
                return;
            }
            long tick = event.getServer().getTickCount();
            if (action != i) {
                setup(p, SHOTS[i]);
                start = tick;
                action = i;
            }
            int age = (int)(tick - start);
            perform(p, SHOTS[i], age);
            var r = range.report(p).orElseThrow();
            if (previous == null || r.dps() != previous.dps() || r.hits() != previous.hits()) {
                System.out.println("BR04 TRACE " + SHOTS[i].file() + " " + p.level().getGameTime()
                        + " " + r.hits() + " " + r.total() + " " + r.dps());
                previous = r;
            }
            if (age >= SHOTS[i].waitTicks) {
                check(p, SHOTS[i]);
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
                    String result = "BR04 PASS frames " + stage + " cleanup=true";
                    Files.writeString(root.resolve("BR04.pass"), result);
                    System.out.println(result);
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
            var shot = SHOTS[stage];
            mc.options.keyUse.setDown(holding);
            mc.options.keyShift.setDown(crouch);
            mc.options.keyDown.setDown(back);
            if (switchHand) {
                KeyMapping.click(mc.options.keyHotbarSlots[1].getKey());
                switchHand = false;
            }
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
            mc.player.setYRot(shot.yaw());
            mc.player.setXRot(shot.pitch);
            if (ready != stage || ++frames < 9 || !mc.levelRenderer.hasRenderedAllSections() && frames < 23) return;
            var dummies = mc.level.getEntitiesOfClass(PracticeTarget.class, new AABB(FRONT).inflate(10));
            require(dummies.size() == 3, "Unexpected target count on client " + dummies.size());
            var active = dummies.stream().filter(t -> !t.board().isEmpty()).toList();
            require(active.size() == (shot == Shot.YARD ? 0 : 1), "Incorrect number of boards " + active.size());
            if (!active.isEmpty()) require(active.getFirst().blockPosition().equals(shot.feet()), "Board moved off target");
            String name = shot.file();
            String board = active.isEmpty() ? "" : active.getFirst().board();
            if (!board.isEmpty()) {
                String[] lines = board.split("\n");
                int rows = lines.length;
                require(lines[0].equals("DPS " + PracticeBoard.number(checked.dps()))
                        && lines[1].equals("Урон " + PracticeBoard.number(checked.total())
                                + "  ·  Попадания " + checked.hits()), "Stale measurements " + board);
                require(crouch ? rows >= 3 && rows <= 4 : rows == 2, "Unexpected rows " + board);
                require(!board.contains("Shift") && !board.contains("готово"), "Unexpected prompt");
            }
            try (var image = Screenshot.takeScreenshot(target)) {
                require(image.getWidth()==1600 && image.getHeight()==900, "Wrong viewport");
                image.writeToFile(root.resolve(name+".png"));
            }
            System.out.println("BR04 SHOT " + name + " " + mc.player.position() + " "
                    + board.replace('\n','|'));
            frames = 0;
            stage++;
        } catch (Exception ex) {
            if (stage >= 0) {
                mc.options.keyUse.setDown(false);
                mc.options.keyShift.setDown(false);
                mc.options.keyDown.setDown(false);
            }
            System.out.println("BR04 FAIL " + ex);
            ex.printStackTrace();
            finished = true;
            mc.stop();
        }
    }
}
