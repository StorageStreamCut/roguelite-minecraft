package dev.lastcitadel.client;

import java.util.Comparator;
import java.util.List;
import net.minecraft.resources.ResourceLocation;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;

/** Actual challenge options and completion marks are supplied by Profiles, never inferred from rewards. */
final class ChallengeScreen extends CitadelScreen {
    private List<Option> goals = List.of();
    private ResourceLocation inspected;
    private Action choose;
    private int page;

    ChallengeScreen(View view) { super(view); }

    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }
    @Override protected int centre() { return 429; }

    @Override protected void build() {
        goals = view.options().stream().sorted(Comparator.comparing(o -> o.id().equals(EMPTY))).toList();
        if (goals.isEmpty()) {
            button(26, 297, 124, 22, "Закрыть", true, false, "", this::onClose);
            return;
        }
        if (selected() == null)
            inspected = goals.stream().filter(o -> !o.enabled() && !o.id().equals(EMPTY))
                    .findFirst().orElse(goals.getFirst()).id();
        page = goals.indexOf(selected()) / 4;
        for (int i = page * 4; i < Math.min(goals.size(), page * 4 + 4); i++) {
            var o = goals.get(i);
            control(27, 88 + i % 4 * 43, 192, 37, o.id(), o.name(), true, "",
                    () -> { inspect(o.id()); acceptPreview(); }).custom();
        }
        if (goals.size() > 4) {
            button(27, 264, 28, 20, "<", page > 0, false, "Назад", () -> select((page - 1) * 4));
            button(133, 264, 28, 20, ">", page * 4 + 4 < goals.size(), false, "Далее", () -> select((page + 1) * 4));
        }
        button(25, 297, 124, 22, "Закрыть", true, false, "", this::onClose);
        choose = button(251, 297, 170, 23, "Выбрать", false, true, "", this::acceptPreview);
        caption();
    }

    private Option selected() {
        return goals.stream().filter(o -> o.id().equals(inspected)).findFirst().orElse(null);
    }

    private void caption() {
        var current = selected();
        if (current == null || choose == null) return;
        choose.active = current.enabled();
        choose.caption(!current.enabled() ? "Выбрано" : current.id().equals(EMPTY) ? "Снять испытание" : "Выбрать испытание");
    }

    @Override protected void inspect(Object key) {
        if (key instanceof ResourceLocation id) {
            inspected = id;
            caption();
        }
    }

    @Override protected void hover(Object key) { inspect(key); }

    private void select(int index) {
        int i = Math.floorMod(index, goals.size());
        inspect(goals.get(i).id());
        if (page != i / 4) refreshControls();
        focus(inspected);
    }

    @Override protected boolean navigate(int key) {
        if (goals.isEmpty() || (key != GLFW.GLFW_KEY_UP && key != GLFW.GLFW_KEY_DOWN)) return false;
        select(goals.indexOf(selected()) + (key == GLFW.GLFW_KEY_UP ? -1 : 1));
        return true;
    }

    @Override protected boolean acceptPreview() {
        var goal = selected();
        if (goal == null || !goal.enabled()) return false;
        send(Verb.CHALLENGE, goal.target(), goal.id(), 0);
        return true;
    }

    @Override protected void content(CitadelUi ui) {
        ui.subheading("Доска испытаний", 27, 27, 205);
        ui.title("Испытания", 26, 55, 205);
        var goal = selected();
        if (goal == null) {
            ui.label("Пока нет доступных испытаний", 27, 104, 210, ui.theme.label);
            return;
        }
        for (int i = page * 4; i < Math.min(goals.size(), page * 4 + 4); i++) {
            var o = goals.get(i);
            int y = 106 + i % 4 * 43;
            ui.row(27, y - 18, 192, 37, o == goal, o.id().equals(pointedKey()));
            if (o.id().equals(EMPTY)) ui.art(CitadelUi.Art.ROSE, 47, y, 23);
            else MenuArt.option(ui, o, 47, y, 26);
            ui.label(o.name(), 69, y - 6, 148, ui.theme.paper);
            ui.label(!o.enabled() ? "Выбрано" : o.id().equals(EMPTY) ? "Свободный поход" : "Испытание",
                    69, y + 7, 147, o.enabled() ? ui.theme.subtle : UiTheme.SUCCESS);
        }
        if (goals.size() > 4)
            ui.center((page + 1) + " / " + Math.ceilDiv(goals.size(), 4), 94, 274, 65, ui.theme.paper);
        ChallengeArt.draw(ui, goal.id(), 251, 45);
        ui.title(goal.name(), 251, 222, 360);
        var text = goal.id().equals(EMPTY) ? "Пройдите королевство без дополнительных условий." : goal.description();
        ui.lines(ui.wrap(text, 354), 252, 250, false, ui.theme.label);
        footer("↑ ↓   Осмотр      Enter   Выбрать      Смена испытания сбросит вашу готовность");
    }
}
