package dev.lastcitadel.client.combat.tavern;

import dev.lastcitadel.gameplay.tavern.Meal;
import dev.lastcitadel.gameplay.tavern.TrialCounter;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.Button;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.MenuAccess;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.neoforged.api.distmarker.Dist;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.client.event.RegisterMenuScreensEvent;
import static dev.lastcitadel.api.Contract.MOD_ID;

/** Small, opt-in B test client. No dependencies on A's screens or assets. */
@EventBusSubscriber(modid = MOD_ID, value = Dist.CLIENT)
public final class HoltScreen extends Screen implements MenuAccess<TrialCounter> {
    private static final int PAPER = 0xfff9ecd4, HONEY = 0xffffc279, MUTED = 0xffcbbba3;
    private final TrialCounter menu;
    private boolean food;
    private int x, y, w, h, drawn;

    @SubscribeEvent public static void register(RegisterMenuScreensEvent event) {
        if (TrialCounter.type() != null) event.register(TrialCounter.type(), HoltScreen::new);
    }

    private HoltScreen(TrialCounter menu, Inventory unused, Component line) {
        super(line);
        this.menu = menu;
    }

    @Override public TrialCounter getMenu() { return menu; }
    @Override public boolean isPauseScreen() { return false; }
    @Override public void onClose() { minecraft.player.closeContainer(); }

    @Override public void tick() {
        if (drawn != menu.button(null)) rebuildWidgets();
    }

    @Override protected void init() {
        drawn = menu.button(null);
        w = Math.min(width - 16, food ? 262 : 218);
        h = food ? 152 : 78 + 10 * font.split(title, w - 24).size();
        x = width - w - 9;
        y = height - h - 10;
        addRenderableWidget(new Row(x + w - 23, y + 4, 18, 17, "×", null, this::onClose));
        if (!food) {
            addRenderableWidget(new Row(x + 9, y + h - 31, w - 18, 22, "Еда и напитки", null,
                    () -> { food = true; rebuildWidgets(); }));
            return;
        }
        int top = y + 35;
        for (Meal item : Meal.values()) {
            var row = addRenderableWidget(new Row(x + 8, top, w - 16, 29, item.title, item, () -> send(item)));
            row.active = menu.choice() != item && !menu.replaced();
            top += 30;
        }
        if (menu.choice() != null) addRenderableWidget(new Row(x + w - 88, y + h - 22,
                80, 16, "Снять заказ", null, () -> send(null)));
    }

    private void send(Meal item) {
        minecraft.gameMode.handleInventoryButtonClick(menu.containerId, menu.button(item));
    }

    @Override public void renderBackground(GuiGraphics g, int mx, int my, float partial) {
        g.fill(x, y, x + w, y + h, 0xee1b1512);
        g.fill(x, y, x + w, y + 1, 0xffc68753);
        g.fill(x, y + 1, x + 1, y + h, 0xff805438);
        g.drawString(font, food ? "Еда и напитки" : "Хольт", x + 11, y + 9, HONEY);
        if (!food) {
            g.drawString(font, "трактирщик", x + 17 + font.width("Хольт"), y + 9, MUTED);
            int top = y + 28;
            for (var line : font.split(title, w - 24)) {
                g.drawString(font, line, x + 12, top, PAPER);
                top += 10;
            }
        } else {
            g.drawString(font, "Первый бой следующего забега", x + 11, y + 21, MUTED);
            String note = menu.choice() == null ? "Один заказ на человека"
                    : menu.replaced() ? "Заказ изменён" : "Можно заменить один раз";
            g.drawString(font, note, x + 11, y + h - 18, menu.choice() == null ? MUTED : HONEY);
        }
    }

    private final class Row extends Button {
        private final Meal meal;
        private final ItemStack icon;

        Row(int left, int top, int width, int height, String name, Meal meal, Runnable action) {
            super(left, top, width, height, Component.literal(name), button -> action.run(), DEFAULT_NARRATION);
            this.meal = meal;
            icon = meal == null ? ItemStack.EMPTY : new ItemStack(switch (meal) {
                case STEW -> Items.MUSHROOM_STEW;
                case BREW -> Items.HONEY_BOTTLE;
                case PIE -> Items.PUMPKIN_PIE;
            });
        }

        @Override protected void renderWidget(GuiGraphics g, int mx, int my, float partial) {
            int l = getX(), t = getY();
            boolean current = meal != null && menu.choice() == meal;
            boolean hot = active && isHoveredOrFocused();
            g.fill(l, t, l + width, t + height, current ? 0xff384937 : hot ? 0xff61442e : 0xcc352820);
            if (hot || current) g.fill(l, t, l + 2, t + height, current ? 0xffabd69e : HONEY);
            if (meal == null) {
                g.drawCenteredString(font, getMessage(), l + width / 2, t + (height - 8) / 2, hot ? PAPER : HONEY);
                return;
            }
            g.renderItem(icon, l + 6, t + 6);
            g.drawString(font, getMessage(), l + 28, t + 4, active || current ? PAPER : MUTED);
            g.drawString(font, meal.description(), l + 28, t + 16, hot ? PAPER : MUTED);
            if (current) g.drawString(font, "Выбрано", l + width - 7 - font.width("Выбрано"), t + 4, 0xffb5e8a7);
        }
    }
}
