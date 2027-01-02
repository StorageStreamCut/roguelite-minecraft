package dev.lastcitadel.workshop;

import dev.lastcitadel.client.combat.night.Study;
import dev.lastcitadel.gameplay.TideGate;
import dev.lastcitadel.gameplay.tavern.Patron;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Properties;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.BackupConfirmScreen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.ModList;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.ClientTickEvent;
import net.neoforged.neoforge.client.event.RegisterDimensionSpecialEffectsEvent;

/** Test-only. Always open the new local copy, never a remote server or an existing game directory. */
@EventBusSubscriber(modid="lastcitadel", value=Dist.CLIENT)
public final class NightCamera {
    private static final ResourceKey<Level> TIDE = ResourceKey.create(Registries.DIMENSION,
            ResourceLocation.parse("lastcitadel:tidewatch"));
    private static final BlockPos MARK = new BlockPos(0, 90, -104);
    private record Shot(String name, double x, double y, double z, float yaw, float pitch, int fov) {}
    private static final List<Shot> shots = new ArrayList<>();
    private static final Properties test = new Properties();
    private static Path root;
    private static boolean started, backup, finished, study;
    private static volatile boolean submitted;
    private static volatile boolean ready;
    private static volatile Exception failure;
    private static int ticks, frames, view, pass, stable, lastCount;

    @SubscribeEvent
    public static void registerStudy(RegisterDimensionSpecialEffectsEvent event) {
        event.register(ResourceLocation.parse("lastcitadel:night_review"), new Study());
    }

    private static void require(boolean ok, String message) {
        if (!ok) throw new IllegalStateException(message);
    }

    private static void checkGate(ServerPlayer p) {
        var world = p.serverLevel();
        var key = TideGate.anchor(MARK);
        world.getChunkAt(key);
        require(world.getBlockEntity(key) instanceof TideGate.Heart, "No keystone");
        int cells = 0;
        for (int x = -3; x <= 3; x++) for (int y = -3; y <= 3; y++) {
            var pos = key.offset(x, y, 0);
            require(world.getBlockState(pos).isCollisionShapeFullBlock(world, pos), "Backing " + pos);
            if (world.getBlockEntity(pos) != null) cells++;
        }
        require(cells == 1 && world.noCollision(new AABB(-1,90,-105,2,92,-103)), "Anchor or approach");
        for (int z = -105; z <= -104; z++) for (int x = -1; x <= 1; x++) {
            var floor = new BlockPos(x, 89, z);
            require(!world.getBlockState(floor).getCollisionShape(world, floor).isEmpty(), "Floor " + floor);
        }
        int yes = 0, no = 0;
        Vec3 from = new Vec3(.5,91.62,-103.5);
        for (int i = -6; i <= 6; i++) for (int j = 0; j <= 13; j++) {
            var at = new Vec3(.5+i*.48, 90.23+j*.5, -106);
            var ray = world.clip(new ClipContext(from, at.add(at.subtract(from).scale(.17)),
                    ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, p));
            boolean hit = TideGate.targets(world, MARK, ray);
            require(hit == TideGate.inside(MARK, at), "Pick " + ray);
            if (hit) yes++; else no++;
        }
        require(yes == 108 && no == 74 && !TideGate.targets(world, MARK,
                new BlockHitResult(new Vec3(.5,92,-106), Direction.NORTH, key, false)), "Ray count or reverse");
        System.out.println("BR05 GATE wall=49 heart=1 clear=3x2 yes=" + yes + " no=" + no + " reverse=false");
    }

    private static ResourceKey<Level> where(Shot s) {
        return s.name.equals("outside") ? Level.OVERWORLD : TIDE;
    }

    private static void move(ServerPlayer p, Shot s) {
        var world = p.server.getLevel(where(s));
        require(world != null, "Missing A fixture");
        p.getAbilities().flying = true;
        p.onUpdateAbilities();
        p.teleportTo(world, s.x, s.y, s.z, s.yaw, s.pitch);
        p.connection.resetPosition();
        p.setYHeadRot(s.yaw);
        if (view == 0 && pass == 0) {
            checkGate(p);
            if (Boolean.parseBoolean(test.getProperty("paths"))) Routes.survey(world);
        }
        if (s.name.equals("back")) checkGate(p);
        ready = true;
    }

    private static boolean iris() throws ReflectiveOperationException {
        if (!ModList.get().isLoaded("iris")) return false;
        var api = Class.forName("net.irisshaders.iris.api.v0.IrisApi");
        return Boolean.TRUE.equals(api.getMethod("isShaderPackInUse").invoke(api.getMethod("getInstance").invoke(null)));
    }

    private static void init(Minecraft mc) throws IOException {
        root = mc.gameDirectory.toPath().toRealPath();
        require(root.getParent().endsWith("BR05") && root.getFileName().toString().startsWith("view-"),
                "Not a night test copy");
        try (var in = Files.newInputStream(root.resolve("test.properties"))) {
            test.load(in);
        }
        for (String line : Files.readAllLines(root.resolve("shots.txt"))) {
            var f = line.split("\\s+");
            require(f.length == 7 && f[0].matches("[a-z0-9-]+"), "Bad shot " + line);
            shots.add(new Shot(f[0], Double.parseDouble(f[1]), Double.parseDouble(f[2]), Double.parseDouble(f[3]),
                    Float.parseFloat(f[4]), Float.parseFloat(f[5]), Integer.parseInt(f[6])));
        }
        study = "true".equals(test.getProperty("study"));
        started = true;
        mc.createWorldOpenFlows().openWorld("Tidewatch", () -> failure = new IOException("Cannot open copy"));
    }

    private static void inspect(Minecraft mc, Shot shot) throws Exception {
        var pos = mc.player.blockPosition();
        var kind = mc.level.dimensionType();
        if (shot.name.equals("outside")) {
            require(kind.effectsLocation().toString().equals("minecraft:overworld")
                    && !kind.fixedTime().isPresent() && !mc.level.effects().getClass().getName().contains("TideNight"),
                    "Night leaked to Overworld");
            System.out.println("BR05 OUTSIDE " + mc.level.dimension().location() + " effects=" + kind.effectsLocation()
                    + " shader=" + iris() + " day=" + mc.level.getDayTime() + " angle=" + mc.level.getTimeOfDay(0));
        }
        require(iris() == test.getProperty("profile").endsWith("grey"), "Unintended shader state");
        if (view == 0 || shot.name.equals("back")) {
            var expected = Boolean.parseBoolean(test.getProperty("night")) ? "lastcitadel:tide_night" : "minecraft:overworld";
            if (study) expected = "lastcitadel:night_review";
            require(kind.effectsLocation().toString().equals(expected), "Wrong effects " + kind);
            require(kind.fixedTime().orElseThrow() == Integer.parseInt(test.getProperty("fixed")), "Wrong time");
            require(mc.level.dimension().equals(TIDE), "Wrong lobby");
            System.out.println("BR05 PROFILE " + test + " effects=" + mc.level.effects().getClass().getName()
                    + " iris=" + ModList.get().isLoaded("iris") + " shader=" + iris()
                    + " gamma=" + mc.options.gamma().get() + " day=" + mc.level.getDayTime()
                    + " angle=" + mc.level.getTimeOfDay(0) + " packs=" + mc.getResourceManager().listPacks()
                    .map(p -> p.packId()).filter(n -> n.startsWith("file/")).toList());
        }
        if (shot.name.equals("square") || shot.name.equals("back") || shot.name.equals("hall") || shot.name.startsWith("gate"))
            require(mc.level.getBlockEntity(TideGate.anchor(MARK)) instanceof TideGate.Heart, "Missing gate on client");
        int people = mc.level.getEntitiesOfClass(Patron.class, new AABB(-23,78,10,23,97,46)).size();
        if (shot.name.equals("hearth") || shot.name.equals("patrons")) require(people == 6, "Residents " + people);
        System.out.println("BR05 SHOT " + prefix() + shot.name + " " + mc.player.position() + " yaw=" + shot.yaw
                + " pitch=" + shot.pitch + " fov=" + shot.fov + " tick=" + mc.level.getGameTime()
                + " sections=" + lastCount + " frames=" + frames + " people=" + people + " sky=" + mc.level.getBrightness(LightLayer.SKY, pos)
                + " block=" + mc.level.getBrightness(LightLayer.BLOCK, pos));
    }

    private static boolean settled(Minecraft mc, Shot shot) {
        var renderer = mc.levelRenderer;
        int n = renderer.countRenderedSections();
        boolean facade = true;
        if (shot.name.equals("square") || shot.name.equals("back")) {
            for (int x : new int[]{-7, 7}) for (int y : new int[]{88, 98})
                facade &= renderer.isSectionCompiled(new BlockPos(x, y, -69));
            facade &= mc.level.getBlockEntity(TideGate.anchor(MARK)) instanceof TideGate.Heart;
        }
        boolean quiet = facade && n > 0 && Math.abs(lastCount - n) <= 1 && renderer.hasRenderedAllSections();
        lastCount = n;
        stable = quiet ? stable + 1 : 0;
        if (++frames % 200 == 0) System.out.println("BR05 BUILD " + shot.name + " " + n + " stable=" + stable
                + " facade=" + facade + " queueEmpty=" + renderer.hasRenderedAllSections());
        require(frames < 900, "Unfinished mesh " + shot.name);
        boolean transfer = view == 0 || shot.name.equals("outside") || shot.name.equals("back");
        return frames >= (transfer ? 150 : 50) && stable >= 14;
    }

    private static String prefix() { return study ? (char) ('a' + pass) + "-" : ""; }

    @SubscribeEvent
    public static void tick(ClientTickEvent.Post event) {
        if (finished || !"br05".equals(System.getProperty("lastcitadel.probe"))) return;
        var mc = Minecraft.getInstance();
        try {
            if (failure != null) throw failure;
            if (++ticks > 12000) throw new IOException("Timeout " + mc.screen);
            if (ticks % 400 == 0) System.out.println("BR05 WAIT " + ticks + " screen=" + mc.screen);
            if (!started) {
                if (mc.getOverlay() == null && mc.screen instanceof TitleScreen && mc.isGameLoadFinished()) init(mc);
                return;
            }
            if (!backup && mc.screen instanceof BackupConfirmScreen screen
                    && screen.getTitle().getString().equals(Component.translatable("selectWorld.backupQuestion.experimental").getString())) {
                String label = Component.translatable("selectWorld.backupJoinConfirmButton").getString();
                for (var w : screen.children()) if (w instanceof Button b && b.getMessage().getString().equals(label)) {
                    backup = true;
                    b.onPress();
                    return;
                }
            }
            var server = mc.getSingleplayerServer();
            if (server == null || mc.level == null || mc.player == null) return;
            require(server.getWorldData().getLevelName().equals("Tidewatch"), "Wrong world");
            Shot shot = shots.get(view);
            if (!submitted) {
                submitted = true;
                var uuid = mc.player.getUUID();
                server.execute(() -> {
                    try {
                        if (view == 0 && !Island.warm(server.getLevel(TIDE))) {
                            submitted = false;
                            return;
                        }
                        move(server.getPlayerList().getPlayer(uuid), shot);
                    }
                    catch (Exception ex) { failure = ex; }
                });
            }
            if (!ready || mc.level.dimension() != where(shot) || mc.screen != null || mc.getOverlay() != null) return;
            var target = mc.getMainRenderTarget();
            if (target.width != 1600 || target.height != 900) {
                mc.getWindow().setWidth(1600);
                mc.getWindow().setHeight(900);
                mc.resizeDisplay();
                frames = 0;
                return;
            }
            mc.options.hideGui = true;
            mc.options.fov().set(shot.fov);
            mc.player.setYRot(shot.yaw);
            mc.player.setXRot(shot.pitch);
            if (!settled(mc, shot)) return;
            require(mc.player.distanceToSqr(shot.x, shot.y, shot.z) < .0001, "Wrong position " + mc.player.position());
            inspect(mc, shot);
            try (var image = Screenshot.takeScreenshot(target)) {
                require(image.getWidth() == 1600 && image.getHeight() == 900, "Wrong viewport");
                image.writeToFile(root.resolve(prefix() + shot.name + ".png"));
            }
            submitted = ready = false;
            stable = frames = 0;
            if (++view == shots.size()) {
                if (study && pass < 2) {
                    Study.sample = ++pass;
                    view = 0;
                    return;
                }
                server.execute(() -> Island.release(server.getLevel(TIDE)));
                String msg = "BR05 PASS frames=" + view * (pass + 1);
                Files.writeString(root.resolve("BR05.pass"), msg);
                System.out.println(msg);
                finished = true;
                mc.stop();
            }
        } catch (Exception ex) {
            System.out.println("BR05 FAIL " + ex);
            ex.printStackTrace();
            finished = true;
            mc.stop();
        }
    }
}
