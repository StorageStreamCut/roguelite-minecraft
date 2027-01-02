package dev.lastcitadel.client;

import dev.lastcitadel.client.classselect.WeaponPreview;
import dev.lastcitadel.gameplay.Hero;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.resources.ResourceLocation;
import org.lwjgl.glfw.GLFW;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.client.CitadelUi.Art;

/** Read-only projection. A locked slot has no display, item title, effect or action. */
final class GalleryScreen extends CitadelScreen {
    private static final List<ResourceLocation> TROPHIES = List.of(
            id("fallen_crown"), id("last_order"), id("rift"), id("redemption"));
    private static final List<Hero> CLASSES = List.of(Hero.WARRIOR, Hero.RANGER, Hero.MAGE, Hero.PRIEST);
    record Slot(ResourceLocation key, Hero hero, Option item) {}
    private List<Slot> slots = List.of();
    private int selected = -1;
    private Action turn;

    GalleryScreen(View view) { super(view); }
    @Override protected int panelWidth() { return 640; }
    @Override protected int panelHeight() { return 360; }
    @Override protected int centre() { return 433; }

    static List<Slot> relics(ResourceLocation world, List<Option> items) {
        if (!world.equals(KINGDOM)) return List.of();
        var result = new ArrayList<Slot>();
        for (int i = 0; i < TROPHIES.size(); i++) {
            var id = TROPHIES.get(i);
            result.add(new Slot(id, CLASSES.get(i), items.stream().filter(o -> o.id().equals(id))
                    .findFirst().orElse(null)));
        }
        return List.copyOf(result);
    }

    private static Slot starter(Option o) {
        Hero hero = switch (o.id().getPath()) {
            case "short_bow", "dagger" -> Hero.RANGER;
            case "staff" -> Hero.MAGE;
            case "wand" -> Hero.PRIEST;
            default -> Hero.WARRIOR;
        };
        return new Slot(o.id(), hero, o);
    }

    private int row(int i) { return 84 + i * (panel() == Panel.RELICS ? 47 : 40); }
    private String name(Slot slot) {
        if (slot.item == null) return "Не открыто";
        return slot.key.equals(id("wand")) ? "Парящая книга" : slot.item.name();
    }

    @Override protected void build() {
        slots = panel() == Panel.RELICS ? relics(view.party().worldId(), view.options())
                : view.options().stream().map(GalleryScreen::starter).toList();
        if (selected < 0 || selected >= slots.size()) {
            selected = 0;
            for (int i = 0; i < slots.size(); i++) {
                if (slots.get(i).item != null) { selected = i; break; }
            }
        }
        for (int i = 0; i < slots.size(); i++) {
            var slot = slots.get(i);
            control(27, row(i), 202, 35, slot.key, name(slot), true, "",
                    () -> select(slot.key)).custom();
        }
        turn = rotateModel(277, 28, 312, 217);
        syncTurn();
        button(27, 295, 119, 23, "Закрыть", true, false, "", this::onClose);
    }

    private void syncTurn() {
        turn.active = turn.visible = !slots.isEmpty() && slots.get(selected).item != null
                && WeaponPreview.available(slots.get(selected).key);
    }

    private void select(ResourceLocation id) {
        for (int i = 0; i < slots.size(); i++) {
            if (slots.get(i).key.equals(id)) {
                if (i != selected) previewAngle = 0;
                selected = i;
                syncTurn();
                return;
            }
        }
    }

    @Override protected void inspect(Object key) {
        if (key instanceof ResourceLocation id) select(id);
    }
    private boolean step(int delta) {
        if (slots.isEmpty()) return false;
        focus(slots.get(Math.floorMod(selected + delta, slots.size())).key);
        return true;
    }
    @Override protected boolean navigate(int key) {
        return switch (key) {
            case GLFW.GLFW_KEY_UP, GLFW.GLFW_KEY_LEFT, GLFW.GLFW_KEY_PAGE_UP -> step(-1);
            case GLFW.GLFW_KEY_DOWN, GLFW.GLFW_KEY_RIGHT, GLFW.GLFW_KEY_PAGE_DOWN -> step(1);
            default -> false;
        };
    }
    @Override public boolean mouseScrolled(double x, double y, double dx, double dy) {
        return dy != 0 && step(dy < 0 ? 1 : -1);
    }

    @Override protected void content(CitadelUi ui) {
        boolean relic = panel() == Panel.RELICS;
        ui.subheading(relic ? "Хранитель реликвий" : "Стартовые комплекты", 27, 26, 206);
        ui.title(relic ? "Реликвии" : "Оружейная", 27, 51, 215);
        if (slots.isEmpty()) {
            ui.label("Пока нет записей", 27, 108, 197, ui.theme.label);
            return;
        }
        if (relic) {
            long known = slots.stream().filter(s -> s.item != null).count();
            ui.section("Открыто " + known + " из " + slots.size(), 27, 71, 194);
        }
        for (int i = 0; i < slots.size(); i++) {
            var slot = slots.get(i);
            int y = row(i);
            ui.row(27, y, 202, 35, i == selected, slot.key.equals(pointedKey()));
            ui.art(slot.item == null ? Art.LOCK : MenuArt.icon(slot.key), 49, y + 18, 24);
            ui.label(name(slot), 70, y + 12, 161, i == selected ? ui.theme.key : ui.theme.paper);
            ui.label(slot.hero.title, 70, y + 25, 151, ui.theme.subtle);
        }
        var slot = slots.get(selected);
        int x = centre();
        if (turn.visible) {
            MenuSurface.dais(ui, x, 236, 97, ui.theme.key);
            WeaponPreview.equipment(ui, slot.key, x, 133, 188, previewAngle);
            if (EquipmentStudies.contains(slot.key)) ui.right("3D-эскиз", 607, 232, 79, ui.theme.subtle);
        } else {
            // A collection seal is intentionally distinct from the 3D turntable.
            MenuSurface.disc(ui, x, 143, 50, ui.theme.tint, ui.theme.key, true);
            ui.art(slot.item == null ? Art.LOCK : MenuArt.icon(slot.key), x, 143, 56);
            ui.center(slot.item == null ? "Закрытая реликвия" : "Знак реликвии", x, 214, 295, ui.theme.key);
        }
        int start = 269;
        ui.title(slot.item == null ? "Тайна королевства" : name(slot), start, 268, 337);
        String description;
        if (slot.item == null) {
            description = "Победите финального босса. Весь отряд откроет одну реликвию для будущих забегов.";
        } else {
            String[] parts = slot.item.description().split("  ·  ", 3);
            description = parts[parts.length - 1];
        }
        var lines = ui.wrap(description, 335);
        ui.lines(lines.subList(0, Math.min(4, lines.size())), start, 290, false, ui.theme.label);
        footer(relic ? "За победы над боссами  ·  Открытия доступны в золотых сундуках"
                : "↑ ↓  Оружие     Мышь  Повернуть     Esc  Закрыть");
    }
}
