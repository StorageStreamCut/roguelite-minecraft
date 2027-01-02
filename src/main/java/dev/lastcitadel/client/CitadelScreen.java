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

/** Native focus, server snapshots and a shared local grid for all menu surfaces. */
public abstract class CitadelScreen extends Screen {
    private final MenuMotion motion = new MenuMotion();
    private float openness;
    private long changedAt = -1000;
    protected View view;
    protected int ticks;
    protected UiViewport area;
    private CitadelUi drawing;
    private String footer;
    private int footerColor;
    private UUID waiting = NONE;
    private int sent;
    private int pointerX = -1, pointerY = -1;
    private static final Object THEME_SWITCH = new Object();
    private static final Object ROTATION = new Object();
    protected float previewAngle;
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
    // A standalone class preview runs before a world exists. Once connected, trust the
    // server's UUID (a local profile can have a different ID on a loopback server).
    private UUID localId() {
        return minecraft.player == null ? minecraft.getUser().getProfileId() : minecraft.player.getUUID();
    }
    protected final boolean leader() { return localId().equals(view.party().leaderId()); }
    protected final Member self() {
        UUID id = localId();
        return view.party().players().stream().filter(p -> p.id().equals(id))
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
        area = panelWidth() == 640 && panelHeight() == 360 ? UiViewport.full(width, height)
                : UiViewport.panel(width, height, panelWidth(), panelHeight());
        pointed = null;
        build();
        if (themeControl()) {
            control(area.width() - (full() ? 142 : 114), full() ? 15 : 4, full() ? 123 : 109, 17, THEME_SWITCH, "Сменить тему", true, "",
                    ThemeSettings::toggle).plain();
        }
    }

    protected int panelWidth() { return 324; }
    protected int panelHeight() { return 178; }
    protected boolean themeControl() { return panel() != Panel.TRAVEL; }
    private boolean full() { return panelWidth() == 640; }
    protected MenuSurface.Style surface() {
        return full() ? MenuSurface.Style.HALL : MenuSurface.Style.FLOATING;
    }
    protected int centre() { return 320; }
    protected abstract void build();
    protected abstract void content(CitadelUi ui);

    protected final void groupTabs() {
        var current = panel();
        boolean roster = current == Panel.PARTY || current == Panel.PORTAL;
        boolean unassigned = self().classId().equals(EMPTY);
        boolean invite = view.party().contacts().stream().anyMatch(Contact::invitedMe);
        int x = full() ? 26 : 6, y = full() ? 13 : 4;
        button(x, y, 56, 20, "К группе", !roster, false, "Состав и готовность",
                () -> open(Panel.PARTY)).caption("Группа").tab(roster);
        button(x + 62, y, 70, 20, unassigned ? "Выбрать класс" : "Сменить класс", current != Panel.CLASS,
                unassigned, "Снаряжение и способности", () -> open(Panel.CLASS))
                .caption("Классы").tab(current == Panel.CLASS);
        button(x + 138, y, 64, 20, invite ? "Есть приглашение" : "Игроки", current != Panel.DIRECTORY,
                invite, invite ? "Вас пригласили в группу" : "Игроки и приглашения",
                () -> open(Panel.DIRECTORY)).caption(invite ? "Игроки!" : "Игроки").tab(current == Panel.DIRECTORY);
    }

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

    /** The large preview is a native focus target. Rotation never sends an intent. */
    protected final Action rotateModel(int x, int y, int w, int h) {
        boolean avatar = switch (panel()) {
            case NONE, PARTY, CLASS, DIRECTORY, TAILOR -> true;
            default -> false;
        };
        return control(x, y, w, h, ROTATION, avatar ? "Повернуть персонажа" : "Повернуть оружие", true,
                "Тяните мышью  ·  Щелчок или Enter для поворота",
                () -> previewAngle = (previewAngle + 30) % 360).plain().caption("");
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

    /** Local subpages (a price card or a wardrobe tab) never relinquish the server view. */
    protected final void transition() {
        changedAt = net.minecraft.Util.getMillis();
        clearFocus();
        refreshControls();
    }

    protected final void footer(String note) {
        footer = note;
        footerColor = drawing.theme.label;
    }

    protected final void feedback(String note, int color) {
        footer = note;
        footerColor = color;
    }

    private void drawFooter(CitadelUi ui) {
        String error = notice.visible(ticks);
        if (!error.isBlank()) feedback(error, UiTheme.DANGER);
        else if (pending() && ticks - sent > 6) feedback("Ждём ответ сервера…", ui.theme.key);
        else if (pointed != null && pointed.key == THEME_SWITCH)
            footer("Сменить тему на «" + ui.theme.other().title + "»");
        else if (pointed != null && !pointed.tip.isBlank()) footer(pointed.tip);
        if (panel() != Panel.TRAVEL)
            ui.center(footer, ui.width / 2, ui.height - (full() ? 16 : 11), ui.width - 24, footerColor);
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
            if (!isDragging() && getFocused() != null && !getFocused().isMouseOver(x, y)) clearFocus();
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
        if (key == GLFW.GLFW_KEY_TAB) return super.keyPressed(key, scan, mods);
        if (!ClientNetwork.THEME.isUnbound() && ClientNetwork.THEME.matches(key, scan)
                && ClientNetwork.THEME.isConflictContextAndModifierActive()) {
            if (!switching) ThemeSettings.toggle();
            switching = true;
            return true;
        }
        if (key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER || key == GLFW.GLFW_KEY_SPACE) {
            if (downKey == key) return true;
            downKey = key;
            // Native buttons (including tabs and Cancel) own Enter when they have focus.
            if (getFocused() instanceof Action action && !action.custom)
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
        paint(g, mx, my, delta, motion.enter());
    }

    @Override public final void removed() {
        motion.retire(this);
        super.removed();
    }

    final void paint(GuiGraphics g, int mx, int my, float delta, float opacity) {
        float turn = MenuMotion.ease(net.minecraft.Util.getMillis() - changedAt, 164);
        openness = opacity;
        pointed = getFocused() instanceof Action a ? a : null;
        boolean suppress = pointed != null && !pointed.isMouseOver(mx, my);
        if (pointed == null) {
            for (var w : children()) {
                if (w instanceof Action a && a.visible && a.contains(mx, my)) {
                    pointed = a;
                    break;
                }
            }
        }
        float fade = opacity * (.6f + .4f * turn);
        if (fade <= .01f) return;
        if (fade < 1) MenuFade.capture(g);
        else if (minecraft.screen == this) MenuFade.release();
        try (var ui = new CitadelUi(g, area)) {
            if (turn < 1) g.pose().translate(0, 4 * (1 - turn), 0);
            drawing = ui;
            footer("Tab  ·  Далее     Esc  ·  Закрыть");
            super.render(g, suppress ? -1 : mx, suppress ? -1 : my, delta);
            drawFooter(ui);
        } finally { drawing = null; }
        if (fade < 1) MenuFade.blend(g, fade);
    }

    @Override public final void renderBackground(GuiGraphics g, int mx, int my, float delta) {
        // The framework can ask for a background without a full render.
        if (drawing == null) return;
        MenuSurface.backdrop(drawing, surface(), centre(), openness);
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
        private boolean primary, plain, custom, selectedTab, secondary, circular;
        private String visibleName;
        private boolean turned;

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
        public Action rightClick() { secondary = true; return this; }
        public Action circle() { circular = true; return this; }

        private boolean contains(double mx, double my) {
            double u = (mx - getX()) / getWidth(), v = (my - getY()) / getHeight();
            if (u < 0 || u >= 1 || v < 0 || v >= 1) return false;
            return !circular || (u - .5) * (u - .5) + (v - .5) * (v - .5) <= .25;
        }
        @Override public boolean isMouseOver(double mx, double my) {
            return active && visible && contains(mx, my);
        }
        @Override protected boolean clicked(double mx, double my) {
            return isMouseOver(mx, my);
        }
        @Override protected boolean isValidClickButton(int button) {
            return secondary && button == GLFW.GLFW_MOUSE_BUTTON_RIGHT || super.isValidClickButton(button);
        }
        public Action caption(String text) { visibleName = text; return this; }
        public Action tab(boolean selected) { plain = true; selectedTab = selected; return this; }
        @Override public void onClick(double x, double y, int button) {
            if (key == ROTATION) turned = false;
            else super.onClick(x, y, button);
        }

        @Override protected void onDrag(double x, double y, double dx, double dy) {
            if (key == ROTATION && dx != 0) {
                previewAngle = (previewAngle + (float) dx * 2 / area.scale()) % 360;
                turned = true;
            }
        }

        @Override public void onRelease(double x, double y) {
            if (key == ROTATION && !turned && isFocused() && contains(x, y)) onPress();
        }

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
            if (key == ROTATION) {
                if (hot) {
                    MenuSurface.diamond(ui, x + 3, cy, 2, ui.theme.key);
                    MenuSurface.diamond(ui, x + w - 3, cy, 2, ui.theme.key);
                }
            } else if (key == THEME_SWITCH) {
                String shortcut = ClientNetwork.THEME.isUnbound() ? ""
                        : ClientNetwork.THEME.getTranslatedKeyMessage().getString() + " · ";
                String label = shortcut + ui.theme.title;
                ui.right(ui.measure(label) <= w - 6 ? label : ui.theme.title, x + w - 5, cy, w - 6,
                        hot ? ui.theme.highlight : ui.theme.subtle);
            } else {
                if (plain) {
                    if (selectedTab || hot) {
                        int c = selectedTab ? ui.theme.key : ui.theme.label;
                        int base = y + h - 1;
                        MenuSurface.wash(ui, x, base, w / 2, 1, 0, c);
                        MenuSurface.wash(ui, x + w / 2, base, w / 2, 1, c, 0);
                        MenuSurface.diamond(ui, x + w / 2, base, 2, c);
                    }
                } else MenuSurface.action(ui, x, y, w, h, active && primary, hot);
                int color = selectedTab ? ui.theme.key : !active ? ui.theme.subtle
                        : primary && !plain ? ui.theme.base : hot ? ui.theme.highlight
                        : primary ? UiTheme.SUCCESS : ui.theme.paper;
                ui.center(visibleName, x + w / 2, cy, w - 8, color);
            }
        }
    }
}
