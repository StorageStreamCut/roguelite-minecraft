package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay.Choice;
import dev.lastcitadel.api.RunContext;
import java.util.*;
import java.util.function.BooleanSupplier;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import static dev.lastcitadel.api.Contract.id;
import static dev.lastcitadel.gameplay.Omens.*;

/** A previews and later revalidates the same deterministic deal. No mutation before the selected grant. */
final class Bargains {
    record Deal(Choice choice, BooleanSupplier grant) {}
    private final Omens event;
    private final ServerPlayer p;
    private final Fighter f;
    private final Build build;
    private final SplittableRandom random;

    private Bargains(Omens event, RunContext run, UUID player, Fighter fighter) {
        this.event = event;
        p = run.player(player).orElseThrow();
        f = fighter;
        build = f.build;
        random = event.draw(run.seed(),player);
    }

    static List<Deal> personal(Omens event,RunContext run,UUID player,Fighter fighter) {
        return new Bargains(event,run,player,fighter).deals();
    }

    private static String percent(double number) { return Math.round(number*100)+"%"; }

    private List<Deal> deals() {
        var list = new ArrayList<Deal>();
        switch (event) {
            case ALTAR -> {
                if (build.sacrificed || p.getMaxHealth() <= RULES.sacrifice()) break;
                var choice = event.option(event.accept,"Принести жертву",
                        "Потерять "+RULES.sacrifice()+" макс. HP. Урон до конца забега +"+percent(RULES.altarPower())+".",0);
                list.add(new Deal(choice,() -> {
                    build.sacrificed = true;
                    build.apply(p);
                    return true;
                }));
            }
            case CONTRACT, EXCHANGE -> {
                boolean contract = event==CONTRACT;
                if (contract && build.cursed) break;
                // The dagger is never a payment. Trading a ranger's bow always preserves slot II.
                int slot = f.hero==Hero.RANGER ? 0 : contract ? 1 : f.kit.selected();
                var item = slot==0 ? f.kit.primary() : f.kit.secondary();
                Gear previous = item==null ? null : Gear.of(item);
                var pool = Gear.shop(f.hero.key).stream().filter(g -> g.item()!=f.kit.primary() && g.item()!=f.kit.secondary()
                        && (previous==null || g.tier.compareTo(previous.tier)>=0)).toList();
                if (pool.isEmpty()) break;
                var reward = pool.get(random.nextInt(pool.size()));
                String action = previous==null ? "Получить" : "Заменить «"+previous.display.name()+"» на";
                String price = contract ? " Входящий урон до конца забега +"+percent(RULES.curse())+"." : "";
                var key = id(event.accept.getPath()+"_"+slot+"_"+reward.display.id().getPath());
                var choice = event.option(key,contract ? "Подписать контракт" : "Обменять оружие",
                        action+" редкое оружие «"+reward.display.name()+"». "+reward.display.description()+"."+price,0);
                list.add(new Deal(choice,() -> {
                    var next = slot==0 ? new Loadout(reward.item(),f.kit.secondary(),f.kit.shield(),0)
                            : new Loadout(f.kit.primary(),reward.item(),f.kit.shield(),1);
                    Heroes.replace(p,f,next);
                    if (contract) build.cursed = true;
                    return true;
                }));
            }
            case FORGE -> {
                var gear = Gear.of(f.kit.weapon());
                if (gear==null || build.tempered.contains(gear)) break;
                var key = id(event.accept.getPath()+"_"+gear.display.id().getPath());
                var choice = event.option(key,"Закалить · "+gear.display.name(),
                        "Урон прямых ударов и выстрелов этого оружия +"+percent(RULES.forgeDamage())+
                                ". Эффект пропадёт при замене предмета.",RULES.forgePrice());
                list.add(new Deal(choice,() -> build.tempered.add(gear)));
            }
            case MIRROR -> {
                int slot = random.nextInt(2);
                if (build.reflected.get(slot)) slot=1-slot;
                if (build.reflected.get(slot) || build.cooldown()<=.5) break;
                int index = slot;
                var choice = event.option(event.accept,"Принять отражение",
                        "Восстановление «"+(slot==0 ? f.hero.first : f.hero.second)+"» короче на "+
                                percent(RULES.reflection())+" со следующего применения. Предел сокращения 50%.",0);
                list.add(new Deal(choice,() -> {
                    build.reflected.set(index);
                    return true;
                }));
            }
            case FEAST -> {
                if (p.getHealth()>=p.getMaxHealth()) break;
                boolean poison = random.nextDouble()<RULES.poisonChance();
                var choice = event.option(event.accept,"Отведать похлёбку",
                        "Восстановить "+percent(RULES.heal())+" макс. HP. Риск отравления "+percent(RULES.poisonChance())+
                                ". При отравлении урон −"+percent(RULES.weakness())+" до конца забега, не суммируется.",0);
                list.add(new Deal(choice,() -> {
                    float hp = p.getHealth();
                    p.heal(p.getMaxHealth()*RULES.heal());
                    if (p.getHealth()<=hp) return false;
                    build.weakened |= poison;
                    return true;
                }));
            }
            case TEMPLE -> {
                var pool = new ArrayList<>(Arrays.stream(Talent.values()).filter(t -> build.canLearn(f.hero,t)).toList());
                while (!pool.isEmpty() && list.size()<3) {
                    var talent = pool.remove(random.nextInt(pool.size()));
                    list.add(new Deal(new Choice(talent.definition().display(),0,false),() -> {
                        if (!build.learn(f.hero,talent)) return false;
                        build.apply(p);
                        return true;
                    }));
                }
            }
            default -> throw new IllegalArgumentException("Expected a personal event");
        }
        return list;
    }
}
