package dev.lastcitadel.client.classselect;

import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Hero;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import static dev.lastcitadel.api.Contract.*;

/** A owns selection and ready flags. Hover/focus is purely a local preview. */
public final class ClassScreen extends Screen {
    private static final int GOLD = 0xfff6d595, TEXT = 0xffe6e1ef;
    private View view;
    private Hero preview = Hero.WARRIOR;
    private int top, left, span, step;
    private boolean sent;
    private Button confirm;
    private final java.util.EnumMap<Hero,Button> cards = new java.util.EnumMap<>(Hero.class);
    private static String style(Hero h) {
        return switch (h) {
            case WARRIOR -> "Ближний бой · контроль и защита";
            case RANGER -> "Дальний бой · подвижность и серии";
            case MAGE -> "Магия · взрывной урон по области";
            case PRIEST -> "Поддержка · свет и лечение";
        };
    }

    private ClassScreen(View view) {
        super(Component.literal("Выбор класса"));
        this.view = view;
        var player = Minecraft.getInstance().player;
        if (player != null) view.party().players().stream().filter(m -> m.id().equals(player.getUUID()))
                .map(m -> Hero.find(m.classId())).filter(java.util.Objects::nonNull).findFirst().ifPresent(h -> preview = h);
    }

    public static void receive(View view) {
        var mc = Minecraft.getInstance();
        if (view.panel() == Panel.CLASS && view.run().phase().lobby()) {
            if (mc.screen instanceof ClassScreen screen) {
                screen.view = view;
                // A party broadcast has no request ID and is not an acknowledgement.
                if (!NONE.equals(view.requestId())) screen.sent = false;
                screen.updateButtons();
            } else mc.setScreen(new ClassScreen(view));
        } else if (mc.screen instanceof ClassScreen) mc.setScreen(null);
    }

    private boolean enabled(Hero hero) {
        return view.options().stream().anyMatch(o -> o.enabled() && o.id().equals(hero.key));
    }

    private void updateButtons() {
        cards.forEach((hero,button) -> button.active = !sent && enabled(hero));
        confirm.active = !sent && enabled(preview);
    }

    @Override protected void init() {
        span = Math.min(484, width - 16) / 4 * 4;
        step = span / 4;
        left = (width - span) / 2;
        top = (height - 208) / 2;
        for (Hero h : Hero.values()) {
            var button = Button.builder(Component.literal(h.title), b -> { preview = h; updateButtons(); })
                    .bounds(left + step * h.ordinal() + 3, top + 64, step - 6, 18).build();
            cards.put(h,button);
            addRenderableWidget(button);
        }
        confirm = addRenderableWidget(Button.builder(Component.literal("Подтвердить"), button -> {
            if (sent || !enabled(preview)) return;
            sent = true;
            updateButtons();
            ClientBridge.send(Verb.SELECT_CLASS, NONE, preview.key, 0);
        }).bounds(width/2 - 106, top + 181, 120, 20).build());
        addRenderableWidget(Button.builder(Component.literal("Назад"), b -> onClose())
                .bounds(width/2 + 20, top + 181, 86, 20).build());
        updateButtons();
    }

    @Override public void render(GuiGraphics g, int x, int y, float delta) {
        renderBackground(g, x, y, delta);
        g.fill(left-2, top-2, left+span+2, top+210, 0xffa77d50);
        g.fill(left-1, top-1, left+span+1, top+209, 0xff111022);
        g.drawCenteredString(font, title, width/2, top+7, GOLD);
        for (Hero h : Hero.values()) {
            int dx = left + step * h.ordinal();
            int edge = h == preview ? GOLD : 0xff4b435b;
            g.fill(dx+2, top+22, dx+step-2, top+83, edge);
            g.fill(dx+3, top+23, dx+step-3, top+82, h == preview ? 0xff40324a : 0xff222039);
            g.blit(id("textures/gui/" + h.key.getPath() + ".png"), dx + step/2 - 16, top+27,
                    32, 32, 0, 0, 32, 32, 32, 32);
        }
        line(g, preview.title + "  ·  " + preview.gear, 89, GOLD);
        line(g, style(preview), 101, 0xffc7b9dd);
        line(g, preview.first + "  ·  " + preview.attack, 117, TEXT);
        line(g, preview.second + "  ·  " + preview.support, 130, TEXT);
        line(g, preview.passive + "  ·  " + preview.trait, 143, 0xff93dfcc);
        String status = sent ? "Ожидаем ответ…" : !enabled(preview) ? "Класс недоступен" : switch (view.result()) {
            case STALE -> "Состав группы изменился. Подтвердите ещё раз.";
            case OK -> view.message();
            default -> view.message().isBlank() ? "Выбор отклонён. Повторите попытку." : view.message();
        };
        line(g, status, 161, 0xfff2af83);
        for (var widget : renderables) widget.render(g, x, y, delta);
    }

    private void line(GuiGraphics g, String text, int offset, int color) {
        g.drawCenteredString(font, font.plainSubstrByWidth(text, span-12), width/2, top+offset, color);
    }

    @Override public void onClose() {
        ClientBridge.send(Verb.CLOSE,NONE,EMPTY,0);
        super.onClose();
    }
    @Override public boolean isPauseScreen() { return false; }
}
