package dev.lastcitadel.client;

import java.util.List;
import java.util.UUID;
import net.minecraft.client.gui.screens.inventory.tooltip.ClientTooltipPositioner;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelStyle.*;

/** Native, non-pausing screens. A click is evaluated against the snapshot that rendered the control. */
abstract class CitadelScreen extends Screen {
    @Override
    public void setTooltipForNextRenderPass(List<FormattedCharSequence> lines,
                                             ClientTooltipPositioner positioner, boolean override) {
        super.setTooltipForNextRenderPass(lines, tooltipPositioner(positioner), override);
    }

    protected ClientTooltipPositioner tooltipPositioner(ClientTooltipPositioner anchor) {
        return TooltipBounds.wrap(anchor);
    }

    protected View view;
    protected int left, top, span, tall, bottom;
    protected int ticks;
    private UUID waiting = NONE;
    private int sent;
    ScreenNotice notice = ScreenNotice.CLEAR;

    CitadelScreen(View view) {
        super(Component.literal(Words.title(view.panel())));
        this.view = view;
        report(view);
    }

    Panel panel() { return view.panel(); }
    protected boolean leader() { return minecraft.player.getUUID().equals(view.party().leaderId()); }
    protected Member self() {
        return view.party().players().stream().filter(p -> p.id().equals(minecraft.player.getUUID()))
                .findFirst().orElseThrow();
    }

    void update(View next) {
        if (waiting.equals(next.requestId())) waiting = NONE;
        boolean changed = next.revision() != view.revision() || !next.options().equals(view.options())
                || !next.party().equals(view.party()) || !next.run().route().equals(view.run().route());
        view = next;
        report(next);
        if (changed) refreshControls();
    }

    interface KeyedControl {
        Object focusKey();
    }

    private static Object focusKey(AbstractWidget widget) {
        return widget instanceof KeyedControl keyed ? keyed.focusKey() : widget.getMessage().getString();
    }

    final void refreshControls() {
        Object focus = getFocused() instanceof AbstractWidget button ? focusKey(button) : null;
        rebuildWidgets();
        if (focus == null) return;
        for (var item : children()) {
            if (item instanceof AbstractWidget w && w.active && w.visible && focus.equals(focusKey(w))) {
                setFocused(w);
                return;
            }
        }
        // Never move Enter to an unrelated action when the original offer disappears.
        clearFocus();
    }

    private void report(View next) {
        if (next.panel() != Panel.RESULT) notice = notice.receive(next.requestId(), next.result(), ticks);
    }

    @Override protected void init() {
        span = Math.min(486, width - 18);
        tall = Math.min(250, height - 14);
        left = (width - span) / 2;
        top = (height - tall) / 2;
        bottom = top + tall;
        build();
    }

    protected abstract void build();
    protected abstract void content(GuiGraphics g, int mx, int my, float delta);

    protected Action button(int x, int y, int w, int h, String text, boolean enabled, boolean primary,
                          String tip, Runnable command) {
        return addRenderableWidget(new Action(x, y, w, h, text, enabled, primary, tip, command));
    }

    protected void send(Verb verb, UUID target, ResourceLocation key, int value) {
        if (!waiting.equals(NONE)) return;
        var intent = view.intent(verb, target, key, value);
        waiting = intent.requestId();
        sent = ticks;
        ClientNetwork.send(intent);
    }
    protected void send(Verb verb) { send(verb, NONE, EMPTY, 0); }
    protected void open(Panel panel) { send(Verb.OPEN, NONE, EMPTY, panel.ordinal()); }
    protected void center(GuiGraphics g, String line, int y, int color) {
        g.drawCenteredString(font, fit(font, line, span - 26), width / 2, y, color);
    }

    protected boolean status(GuiGraphics g, int y, String hint) {
        String error = notice.visible(ticks);
        if (!waiting.equals(NONE) && ticks - sent > 6) center(g, "Ждём ответ сервера…", y, GOLD);
        else if (!error.isBlank()) center(g, error, y, RED);
        else {
            if (!hint.isBlank()) center(g, hint, y, MUTED);
            return false;
        }
        return true;
    }

    @Override public void tick() {
        ticks++;
        if (!waiting.equals(NONE) && ticks - sent >= 80) {
            notice = ScreenNotice.timeout(waiting, ticks);
            waiting = NONE;
            ClientNetwork.send(Intent.sync());
        }
    }

    @Override public void mouseMoved(double x, double y) {
        if (getFocused() != null && !getFocused().isMouseOver(x, y)) clearFocus();
        super.mouseMoved(x, y);
    }

    @Override public void render(GuiGraphics g, int mx, int my, float delta) {
        // A stationary pointer on another widget must not compete with keyboard focus.
        boolean keyboard = getFocused() != null && minecraft.getLastInputType().isKeyboard();
        super.render(g, keyboard ? -1 : mx, keyboard ? -1 : my, delta);
    }

    @Override public void renderBackground(GuiGraphics g, int mx, int my, float delta) {
        field(g, width, height, false);
        frame(g, left, top, span, tall);
        center(g, title.getString(), top + 14, GOLD);
        rule(g, left + 14, top + 31, span - 28);
        content(g, mx, my, delta);
    }

    @Override public void onClose() {
        if (panel() != Panel.NONE) ClientNetwork.send(view.intent(Verb.CLOSE, NONE, EMPTY, 0));
        super.onClose();
    }
    @Override public boolean isPauseScreen() { return false; }
}
