package dev.lastcitadel.client.classselect;

import dev.lastcitadel.api.ClientBridge;
import dev.lastcitadel.gameplay.Hero;
import dev.lastcitadel.client.combat.CombatHud;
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

    private final class CitadelButton extends Button {
        private final Hero hero;
        private final boolean primary;

        CitadelButton(int x,int y,int w,int h,String label,Hero hero,boolean primary,OnPress handler) {
            super(x,y,w,h,Component.literal(label),handler,DEFAULT_NARRATION);
            this.hero = hero;
            this.primary = primary;
        }

        @Override protected void renderWidget(GuiGraphics g,int mx,int my,float partial) {
            int x=getX(), y=getY(), w=getWidth(), h=getHeight();
            boolean selected=hero != null && hero==preview;
            boolean focus=active && isHoveredOrFocused();
            int accent=hero == null ? GOLD : CombatHud.tint(hero);
            int edge=focus ? 0xfffffae7 : selected || primary && active ? accent : 0xff514360;
            int panel=selected ? 0xff3f324b : focus ? 0xff383048 : primary && active ? 0xff503846 : 0xff241e34;
            g.fill(x,y,x+w,y+h,edge);
            g.fillGradient(x+1,y+1,x+w-1,y+h-1,panel,0xff161324);
            if (hero!=null) {
                int cx=x+w/2;
                g.fill(x+1,y+1,x+w-1,y+3,active ? accent : 0xff554b5e);
                g.blit(id("textures/gui/"+hero.key.getPath()+".png"),cx-16,y+7,32,32,0,0,32,32,32,32);
                if (selected) {
                    g.fill(cx-3,y+h-3,cx+3,y+h,accent);
                    g.fill(cx-1,y+h-4,cx+1,y+h+1,accent);
                }
            }
            int ink = !active ? 0xff9487a6 : selected || primary ? accent : TEXT;
            g.drawCenteredString(font,getMessage(),x+w/2,y+(hero==null ? (h-8)/2 : h-16),ink);
        }
    }

    @Override protected void init() {
        span = Math.min(484, width - 16) / 4 * 4;
        step = span / 4;
        left = (width - span) / 2;
        top = (height - 224) / 2;
        for (Hero h : Hero.values()) {
            var button = new CitadelButton(left + step*h.ordinal()+3,top+23,step-6,58,h.title,h,false,
                    b -> { preview=h; updateButtons(); });
            cards.put(h,button);
            addRenderableWidget(button);
        }
        confirm = addRenderableWidget(new CitadelButton(width/2-106,top+198,120,20,"Подтвердить",null,true,button -> {
            if (sent || !enabled(preview)) return;
            sent = true;
            updateButtons();
            ClientBridge.send(Verb.SELECT_CLASS,NONE,preview.key,0);
        }));
        addRenderableWidget(new CitadelButton(width/2+20,top+198,86,20,"Назад",null,false,b -> onClose()));
        updateButtons();
    }

    private void skill(GuiGraphics g,int slot,String name,String description) {
        int y=top+115+slot*21;
        int x=left+8;
        var key=CombatHud.abilityKey(slot);
        String time=(preview.baseCooldown(slot)+19)/20+" с";
        g.fill(x-2,y,left+span-6,y+19,0xff231e36);
        g.blit(id("textures/gui/"+preview.key.getPath()+"_"+(slot+1)+".png"),x,y+1,0,0,16,16,16,16);
        String title=font.plainSubstrByWidth(key,30)+"  "+name;
        int end=left+span-11-font.width(time);
        g.drawString(font,font.plainSubstrByWidth(title,end-x-24),x+21,y+1,GOLD);
        g.drawString(font,time,end,y+5,0xff8adbd1);
        g.drawString(font,font.plainSubstrByWidth(description,end-x-24),x+21,y+10,TEXT);
    }

    @Override public void render(GuiGraphics g, int x, int y, float delta) {
        renderBackground(g,x,y,delta);
        int right=left+span;
        g.fill(left-2,top-2,right+2,top+226,0xffa77d50);
        g.fillGradient(left-1,top-1,right+1,top+225,0xff201931,0xff100f1e);
        g.fill(left+9,top+12,width/2-56,top+13,0xff71516a);
        g.fill(width/2+56,top+12,right-9,top+13,0xff71516a);
        g.drawCenteredString(font,title,width/2,top+8,GOLD);
        line(g,preview.title+"  ·  "+preview.gear,89,CombatHud.tint(preview));
        line(g,style(preview),101,0xffc7b9dd);
        skill(g,0,preview.first,preview.attack);
        skill(g,1,preview.second,preview.support);
        line(g,preview.passive+"  ·  "+preview.trait,161,0xff93dfcc);
        String status = sent ? "Ожидаем ответ…" : !enabled(preview) ? "Класс недоступен" : switch (view.result()) {
            case STALE -> "Состав группы изменился. Подтвердите ещё раз.";
            case OK -> view.message().isBlank() ? "Класс сохраняется до конца забега" : view.message();
            default -> view.message().isBlank() ? "Выбор отклонён. Повторите попытку." : view.message();
        };
        line(g,status,180,view.result()==Result.OK ? 0xffb7accc : 0xfff2af83);
        for (var widget : renderables) widget.render(g,x,y,delta);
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
