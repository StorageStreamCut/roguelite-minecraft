package dev.lastcitadel.client.combat;

import dev.lastcitadel.api.WorldContentManifest.Marker;
import dev.lastcitadel.gameplay.Court;
import dev.lastcitadel.gameplay.tavern.Patron;
import dev.lastcitadel.gameplay.tavern.Role;
import java.util.List;
import java.util.Map;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import org.lwjgl.glfw.GLFW;

/** Local conversations and poses. Station hitboxes and the menu interaction always belong to A. */
final class Residents {
    static final KeyMapping TALK = new KeyMapping("key.lastcitadel.talk", GLFW.GLFW_KEY_J, "Last Citadel");

    private record Speaker(String name, List<String> lines) {
        Speaker(String name, String... lines) { this(name, List.of(lines)); }
    }

    private static final Map<String, Speaker> CAST = Map.of(
            "guard_w", new Speaker("Мира · западный дозор",
                    "Слышишь железо? В оружейной ещё куётся сталь.",
                    "У щитоносца крепок лоб. Обойди его со спины."),
            "guard_e", new Speaker("Торн · восточный дозор",
                    "Северные врата ведут к Королю. Южные — домой.",
                    "Увидишь чумного жреца — бей первым. Он лечит стражу."),
            "smith", new Speaker("Бран · кузнец",
                    "Я ковал тот клинок, что теперь носит Король.",
                    "Прими удар щитом. Следующий твой выпад станет сильнее.",
                    "За новым оружием ищи торговца на карте."),
            "innkeeper", new Speaker("Хольт · трактирщик",
                    "У огня четыре места. Сколько вас вернётся?",
                    "На привале раны затянутся. За столом забудешь и страх.",
                    "Увидишь сундук с зубами — можешь пройти мимо."),
            "herald", new Speaker("Глашатай · вести дозора",
                    "Указ Совета! Сбор отрядов у северных врат.",
                    "За поход без потерь Портной вручит Венец рассвета.",
                    "Выбери на Доске путь без торговцев и дойди до Короля!"),
            "keeper", new Speaker("Роан · хранитель",
                    "Покажи мне трофеи. Табличка откроет книгу реликвий.",
                    "Повергни Короля. Одна реликвия достанется всему отряду."),
            "tailor", new Speaker("Лея · портная",
                    "Венец я плету из нитей первого рассвета.",
                    "Выбери испытание на Доске. За нарядом вернись ко мне."));

    private Marker focus;
    private int line;
    private long until;

    void tick(Minecraft mc, BlockPos origin) {
        boolean pressed = false;
        while (TALK.consumeClick()) pressed = true;
        boolean island = mc.level != null && mc.player != null
                && dev.lastcitadel.api.Contract.id("tidewatch").equals(mc.level.dimension().location());
        if ((!island && origin == null) || mc.screen != null || mc.options.hideGui || !mc.isWindowActive()) {
            focus = null;
            return;
        }
        var p = mc.player;
        var level = mc.level;
        long tick = level.getGameTime();
        Vec3 eye = p.getEyePosition();
        var look = p.getLookAngle();
        Marker best = null;
        double alignment = .94;
        // In Tidewatch the innkeeper moves with the server. Reuse his J dialogue only,
        // never the old court's coordinates, figures, smith sparks or station interactions.
        Patron host = island ? level.getEntitiesOfClass(Patron.class, p.getBoundingBox().inflate(6),
                guest -> guest.role() == Role.HOLT).stream().findFirst().orElse(null) : null;
        for (var m : Court.PEOPLE) {
            if (island && (host == null || !m.tag().equals("innkeeper"))) continue;
            Vec3 feet = island ? host.motion().feet(Role.HOLT, tick)
                    : Court.feet(m, tick, 0).add(Vec3.atLowerCornerOf(origin));
            if (m.tag().equals("smith") && tick % 48 == 0 && eye.distanceToSqr(feet) < 144) {
                for (int i = -1; i <= 1; i++)
                    level.addParticle(ParticleTypes.SMALL_FLAME, feet.x+1, feet.y+1.05, feet.z-.28, .02*i, .055, .025);
            }
            Vec3 point = feet.add(0, 1.48, 0);
            Vec3 delta = point.subtract(eye);
            if (delta.lengthSqr() > 25) continue;
            double dot = delta.normalize().dot(look);
            if (dot > alignment && level.clip(new ClipContext(eye, point, ClipContext.Block.COLLIDER,
                    ClipContext.Fluid.NONE, p)).getType() == HitResult.Type.MISS) {
                alignment = dot;
                best = m;
            }
        }
        if (best != focus) {
            focus = best;
            line = -1;
        }
        if (focus == null || !CAST.containsKey(focus.tag())) return;
        if (pressed) {
            line = (line + 1) % CAST.get(focus.tag()).lines().size();
            until = tick + 140;
        }
    }

    void dialogue(Minecraft mc, GuiGraphics gui, boolean trophy) {
        if (focus == null) return;
        var who = CAST.get(focus.tag());
        if (who == null) return;
        var key = TALK.getTranslatedKeyMessage();
        boolean speaking = line >= 0 && mc.level.getGameTime() < until;
        var title = Component.literal(who.name + "   ·   ").append(key).append(speaking ? " — дальше" : " — говорить");
        String text = !speaking ? "" : focus.tag().equals("keeper") && trophy && line == 0
                ? "Твой трофей над пьедесталом. Корона расколота." : who.lines.get(line);
        int width = Math.min(gui.guiWidth() - 24, Math.max(mc.font.width(title), mc.font.width(text)) + 18);
        var heading = mc.font.split(title, width - 16);
        var body = mc.font.split(Component.literal(text), width - 16);
        int height = 10 + heading.size() * 11 + (speaking ? body.size() * 11 : 0);
        int left = (gui.guiWidth() - width) / 2, top = gui.guiHeight() - 64 - height;
        gui.fill(left, top, left + width, top + height, 0xe7141226);
        gui.fill(left, top, left + 2, top + height, 0xffc7a364);
        int y = top + 6;
        for (var row : heading) {
            gui.drawString(mc.font, row, left + 9, y, 0xffffdc94);
            y += 11;
        }
        if (speaking) for (var row : body) {
            gui.drawString(mc.font, row, left + 9, y, 0xffefeaf5);
            y += 11;
        }
    }

    static float pose(ModelPart model, String tag, long tick, float partial) {
        model.getAllParts().forEach(ModelPart::resetPose);
        float time = (tick % 480) + partial;
        var head = model.getChild("head");
        var right = model.getChild("right");
        var left = model.getChild("left");
        head.yRot = .17f * Mth.sin(time * Mth.TWO_PI / 120);
        float breath = .035f * Mth.sin(time * Mth.TWO_PI / 60);
        head.xRot = breath;
        right.zRot = .065f + breath;
        left.zRot = -.065f - breath;
        switch (tag) {
            case "guard_e", "guard_w" -> {
                float cycle = time % 240;
                float stride = cycle < 220 ? Mth.sin(cycle*Mth.PI/10) : 0;
                model.getChild("step_l").xRot = .55f * stride;
                model.getChild("step_r").xRot = -.55f * stride;
                right.xRot = .045f * stride;
                left.xRot = -.16f * stride;
                model.getChild("cloak").xRot = .18f + .07f * stride;
                float turn = Mth.clamp((cycle - 220) / 20, 0, 1);
                return (tag.equals("guard_e") ? 180 : 0) + (time < 240 ? 0 : 180) + 180 * turn;
            }
            case "smith" -> {
                float swing = time % 48;
                float lift = Mth.clamp(Math.min(swing / 35, (48 - swing) / 8), 0, 1);
                right.xRot = -.43f - lift * 1.45f;
                head.xRot = .35f - lift * .3f;
                return -90;
            }
            case "herald" -> {
                right.xRot = left.xRot = -.78f;
                head.xRot += .24f;
                return 90;
            }
            case "innkeeper" -> {
                left.xRot = -.62f + breath * 4;
                return -90;
            }
            case "tailor" -> {
                right.xRot = -.48f;
                left.xRot = -.63f + breath * 4;
                return 90;
            }
            default -> { return 90; }
        }
    }
}
