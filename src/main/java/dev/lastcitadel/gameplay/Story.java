package dev.lastcitadel.gameplay;

import dev.lastcitadel.api.Gameplay;
import dev.lastcitadel.api.Gameplay.Choice;
import dev.lastcitadel.api.RunContext;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.minecraft.resources.ResourceLocation;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;
import static dev.lastcitadel.gameplay.Omens.*;

/** EVENT only. Personal decisions never spend another player's HP. A owns price checks and the wallet. */
final class Story implements Gameplay.EventHandler {
    private final Heroes heroes;
    private final Omens event;
    private final Set<UUID> answered = new HashSet<>();
    private final Map<UUID,Revenant> wave = new LinkedHashMap<>();
    private RunContext node;
    private List<Marker> gates;
    private int time, total, killed;
    private boolean fighting, ended;

    Story(Heroes heroes, Omens event) {
        this.heroes = heroes;
        this.event = event;
    }

    public void init(RunContext context) {
        if (ended || node!=null || !context.active()) return;
        node = context;
        var markers = node.rooms().stream().filter(room -> room.template().role()==Role.EVENT)
                .flatMap(room -> room.markers().stream()).toList();
        if (node.type()!=NodeType.EVENT || node.level().isEmpty() || markers.stream().noneMatch(m -> m.type()==MarkerType.EVENT)) {
            fail("Нет сцены события");
            return;
        }
        gates = markers.stream().filter(m -> m.type()==MarkerType.ENEMY).toList();
        if (event.group() && gates.isEmpty()) fail("Нет безопасных мест для испытания");
    }

    private boolean active() { return !ended && node!=null && node.active(); }

    private Choice challenge() {
        String text = event==TRIAL ? "Одолеть волну стражи. Группа получит "+RULES.trialCoins()+" монет." :
                "Сундук оживёт. Победа принесёт группе "+RULES.mimicCoins()+" монет.";
        return event.option(event.accept,event==TRIAL ? "Начать испытание" : "Открыть сундук",text,0);
    }

    private boolean eligible(UUID player) {
        return active() && !fighting && !answered.contains(player) && node.members().contains(player) && node.alive(player);
    }

    public List<Choice> choices(UUID player) {
        if (!eligible(player)) return List.of();
        if (event.group()) return List.of(challenge(),event.skip());
        var choices = new ArrayList<Choice>();
        var fighter = heroes.participant(node,player);
        if (fighter!=null) for (var deal : Bargains.personal(event,node,player,fighter)) choices.add(deal.choice());
        choices.add(event.skip());
        return List.copyOf(choices);
    }

    public boolean choose(UUID player, ResourceLocation key) {
        if (!eligible(player) || event.group() && !node.leaderId().equals(player)) return false;
        if (event.decline.equals(key)) {
            if (event.group()) finish();
            else answered.add(player);
            return true;
        }
        var fighter = heroes.participant(node,player);
        if (fighter==null) return false;
        if (event.group()) {
            if (!event.accept.equals(key)) return false;
            // Do not spawn or credit inside A's purchase callback. Begin on the next server tick.
            fighting = true;
            time = 0;
            return true;
        }
        for (var deal : Bargains.personal(event,node,player,fighter)) {
            if (!deal.choice().display().id().equals(key)) continue;
            if (!deal.grant().getAsBoolean()) return false;
            answered.add(player);
            return true;
        }
        return false;
    }

    private void begin() {
        int count = event==MIMIC ? 1 : Math.min(gates.size(),RULES.trialSize()+node.difficulty().ordinal());
        for (var gate : gates) {
            var kind = event==MIMIC ? Bestiary.Kind.MIMIC : switch (wave.size()) {
                case 0 -> Bestiary.Kind.EXECUTOR;
                case 1 -> Bestiary.Kind.ARCHER;
                case 2 -> Bestiary.Kind.PLAGUE;
                default -> Bestiary.Kind.MAGUS;
            };
            var mob = Revenant.spawn(node,Dungeon.feet(gate),kind,event==TRIAL && wave.isEmpty()
                    ? Bestiary.Affix.REPULSE : Bestiary.Affix.NONE);
            if (mob!=null) wave.put(mob.getUUID(),mob);
            if (wave.size()==count) break;
        }
        if (wave.isEmpty()) { fail("Входы испытания заблокированы"); return; }
        total = wave.size();
        heroes.beginEventBattle(node);
    }

    public void tick() {
        if (!active()) return;
        time++;
        if (node.members().stream().noneMatch(node::alive)) { fail("Группа погибла"); return; }
        if (!fighting) {
            if (time>=RULES.decisionTicks() || !event.group() && node.members().stream().filter(node::alive).allMatch(answered::contains))
                finish();
            return;
        }
        if (time>RULES.fightTicks()) { fail("Истекло время испытания"); return; }
        if (total==0) begin();
        if (!active()) return;
        heroes.tick(node);
        for (var mob : List.copyOf(wave.values())) {
            if (!active()) return;
            if (!mob.present()) { fail("Участник испытания исчез"); return; }
            mob.ai.tick();
        }
        if (active() && wave.isEmpty() && killed==total) {
            var key = node.runId()+"/"+node.nodeId()+"/"+event.key();
            var source = UUID.nameUUIDFromBytes(key.getBytes(StandardCharsets.UTF_8));
            if (node.wallet().credit(source,event==TRIAL ? RULES.trialCoins() : RULES.mimicCoins())) finish();
            else fail("Не удалось начислить награду за испытание");
        }
    }

    public void onDeath(UUID entity,UUID killer) {
        if (!active() || !fighting || !node.owns(entity) || wave.remove(entity)==null) return;
        killed++;
        heroes.kill(node,entity,killer);
    }

    public ObjectiveSnapshot snapshot() {
        if (node==null) return ObjectiveSnapshot.IDLE;
        int goal = fighting ? total : event.group() ? 1 : (int)node.members().stream()
                .filter(p -> answered.contains(p) || node.alive(p)).count();
        int progress = fighting ? killed : answered.size();
        return new ObjectiveSnapshot(event.key(),event.title(),progress,goal,
                Math.max(0,(fighting ? RULES.fightTicks() : RULES.decisionTicks())-time),0,0);
    }

    private void fail(String reason) { ended = true; node.fail(reason); }
    private void finish() { ended = true; node.complete(); }

    public void expired() {
        if (!active()) return;
        if (fighting) fail("Истекло время испытания");
        else finish();
    }

    public void cleanup() {
        ended = true;
        wave.values().forEach(Revenant::discard);
        wave.clear();
        if (node!=null && fighting) heroes.leave(node);
        node = null;
    }
}
