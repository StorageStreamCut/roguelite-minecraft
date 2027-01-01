package dev.lastcitadel.client;

import java.util.UUID;
import net.minecraft.client.gui.ComponentPath;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.narration.NarratedElementType;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.*;

/** One snapshot, native Minecraft hit targets and a shared art direction for all Citadel screens. */
public abstract class CitadelScreen extends Screen {
    protected View view;
    protected int ticks;
    protected UiViewport area;
    private CitadelUi drawing;
    private UUID waiting = NONE;
    private int sent;
    private int pointerX = -1, pointerY = -1;
    private static final Object THEME_SWITCH = new Object();
    private int downKey = -1;
    private boolean switching;
    private Action pointed;
    ScreenNotice notice = ScreenNotice.CLEAR;

    protected CitadelScreen(View view) {
        super(Component.literal(Words.title(view.panel())));
        this.view = view;
        report(view);
    }

    protected final Panel panel() { return view.panel(); }
    protected final boolean leader() { return minecraft.player.getUUID().equals(view.party().leaderId()); }
    protected final Member self() {
        return view.party().players().stream().filter(p -> p.id().equals(minecraft.player.getUUID()))
                .findFirst().orElseThrow();
    }

    void update(View next) {
        if (pending() && waiting.equals(next.requestId())) {
            waiting = NONE;
            acknowledged(next);
        }
        boolean changed = next.revision() != view.revision() || !next.options().equals(view.options())
                || next.run().wallet() != view.run().wallet() || next.run().phase() != view.run().phase()
                || !next.party().equals(view.party()) || !next.run().route().equals(view.run().route());
        view = next;
        report(next);
        if (changed && area != null) refreshControls();
    }

    interface KeyedControl { Object focusKey(); }

    final void refreshControls() {
        Object focus = getFocused() instanceof KeyedControl button ? button.focusKey() : null;
        rebuildWidgets();
        if (focus == null) return;
        for (var item : children()) {
            if (item instanceof Action w && focus.equals(w.focusKey()) && w.active && w.visible) {
                setFocused(w);
                return;
            }
        }
    }

    @Override protected void repositionElements() { refreshControls(); }
    // Never pre-arm the first purchase/choice after an unsolicited server update.
    @Override protected void setInitialFocus() {}

    private void report(View next) {
        if (next.panel() != Panel.RESULT) notice = notice.receive(next.requestId(), next.result(), ticks);
    }

    @Override protected final void init() {
        area = UiViewport.fit(width, height);
        pointed = null;
        build();
        if (panel() != Panel.TRAVEL) {
            control(1205, 20, 326, 50, THEME_SWITCH, "Сменить тему", true, "",
                    ThemeSettings::toggle);
        }
    }

    protected abstract void build();
    protected abstract void content(CitadelUi ui);
    protected Scene background() { return Scene.SKY; }

    /** Unsolicited snapshots must never acknowledge a payment. */
    protected void acknowledged(View reply) {}

    /** Moving over adjacent cards on the way to Confirm must not change the selection. */
    protected void hover(Object key) {}
    protected void inspect(Object key) {}
    protected final Object pointedKey() { return pointed == null ? null : pointed.key; }
    protected boolean acceptPreview() { return false; }
    protected boolean navigate(int key) { return false; }

    protected final void focus(Object key) {
        for (var item : children()) {
            if (item instanceof Action w && w.active && w.visible && w.focusKey().equals(key)) {
                if (w != getFocused()) changeFocus(ComponentPath.path(this, ComponentPath.leaf(w)));
                return;
            }
        }
    }

    protected final Action button(int x, int y, int w, int h, String text, boolean enabled, boolean primary,
                                  String tip, Runnable command) {
        return control(x, y, w, h, text, text, enabled, tip, command).primary(primary);
    }

    protected final Action control(int x, int y, int w, int h, Object key, String name,
                                   boolean enabled, String tip, Runnable command) {
        return addRenderableWidget(new Action(x, y, w, h, key, name, enabled, tip, command));
    }

    protected final void send(Verb verb, UUID target, ResourceLocation key, int value) {
        if (pending()) return;
        var intent = view.intent(verb, target, key, value);
        waiting = intent.requestId();
        sent = ticks;
        ClientNetwork.send(intent);
    }
    protected final void send(Verb verb) { send(verb, NONE, EMPTY, 0); }
    protected final void open(Panel panel) { send(Verb.OPEN, NONE, EMPTY, panel.ordinal()); }
    protected final boolean pending() { return !waiting.equals(NONE); }

    protected final void footer(CitadelUi ui, String tab, String esc, String note) {
        // The footer is the tooltip area. It cannot cover another interactive target.
        String tip = pointedKey() == THEME_SWITCH ? "Сменить тему на «" + ui.theme.other().title + "»"
                : pointed == null ? "" : pointed.tip;
        ui.footer(tab, esc, tip.isBlank() ? note : tip);
    }

    protected final void stageHint(CitadelUi ui, String tab) {
        footer(ui, tab, "Закрыть", (leader() ? "Лидер группы" : "Участник группы")
                + "    ·    Этап " + view.run().stage());
    }

    @Override public void tick() {
        ticks++;
        if (pending() && ticks - sent >= 80) {
            notice = ScreenNotice.timeout(waiting, ticks);
            waiting = NONE;
            ClientNetwork.send(Intent.sync());
        }
    }

    @Override protected void changeFocus(ComponentPath path) {
        super.changeFocus(path);
        if (getFocused() instanceof Action a) inspect(a.key);
        var window = minecraft.getWindow();
        pointerX = (int) (minecraft.mouseHandler.xpos() * width / window.getScreenWidth());
        pointerY = (int) (minecraft.mouseHandler.ypos() * height / window.getScreenHeight());
    }

    @Override public void mouseMoved(double x, double y) {
        if ((int)x != pointerX || (int)y != pointerY) {
            if (getFocused() != null && !getFocused().isMouseOver(x, y)) clearFocus();
            pointerX = (int)x;
            pointerY = (int)y;
            for (var item : children()) {
                if (item instanceof Action a && a.isMouseOver(x, y)) { hover(a.key); break; }
            }
        }
        super.mouseMoved(x, y);
    }

    @Override public boolean mouseClicked(double x, double y, int button) {
        boolean handled = super.mouseClicked(x, y, button);
        if (getFocused() != null && (!handled || !children().contains(getFocused()))) clearFocus();
        return handled;
    }

    @Override public boolean keyPressed(int key, int scan, int mods) {
        if (!ClientNetwork.THEME.isUnbound() && ClientNetwork.THEME.matches(key, scan)) {
            if (!switching) ThemeSettings.toggle();
            switching = true;
            return true;
        }
        if (key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER || key == GLFW.GLFW_KEY_SPACE) {
            if (downKey == key) return true;
            downKey = key;
            // Enter on the theme control must not accept a reward or confirm a purchase.
            if (getFocused() instanceof Action action && action.key == THEME_SWITCH)
                return super.keyPressed(key, scan, mods);
            if (getFocused() == null && key != GLFW.GLFW_KEY_SPACE && acceptPreview()) return true;
        }
        return navigate(key) || super.keyPressed(key, scan, mods);
    }

    @Override public boolean keyReleased(int key, int scan, int mods) {
        if (ClientNetwork.THEME.matches(key, scan)) switching = false;
        if (key == downKey) downKey = -1;
        return super.keyReleased(key, scan, mods);
    }

    @Override public final void render(GuiGraphics g, int mx, int my, float delta) {
        pointed = getFocused() instanceof Action a ? a : null;
        boolean suppress = pointed != null && !pointed.isMouseOver(mx, my);
        if (pointed == null) {
            for (var w : children()) {
                if (w instanceof Action a && a.visible && a.getRectangle().containsPoint(mx, my)) {
                    pointed = a;
                    break;
                }
            }
        }
        try (var ui = new CitadelUi(g, area)) {
            drawing = ui;
            super.render(g, suppress ? -1 : mx, suppress ? -1 : my, delta);
            String err = notice.visible(ticks);
            boolean busy = pending() && ticks - sent > 6;
            if (busy || !err.isEmpty()) status(ui, busy ? "Ждём ответ сервера…" : err, busy ? ui.theme.key : UiTheme.DANGER);
        } finally { drawing = null; }
    }

    protected void status(CitadelUi ui, String message, int color) {
        ui.g.fill(755, 827, 1545, 894, ui.theme.base);
        ui.right(message, 1517, 856, 20, 750, color);
    }

    @Override public final void renderBackground(GuiGraphics g, int mx, int my, float delta) {
        // The framework can ask for a background without a full render.
        if (drawing == null) return;
        drawing.background(background());
        content(drawing);
    }

    @Override public void onClose() {
        if (panel() != Panel.NONE) ClientNetwork.send(view.intent(Verb.CLOSE, NONE, EMPTY, 0));
        super.onClose();
    }
    @Override public boolean isPauseScreen() { return false; }

    public final class Action extends AbstractButton implements KeyedControl {
        private final Runnable command;
        private final Object key;
        private final String tip;
        private final int x, y, w, h;
        private boolean primary, plain, custom;
        private String visibleName, keycap;
        private Art badge;

        Action(int x, int y, int w, int h, Object key, String name, boolean enabled, String tip, Runnable command) {
            super(area.x(x), area.y(y), area.x(x + w) - area.x(x), area.y(y + h) - area.y(y),
                    Component.literal(name));
            this.command = command;
            this.key = key;
            this.tip = tip;
            this.visibleName = name;
            this.x = x;
            this.y = y;
            this.w = w;
            this.h = h;
            this.active = enabled;
        }

        public Action primary(boolean value) { primary = value; return this; }
        public Action plain() { plain = true; return this; }
        public Action custom() { custom = true; return this; }
        public Action caption(String text) { visibleName = text; return this; }
        public Action keycap(String text) { keycap = text; return this; }
        public Action badge(Art art) { badge = art; return this; }
        @Override public Object focusKey() { return key; }
        @Override public void onPress() { if (active && visible) command.run(); }
        @Override protected void updateWidgetNarration(NarrationElementOutput output) {
            defaultButtonNarrationText(output);
            if (!tip.isBlank()) output.add(NarratedElementType.HINT, Component.literal(tip));
        }

        @Override protected void renderWidget(GuiGraphics g, int mx, int my, float delta) {
            if (custom) return;
            var ui = drawing;
            boolean hot = active && isHoveredOrFocused();
            int cy = y + h / 2;
            if (key == THEME_SWITCH) {
                String text = "Тема  ·  " + ui.theme.title;
                int left = 1518 - ui.labelWidth(text, 18);
                ui.shade(1440, cy, 322, 106, .48f);
                ui.right(text, 1518, cy, 18, 230, hot ? ui.theme.highlight : ui.theme.paper);
                if (!ClientNetwork.THEME.isUnbound())
                    ui.right(ClientNetwork.THEME.getTranslatedKeyMessage().getString(),
                            left - 14, cy, 18, Math.min(93, left - x - 16), ui.theme.key);
                if (hot) ui.focus(x + 10, cy);
                return;
            }
            int px = w < 60 ? 32 : plain ? 19 : 21;
            int extra = keycap != null ? ui.labelWidth(keycap, 19) + 17 : badge == null ? 0 : 39;
            int limit = w - extra - (w < 100 ? 14 : 50);
            int start = x + (w - extra - Math.min(limit, ui.labelWidth(visibleName, px))) / 2;
            if (hot && w >= 100) ui.focus(start - 17, cy);
            if (keycap != null) ui.key(keycap, start, cy, extra - 17);
            else if (badge != null) ui.art(badge, start + 14, cy, 27, active ? 1f : .65f);
            int color = !active ? ui.theme.subtle : hot ? ui.theme.highlight
                    : primary ? ui.theme.key : ui.theme.label;
            ui.center(visibleName, x + (w + extra) / 2, cy, px, limit, color);
        }
    }
}
