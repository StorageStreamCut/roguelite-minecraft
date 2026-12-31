package dev.lastcitadel.gameplay;

import com.mojang.authlib.GameProfile;
import dev.lastcitadel.api.*;
import dev.lastcitadel.core.Rules;
import dev.lastcitadel.core.instance.Plans;
import dev.lastcitadel.core.run.Platform;
import dev.lastcitadel.core.run.RunEngine;
import java.io.IOException;
import java.util.*;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.neoforged.neoforge.common.util.FakePlayer;
import net.neoforged.neoforge.gametest.GameTestHolder;
import net.neoforged.neoforge.gametest.PrefixGameTestTemplate;
import static dev.lastcitadel.api.Contract.*;
import static dev.lastcitadel.api.WorldContentManifest.*;

/**
 * Joint dev-only probe. Uses A's engine, economy and plans, B's live content and a real ServerLevel.
 * Only the platform, persistence and input are simulated. No live players or shared server bridges.
 */
@GameTestHolder(MOD_ID)
@PrefixGameTestTemplate(false)
public final class RouteProbe {
    @GameTest(template = "kingdom/throne")
    public static void oneWarrior(GameTestHelper helper) { play(helper,1); }

    @GameTest(template = "kingdom/throne")
    public static void merchantRevival(GameTestHelper helper) { play(helper,2); }

    @GameTest(template = "kingdom/throne")
    public static void carrierRevival(GameTestHelper helper) { play(helper,3); }

    @GameTest(template = "kingdom/throne")
    public static void fourWarriors(GameTestHelper helper) { play(helper,4); }

    @GameTest(template = "kingdom/throne")
    public static void lastSurvivor(GameTestHelper h) throws IOException {
        var host = new Host(h);
        try { host.rescueParty(); }
        finally { host.engine.stop(); }
        h.succeed();
    }

    @GameTest(template = "kingdom/throne", timeoutTicks = 400)
    public static void chests(GameTestHelper h) throws IOException {
        for (var kind : List.of(NodeType.CHEST_BRONZE, NodeType.CHEST_SILVER, NodeType.CHEST_GOLD, NodeType.MINIBOSS)) {
            var host = new Host(h,kind);
            try { host.chest(kind); }
            finally { host.engine.stop(); }
        }
        h.succeed();
    }

    @GameTest(template="kingdom/throne", timeoutTicks=500)
    public static void omens(GameTestHelper h) throws IOException {
        var seen = EnumSet.noneOf(Omens.class);
        long from = 0;
        while (seen.size()<Omens.values().length && from<1000) {
            var host = new Host(h,NodeType.EVENT,from);
            from = host.seed+1;
            try { host.story(seen); }
            finally { host.engine.stop(); }
        }
        h.assertTrue(seen.equals(EnumSet.allOf(Omens.class)),"Missed event " + seen);
        h.succeed();
    }

    private static void play(GameTestHelper helper,int count) {
        try {
            var host = new Host(helper);
            try { host.play(count); }
            finally { host.engine.stop(); }
            helper.succeed();
        } catch (IOException e) {
            throw new IllegalStateException(e);
        }
    }

    private static final class Host implements Platform, ProfileStore {
        final GameTestHelper helper;
        final Rules rules;
        final Map<UUID,ServerPlayer> players = new LinkedHashMap<>();
        final Map<UUID,View> views = new HashMap<>();
        final Map<UUID,Profile> profiles = new HashMap<>();
        final Set<UUID> home = new HashSet<>();
        final RunEngine engine;
        UUID leader;
        Stage stage;
        int releases;

        long seed = 539;
        Host(GameTestHelper helper) throws IOException { this(helper,null); }
        Host(GameTestHelper helper, NodeType wanted) throws IOException { this(helper,wanted,0); }
        Host(GameTestHelper helper, NodeType wanted, long from) throws IOException {
            this.helper = helper;
            rules = Rules.load(helper.getLevel().getServer().getResourceManager());
            if (wanted != null) {
                for (seed = from; seed < 1000; seed++) {
                    var route = dev.lastcitadel.core.route.RouteGraph.generate(seed,rules);
                    if (route.node(0).edges().stream().anyMatch(i -> route.node(i).kind() == wanted)) break;
                }
                helper.assertTrue(seed < 1000, "No route to " + wanted);
                System.out.println("B probe " + wanted + " seed " + seed);
            }
            engine = new RunEngine(this,rules,this,new KingdomGameplay(),wanted == null);
        }

        public Optional<ServerLevel> level() { return Optional.of(helper.getLevel()); }
        public Optional<ServerPlayer> player(UUID id) { return Optional.ofNullable(players.get(id)); }
        public void publish(UUID id,View v) { views.put(id,v); }
        public boolean enter(UUID id) { return home.add(id); }
        public void lobby(UUID id) { home.add(id); }
        public void exit(UUID id) { home.remove(id); }
        public void spectator(UUID id) {}
        public boolean nearLobby(UUID id, MarkerType marker) { return home.contains(id); }
        public long nextSeed() { return seed; }
        public Profile read(UUID id) { return profiles.getOrDefault(id, Profile.NEW); }
        public void write(UUID id, Profile profile) { profiles.put(id,profile); }
        public Optional<Arena> reserve(UUID run, int node, long seed, NodeType kind, WorldContentManifest world) {
            var plan = Plans.dungeon(world, new Point(0,80,0), kind, seed, rules, true);
            helper.assertTrue(plan.rooms().size() == (kind.combat() ? 3 : 1), "M1 room count");
            stage = new Stage(plan,kind);
            return Optional.of(stage);
        }

        final class Stage implements Arena {
            final Set<UUID> bound = new LinkedHashSet<>();
            final List<PlacedRoom> rooms = new ArrayList<>();
            boolean portals;
            Stage(Plans.Plan plan, NodeType kind) {
                // Project markers onto one test floor, keeping roles and marker types from the real plan.
                for (var room : plan.rooms()) {
                    int x = 4 + 5 * rooms.size();
                    var points = new ArrayList<Marker>();
                    int enemyX = 5, soulZ = 3;
                    for (var m : room.markers()) {
                        int z = switch (m.type()) {
                            case SOUL -> soulZ += 2;
                            case OBJECTIVE -> switch (m.tag()) { case "west" -> 7; case "east" -> 13; default -> 8; };
                            default -> 10;
                        };
                        int px = kind==NodeType.EVENT && m.type()==MarkerType.ENEMY ? enemyX+=2 : x;
                        var p = helper.absolutePos(new BlockPos(px, 2, z));
                        points.add(new Marker(m.type(),new Point(p.getX(),p.getY(),p.getZ()),m.tag()));
                    }
                    rooms.add(new PlacedRoom(room.template(),room.min(),room.rotation(),points));
                }
            }
            public Status status() { return Status.READY; }
            public List<PlacedRoom> rooms() { return List.copyOf(rooms); }
            public boolean move(UUID member, Life life) {
                home.remove(member);
                var p = helper.absolutePos(new BlockPos(2,2,9));
                players.get(member).moveTo(p.getX()+.5,p.getY(),p.getZ()+.5,0,0);
                return true;
            }
            public boolean near(UUID member, MarkerType marker) { return marker!=MarkerType.PORTAL || portals; }
            public boolean bind(Entity e) { return bound.add(e.getUUID()); }
            public boolean owns(UUID id) { return bound.contains(id); }
            public boolean present(UUID id) { return helper.getLevel().getEntity(id) != null; }
            public void portals(Set<UUID> members) { portals = true; }
            public void closePortals() { portals = false; }
            public void release() {
                for (var id : bound) if (present(id)) helper.getLevel().getEntity(id).discard();
                releases++;
            }
        }

        void request(UUID id, Verb action, UUID target, ResourceLocation key, int index) {
            var intent = views.get(id).intent(action,target,key,index);
            var result = engine.request(id,intent);
            helper.assertTrue(result == Result.OK, action + " failed: " + result);
        }
        void station(UUID actor, MarkerType type, Panel expected) {
            var marker = Kingdom.manifest().lobby().markers().stream()
                    .filter(m -> m.type() == type).findFirst().orElseThrow();
            engine.interact(actor, NONE, 0, marker);
            var menu = views.get(actor);
            helper.assertTrue(menu.result() == Result.OK && menu.panel() == expected,
                    type + " opened " + menu.panel() + " with " + menu.result());
        }

        void checkOption(UUID actor, ResourceLocation key, boolean enabled) {
            var menu = views.get(actor);
            helper.assertTrue(menu.options().stream().anyMatch(o -> o.id().equals(key) && o.enabled() == enabled),
                    menu.panel() + " missing " + key + " enabled=" + enabled);
        }

        void action(Verb verb, int value) { request(leader,verb,NONE,EMPTY,value); }
        View view() { return views.get(leader); }

        void next(NodeType expected) {
            helper.assertTrue(view().run().phase() == Phase.ROUTE_SELECTION, "Portal unavailable "+view().run());
            action(Verb.OPEN,Panel.ROUTE.ordinal());
            var target = view().run().route().stream().filter(RouteNode::available).filter(n -> n.type() == expected).findFirst().orElseThrow();
            helper.assertTrue(target.type() == expected, "Wrong route");
            action(Verb.SELECT_NODE,target.id());
            engine.tick();
            helper.assertTrue(view().run().phase() == Phase.ACTIVE_NODE, "Next node unavailable");
        }
        void defeat(UUID enemy) {
            var stageView = view().run();
            helper.assertTrue(stage.present(enemy),"Enemy not in server level");
            engine.death(stageView.runId(),stageView.current(),enemy,leader);
            engine.death(stageView.runId(),stageView.current(),enemy,leader);
            helper.getLevel().getEntity(enemy).discard();
        }

        void story(Set<Omens> seen) {
            start(2,true);
            List.copyOf(stage.bound).forEach(this::defeat);
            engine.tick();
            int coins = view().run().wallet();
            next(NodeType.EVENT);
            var event = Arrays.stream(Omens.values()).filter(e -> e.key().equals(view().run().objective().id()))
                    .findFirst().orElseThrow();
            if (!seen.add(event)) return;
            System.out.println("B NODE " + event + " seed " + seed);
            var ally = new ArrayList<>(players.keySet()).getLast();
            if (event==Omens.FEAST) players.get(leader).setHealth(4);
            action(Verb.OPEN,Panel.EVENT.ordinal());
            request(ally,Verb.OPEN,NONE,EMPTY,Panel.EVENT.ordinal());
            helper.assertTrue(view().panel()==Panel.EVENT && views.get(ally).panel()==Panel.EVENT,
                    "Both players must see the decision " + event);
            var choice = view().options().stream().filter(o -> !o.id().equals(event.decline)).findFirst().orElseThrow();
            helper.assertTrue(choice.enabled() && choice.price()==(event==Omens.FORGE?Omens.RULES.forgePrice():0),
                    "Server choice " + event);
            if (event.group()) {
                helper.assertTrue(engine.request(ally,views.get(ally).intent(Verb.EVENT,NONE,choice.id(),0))
                        ==Result.FORBIDDEN,"Nonleader decision");
            }
            var intent = view().intent(Verb.EVENT,NONE,choice.id(),0);
            helper.assertTrue(engine.request(leader,intent)==Result.OK,"Rejected choice "+event);
            helper.assertTrue(view().panel()==Panel.NONE && view().options().isEmpty(),
                    "Decision left a stale menu " + event);
            var pending = views.get(ally);
            helper.assertTrue(event.group() ? pending.panel()==Panel.NONE && pending.options().isEmpty()
                    : pending.panel()==Panel.EVENT && pending.options().stream().anyMatch(o -> o.id().equals(event.decline)),
                    "Wrong menu for ally after decision " + event);
            helper.assertTrue(engine.request(leader,intent)!=Result.OK,"Replay "+event);
            coins-=choice.price();
            helper.assertTrue(view().run().wallet()==coins,"Incorrect charge "+event);
            if (!event.group()) {
                if (event==Omens.FORGE) {
                    var other = views.get(ally).options().stream().filter(o->o.price()>0).findFirst().orElseThrow();
                    helper.assertTrue(!other.enabled() && engine.request(ally,views.get(ally).intent(Verb.EVENT,NONE,
                            other.id(),0))==Result.NO_FUNDS,"Overspending");
                }
                request(ally,Verb.EVENT,NONE,event.decline,0);
            } else {
                helper.assertTrue(view().panel()==Panel.NONE && views.get(ally).panel()==Panel.NONE,
                        "Replay reopened the menu " + event);
                engine.tick();
                helper.assertTrue(stage.bound.size()==(event==Omens.TRIAL?Omens.RULES.trialSize():1),"Wave size");
                action(Verb.ABILITY,1);
                request(ally,Verb.ABILITY,NONE,EMPTY,1);
                List.copyOf(stage.bound).forEach(this::defeat);
                coins+= event==Omens.TRIAL ? Omens.RULES.trialCoins() : Omens.RULES.mimicCoins();
            }
            engine.tick();
            helper.assertTrue(view().run().phase()==Phase.ROUTE_SELECTION && view().run().wallet()==coins,
                    "Event settlement "+event+" "+view().run());
        }

        void chest(NodeType kind) {
            start(4, true);
            List.copyOf(stage.bound).forEach(this::defeat);
            engine.tick();
            int balance = view().run().wallet();
            next(kind);
            if (kind == NodeType.MINIBOSS) {
                helper.assertTrue(stage.bound.size()==1 && helper.getLevel().getEntity(stage.bound.iterator().next())
                        instanceof Revenant r && r.kind()==Bestiary.Kind.KNIGHT,"No Black Guard");
                defeat(stage.bound.iterator().next());
            } else {
                var chest = stage.rooms.stream().flatMap(r -> r.markers().stream())
                        .filter(m -> m.type()==MarkerType.CHEST).findFirst().orElseThrow();
                helper.assertTrue(view().run().wallet()==balance,"Early chest payment");
                engine.interact(leader,view().run().runId(),view().run().current(),chest);
                engine.interact(leader,view().run().runId(),view().run().current(),chest);
            }
            engine.tick();
            int amount = switch (kind) {
                case MINIBOSS -> 0;
                case CHEST_BRONZE -> Balance.ECONOMY.bronze();
                case CHEST_SILVER -> Balance.ECONOMY.silver();
                case CHEST_GOLD -> Balance.ECONOMY.gold();
                default -> throw new AssertionError();
            };
            helper.assertTrue(view().run().wallet() == balance + amount, "Chest credit once");
            int index = 0;
            for (var id : players.keySet()) {
                var role = Hero.values()[index++];
                var v = views.get(id);
                helper.assertTrue(v.panel() == Panel.REWARD && v.options().size() == 3, "Reward count");
                var keys = new HashSet<ResourceLocation>();
                for (var option : v.options()) {
                    helper.assertTrue(keys.add(option.id()), "Duplicate choice");
                    Gear gear = Gear.find(option.id());
                    var talent = Talent.find(option.id());
                    helper.assertTrue(gear != null ? gear.hero == role : talent.matches(role), "Foreign class");
                    if (kind == NodeType.MINIBOSS)
                        helper.assertTrue((gear != null ? gear.tier : talent.reward().tier()) == Gameplay.Tier.RARE,
                                "Not rare " + option.id());
                    if (gear != null && gear.tier == Gameplay.Tier.UNIQUE)
                        helper.assertTrue(kind == NodeType.CHEST_GOLD && read(id).relics().contains(option.id()), "Locked relic");
                }
                var choice = v.options().getFirst().id();
                var intent = v.intent(Verb.REWARD,NONE,choice,0);
                helper.assertTrue(engine.request(id,intent) == Result.OK, "Grant in NODE_CLEARED " + choice);
                helper.assertTrue(engine.request(id,intent) != Result.OK, "Duplicate reward");
            }
            engine.tick();
            helper.assertTrue(view().run().phase() == Phase.ROUTE_SELECTION && view().run().wallet() == balance + amount,
                    "No portals or double credit");
        }

        void start(int count, boolean mixed) {
            for (int i=0;i<count;i++) {
                UUID member = mixed ? new UUID(72,i+1) : UUID.randomUUID();
                var name="Tester"+i;
                players.put(member,new FakePlayer(helper.getLevel(),new GameProfile(member,name)));
                engine.connect(member,name);
                engine.request(member,Intent.sync());
                request(member,Verb.ENTER,NONE,EMPTY,0);
                if (leader == null) leader = member;
                else {
                    request(leader,Verb.INVITE,member,EMPTY,0);
                    request(member,Verb.JOIN,leader,EMPTY,0);
                }
            }
            int index = 0;
            for (var id : players.keySet()) {
                Hero hero = mixed ? Hero.values()[index++] : Hero.WARRIOR;
                if (mixed && index % 2 == 0) profiles.put(id,new Profile(Set.of(Gear.relics().get(hero.key).display().id()),
                        Set.of(),Set.of(),EMPTY));
                if (!mixed) {
                    var goal = id.equals(leader) ? "no_deaths" : "no_merchants";
                    station(id, MarkerType.BARRACKS, Panel.CLASS);
                    station(id, MarkerType.ARMORY, Panel.ARMORY);
                    station(id, MarkerType.TRAINING, Panel.TRAINING);
                    station(id, MarkerType.TAVERN, Panel.TAVERN);
                    station(id, MarkerType.RELICS, Panel.RELICS);
                    station(id, MarkerType.PORTAL, Panel.PORTAL);
                    station(id, MarkerType.CHALLENGES, Panel.CHALLENGES);
                    checkOption(id, id(goal), true);
                    request(id,Verb.CHALLENGE,NONE,id(goal),0);
                    checkOption(id, id(goal), false);
                }
                request(id,Verb.SELECT_CLASS,NONE,hero.key,0);
                request(id,Verb.READY,NONE,EMPTY,1);
            }
            action(Verb.START,0);
            engine.tick();
            helper.assertTrue(view().run().phase() == Phase.ACTIVE_NODE,"Failed start");
        }
        void rescueParty() {
            start(4,true);
            var souls = players.keySet().stream().filter(id -> !id.equals(leader)).toList();
            var kits = new HashMap<UUID,net.minecraft.world.item.Item>();
            for (var id : souls) {
                kits.put(id,players.get(id).getMainHandItem().getItem());
                helper.assertTrue(engine.lethal(id),"Soul not pending");
                players.get(id).getInventory().clearContent();
            }
            List.copyOf(stage.bound).forEach(this::defeat);
            engine.tick();
            next(NodeType.MERCHANT);
            action(Verb.OPEN,Panel.SHOP.ordinal());
            request(leader,Verb.EVENT,NONE,Market.LEAVE,0);
            engine.tick();
            next(NodeType.FINAL_BOSS);
            engine.tick();
            var carriers = stage.bound.stream().filter(id -> helper.getLevel().getEntity(id).isCurrentlyGlowing()).toList();
            helper.assertTrue(carriers.size()==3,"Missing simultaneous carriers: "+carriers.size());
            int expected = 0;
            for (var carrier : carriers) {
                defeat(carrier);
                long restored = souls.stream().filter(id -> engine.current(leader).orElseThrow().alive(id)).count();
                helper.assertTrue(restored==++expected,"Duplicate or missing resurrection");
            }
            for (var id : souls) {
                var player = players.get(id);
                helper.assertTrue(player.getMainHandItem().is(kits.get(id))
                        && player.getHealth()==player.getMaxHealth()*rules.reviveFraction(),"Wrong owner or health");
            }
            engine.tick();
            helper.assertTrue(stage.bound.size()==4 && view().run().wallet()==2*Balance.ECONOMY.killCredit(),
                    "Duplicate spawn or credit");
            defeat(stage.bound.iterator().next());
            engine.tick();
            helper.assertTrue(view().result()==Result.VICTORY && releases==3 && home.size()==4,"Incomplete return");
        }

        void play(int count) {
            start(count, false);
            for (var member : players.keySet()) {
                request(member,Verb.ABILITY,NONE,EMPTY,1);
                helper.assertTrue(views.get(member).party().players().stream().filter(m -> m.id().equals(member))
                        .findFirst().orElseThrow().combat().secondCooldown() > 0,"No shield cooldown");
            }
            var enemies = List.copyOf(stage.bound);
            helper.assertTrue(enemies.size() >= 2,"Missing enemy");
            var fallen = new ArrayList<>(players.keySet()).getLast();
            if (count == 2 || count == 3) {
                helper.assertTrue(engine.lethal(fallen),"Lethal failed");
                players.get(fallen).getInventory().clearContent();
            }
            enemies.forEach(this::defeat);
            engine.tick();
            int coins = enemies.size()*Balance.ECONOMY.killCredit();
            helper.assertTrue(view().run().wallet()==coins,"Credit count");
            next(NodeType.MERCHANT);
            action(Verb.OPEN,Panel.SHOP.ordinal());
            if (count == 2) {
                request(leader,Verb.REVIVE,fallen,id("revive"),0);
                helper.assertTrue(view().run().wallet()==coins-rules.revivePrice(),"Revival price");
                helper.assertTrue(players.get(fallen).getOffhandItem().is(Armory.SHIELD.get()),"Paid revive kit");
                helper.assertTrue(engine.request(leader,view().intent(Verb.REVIVE,fallen,id("revive"),0))
                        !=Result.OK && view().run().wallet()==coins-rules.revivePrice(),"Repeat paid revival");
            } else {
                var offer = view().options().stream().filter(o -> o.id().equals(id("battle_axe"))).findFirst().orElseThrow();
                request(leader,Verb.BUY,NONE,offer.id(),0);
                helper.assertTrue(view().run().wallet() == coins-offer.price(),"Wallet mismatch");
                helper.assertTrue(players.get(leader).getMainHandItem().is(Armory.AXE.get()),"No axe");
            }
            request(leader,Verb.EVENT,NONE,Market.LEAVE,0);
            engine.tick();
            next(NodeType.FINAL_BOSS);
            helper.assertTrue(view().run().objective().bossPhase()==1,"King missing");
            if (count == 3) {
                engine.tick();
                helper.assertTrue(stage.bound.size()==2,"Expected king and one carrier");
                var carrier = new ArrayList<>(stage.bound).getLast();
                helper.assertTrue(helper.getLevel().getEntity(carrier).isCurrentlyGlowing(),"Carrier aura");
                defeat(carrier);
                var p = players.get(fallen);
                helper.assertTrue(p.getMainHandItem().is(Armory.SWORD.get())
                        && p.getHealth()==p.getMaxHealth()*rules.reviveFraction(),"Carrier restore");
                helper.assertTrue(engine.current(fallen).orElseThrow().alive(fallen),"Still dead");
                engine.tick();
                helper.assertTrue(stage.bound.size()==2,"Second carrier after revive");
            }
            defeat(stage.bound.stream().findFirst().orElseThrow());
            engine.tick();
            helper.assertTrue(view().result()==Result.VICTORY && view().panel()==Panel.RESULT,"Missing victory");
            helper.assertTrue(releases==3 && home.size()==count,"Incomplete cleanup");
            helper.assertTrue(profiles.size()==count && read(leader).relics().size()==1,"Wrong unlock count");
            for (var id : players.keySet()) {
                helper.assertTrue(read(id).relics().equals(read(leader).relics()),"Different unlock");
                helper.assertTrue(engine.current(id).isEmpty(),"Active after return");
                // The short route always visits the merchant. Any death breaks the whole party's vow.
                var earned = (count==1 || count==4) && id.equals(leader);
                helper.assertTrue(read(id).challenges().equals(earned ? Set.of(id("no_deaths")) : Set.of()),
                        "Wrong challenge " + read(id).challenges());
                helper.assertTrue(read(id).cosmetics().equals(earned ? Set.of(Regalia.DAWN.id()) : Set.of()),
                        "Wrong cosmetic " + read(id).cosmetics());
                helper.assertTrue(read(id).worn().equals(EMPTY),"Cosmetic auto-equipped");
                station(id, MarkerType.TAILOR, Panel.TAILOR);
                checkOption(id, EMPTY, false);
                var crown = Regalia.DAWN.id();
                if (earned) {
                    checkOption(id, crown, true);
                    var original = read(id);
                    request(id, Verb.COSMETIC, NONE, crown, 0);
                    helper.assertTrue(Regalia.selection(read(id)).equals(crown), "Crown not worn");
                    station(id, MarkerType.TAILOR, Panel.TAILOR);
                    checkOption(id, crown, false);
                    checkOption(id, EMPTY, true);
                    request(id, Verb.COSMETIC, NONE, EMPTY, 0);
                    helper.assertTrue(read(id).equals(original), "Removal changed unlocks");
                    checkOption(id, crown, true);
                } else {
                    var menu = views.get(id);
                    helper.assertTrue(menu.options().stream().noneMatch(o -> o.id().equals(crown)), "Locked crown listed");
                    var denied = engine.request(id, menu.intent(Verb.COSMETIC, NONE, crown, 0));
                    helper.assertTrue(denied == Result.FORBIDDEN && read(id).worn().equals(EMPTY), "Locked crown worn");
                }
            }
        }
    }
}
