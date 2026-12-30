"""Last Citadel • original architecture. Run from the repository root with nbtlib 2.0.4.

The floor is y=0. Work in signed coordinates around the nave. The same transform
exports the structure and v1 marker manifest. No inventories or embedded entities.
"""
import gzip
import json
from io import BytesIO
from pathlib import Path
from nbtlib import Compound, File, List, Int, String

DATA = Path("src/main/resources/data/lastcitadel")
STRUCTURES = DATA / "structure/kingdom"
AIR, STONE, TILE = "air", "deepslate_bricks", "deepslate_tiles"
PILLAR, CAP, GOLD = "polished_basalt", "chiseled_tuff_bricks", "gilded_blackstone"
WARM, COOL = "ochre_froglight", "sea_lantern"
OAK, BEAM = "dark_oak_planks", "stripped_spruce_log"
RUBY, AZURE, JADE = "red_nether_bricks", "blue_terracotta", "oxidized_copper"
METALS = dict(bronze="cut_copper", silver="iron_block", gold="gold_block")

# role, name, half-width, half-depth, height, accent, sockets.
# The terminal and starting rooms have one open end. No door opens into the void.
ROOMS = [
    ("LOBBY", "court", 20, 20, 13, AZURE, ""),
    ("START", "gate", 7, 7, 10, RUBY, "E"),
    ("START", "vestry", 8, 6, 9, AZURE, "E"),
    ("BATTLE", "hall", 8, 7, 10, RUBY, "WE"),
    ("BATTLE", "cistern", 10, 7, 9, JADE, "WE"),
    ("BATTLE", "prison", 9, 8, 9, "polished_tuff", "WE"),
    ("BATTLE", "barracks", 10, 8, 10, RUBY, "WE"),
    ("BATTLE", "street", 10, 9, 12, "packed_mud", "WE"),
    ("BATTLE", "chapel", 9, 8, 13, AZURE, "WE"),
    ("CONNECTOR", "bridge", 7, 4, 9, JADE, "WE"),
    ("CONNECTOR", "elbow", 10, 9, 9, RUBY, "WN"),
    ("CONNECTOR", "cloister", 10, 9, 10, AZURE, "WS"),
    ("OBJECTIVE", "altar", 9, 9, 12, RUBY, "W"),
    ("OBJECTIVE", "choir", 10, 8, 13, AZURE, "W"),
    ("OBJECTIVE", "crypt", 9, 8, 9, "polished_blackstone", "W"),
    ("OBJECTIVE", "seal", 9, 9, 11, JADE, "W"),
    ("MERCHANT", "market", 8, 6, 10, RUBY, ""),
    ("MERCHANT", "caravan", 7, 7, 9, JADE, ""),
    ("REST", "hearth", 7, 6, 9, "terracotta", ""),
    ("REST", "spring", 7, 7, 10, JADE, ""),
    ("CHEST", "bronze", 6, 6, 8, METALS["bronze"], ""),
    ("CHEST", "silver", 7, 6, 9, METALS["silver"], ""),
    ("CHEST", "gold", 8, 7, 11, METALS["gold"], ""),
    ("EVENT", "tribunal", 9, 8, 10, RUBY, ""),
    ("EVENT", "archive", 8, 8, 11, AZURE, ""),
    ("EVENT", "eclipse", 9, 9, 12, "purple_terracotta", ""),
    ("MINIBOSS", "lists", 10, 9, 11, RUBY, "W"),
    ("MINIBOSS", "rampart", 10, 10, 12, AZURE, "W"),
    ("FINAL_BOSS", "throne", 10, 10, 13, "purple_terracotta", "W"),
    ("FINAL_BOSS", "coronation", 12, 11, 14, RUBY, "W"),
]


class Room:
    def __init__(self, role, name, a, b, height, accent, sockets):
        self.role, self.name, self.a, self.b = role, name, a, b
        self.top, self.accent, self.sockets = height-1, accent, sockets
        self.blocks, self.markers, self.doors = {}, [], []
        self.light = COOL if accent in (JADE, AZURE) else WARM
        self.glass = ("cyan" if accent == JADE else "blue" if accent == AZURE else
                      "magenta" if accent == "purple_terracotta" else "orange") + "_stained_glass"

    def point(self, x, y, z):
        return dict(x=x+self.a, y=y, z=z+self.b)

    def put(self, x, y, z, block):
        assert abs(x) <= self.a and 0 <= y <= self.top and abs(z) <= self.b, (self.name,x,y,z)
        self.blocks[x,y,z] = block

    def post(self, x, z, low, high, block):
        for y in range(low, high+1):
            self.put(x,y,z,block)

    def mark(self, kind, x, z, tag="", tile=None):
        assert all(self.blocks.get((x,y,z),AIR) == AIR for y in (1,2)), (self.name,kind,x,z)
        if tile:
            self.put(x,0,z,tile)
        self.markers.append(dict(type=kind, at=self.point(x,1,z), tag=tag))

    def walls(self):
        a,b,h = self.a,self.b,self.top
        for x in range(-a,a+1):
            for z in range(-b,b+1):
                u,v = abs(x),abs(z)
                tile = STONE if (x*5+z*3)%11 else "cracked_deepslate_bricks"
                if v <= 1 or (u <= 1 and self.role in ("OBJECTIVE","LOBBY","EVENT")):
                    tile = self.accent
                elif v == 2 or (u == 2 and self.role in ("OBJECTIVE","LOBBY","EVENT")):
                    tile = GOLD if (x+z)%3 else CAP
                if max(u,v) + min(u,v)//2 == 4 and self.role in ("FINAL_BOSS","MINIBOSS","OBJECTIVE"):
                    tile = GOLD
                self.put(x,0,z,tile)
                if u != a and v != b:
                    continue
                edge = x if v == b else z
                self.post(x,z,1,h,TILE)
                if edge%4 == 0 or u == a and v == b:
                    self.post(x,z,1,h,PILLAR)
                    for y in (1,h-2,h):
                        self.put(x,y,z,CAP)
                else:
                    self.put(x,1,z,"tuff_bricks")
                    for y in range(3,min(8,h-1)-abs(edge%4-2)):
                        self.put(x,y,z,self.light if y == 3 else self.glass)
                    self.put(x,h-1,z,self.accent)
        for side,face,x,z in [('N','NORTH',0,-b),('E','EAST',a,0),('S','SOUTH',0,b),('W','WEST',-a,0)]:
            if side not in self.sockets:
                continue
            self.doors.append(dict(socket="hall",face=face,at=self.point(x,1,z)))
            for d in range(-2,3):
                px,pz = (x,z+d) if x else (x+d,z)
                self.post(px,pz,1,6,GOLD if abs(d)==2 else CAP)
                if abs(d)<2:
                    self.post(px,pz,1,4-abs(d),AIR)
                if not d:
                    self.put(px,5,pz,WARM)
                self.put(px,0,pz,GOLD)

    def vault(self):
        a,b,h = self.a,self.b,self.top
        # A stepped pointed vault with transverse ribs, golden keystones and a skylight.
        for x in range(1-a,a):
            for z in range(1-b,b):
                rise = min(4,h-5,abs(z)*5//b)
                y = h-rise
                rib = x%5 == 0
                material = PILLAR if rib else TILE
                if abs(z)<=1:
                    material = self.light if rib else self.glass
                self.post(x,z,y,h,material)
                if rib:
                    self.put(x,y-1,z,GOLD if abs(z) < 2 else CAP)
            if x%5 == 0:
                for z in (1-b,b-1):
                    self.post(x,z,1,h-4,PILLAR)
                    self.put(x,1,z,CAP)
                    self.put(x,3,z,self.light)
        for sign in (-1,1):
            for x in (-a+2,a-2):
                z = sign*(b-2)
                self.post(x,z,1,4,CAP)
                self.put(x,3,z,self.light)
                self.put(x,4,z,GOLD)

    def arcade(self):
        # Deep clerestory bays, pews and double colonnades.
        for s in (-1,1):
            for x in range(-5,6,5):
                z = s*(self.b-3)
                self.post(x,z,1,self.top-3,PILLAR)
                for y in (1,5,7):
                    self.put(x,y,z,GOLD)
                for dx in (-1,1):
                    self.put(x+dx,5,z,CAP)
                    self.put(x+dx*2,6,z,self.light)
                    if self.name in ("chapel","choir","vestry"):
                        self.put(x+dx*2,1,z,OAK)

    def wings(self):
        a,b = self.a,self.b
        for s in (-1,1):
            z = s*(b-2)
            if self.name in ("prison","crypt","barracks","archive"):
                for x in range(2-a,a-1):
                    if x%4 == 0:
                        self.post(x,z,1,5,BEAM if self.name=="barracks" else PILLAR)
                    elif self.name == "prison":
                        self.post(x,z,1,4,"iron_bars" if x%4!=2 else "polished_blackstone")
                    elif self.name == "archive":
                        self.post(x,z,1,5,"bookshelf")
                    elif self.name == "crypt":
                        self.post(x,z,1,2,"chiseled_deepslate")
                        self.put(x,3,z,"bone_block" if x%4 == 2 else CAP)
                    else:
                        self.put(x,1,z,"red_wool" if x%4!=1 else "white_wool")
                        self.put(x,3,z,OAK)
            if self.name in ("cistern","spring","seal","bridge"):
                for x in range(1-a,a):
                    for d in range(3,b):
                        # Glazed flooded channels, sealed against fluid ticks on lease release.
                        self.put(x,0,s*d,"dark_prismarine" if x%3 else "prismarine_bricks")
                    if self.name != "bridge" and abs(x) < a-2:
                        self.put(x,1,z,"cyan_stained_glass")
                        self.put(x,0,z,COOL)
                    if self.name == "bridge":
                        self.put(x,1,s*3,"polished_blackstone_bricks")
            if self.name in ("street","rampart","lists"):
                for x in range(1-a,a):
                    depth = 2 if self.name=="street" else 1
                    roof = (6+((x+s*3)//5)%4) if self.name=="street" else 3+x%2
                    self.post(x,s*(b-depth),1,roof,BEAM if x%5==0 else "tuff_bricks")
                    if abs(x)%5 in (2,3) and self.name=="street":
                        self.put(x,3,s*(b-depth),WARM)
                        self.put(x,4,s*(b-depth),self.glass)
                    self.put(x,roof,s*(b-depth-1),TILE)
                if self.name == "street":
                    for x in (-6,3):
                        self.post(x,s*5,1,4,BEAM)
                        self.put(x,4,s*4,WARM)
            if self.name in ("elbow","cloister"):
                # Keep the entire turn accessible, including its 3-wide mouth.
                direction = -1 if "N" in self.sockets else 1
                for d in range(1,b+1):
                    self.put(s,0,direction*d,self.accent)
                    self.put(0,0,direction*d,self.accent)
                    self.put(2*s,0,direction*d,GOLD)
                for x in (-6,6):
                    self.post(x,s*6,1,5,PILLAR)
                    self.put(x,5,s*6,self.light)
                    self.put(x,6,s*6,GOLD)
                self.post(3,s*3,1,5,PILLAR)
                self.put(3,3,s*3,self.light)
                self.post(0,0,5,self.top,GOLD)
                self.put(0,4,0,self.light)

    def dais(self):
        a,b = self.a,self.b
        if self.role in ("FINAL_BOSS","MINIBOSS","OBJECTIVE","START","EVENT"):
            end = 1-a if self.role=="START" else a-1
            inset = 1 if end < 0 else -1
            for z in range(-3,4):
                height = min(self.top-1,8-abs(z)*2)
                self.post(end,z,1,height,GOLD if z%2 else self.accent)
                self.put(end,height,z,self.light)
                if self.role == "FINAL_BOSS":
                    self.put(end+inset,1,z,GOLD)
                    if abs(z)<=1:
                        self.post(end+inset,z,2,5-abs(z)*2,"red_wool")
                        self.put(end+inset,5-abs(z)*2,z,"gold_block")
            if self.name in ("tribunal","altar","eclipse","coronation"):
                for x in range(-4,5):
                    for z in range(-4,5):
                        if 13<=x*x+z*z<=18:
                            self.put(x,self.top-3,z,GOLD if x*z else self.light)
        if self.role == "MERCHANT":
            for x in range(-3,4):
                for z in range(-2,3):
                    self.put(x,4,z-2,self.accent if x%2 else "smooth_sandstone")
                self.put(x,1,-2,OAK)
                if abs(x)==3:
                    self.post(x,-2,1,4,BEAM)
                elif abs(x)==2:
                    self.put(x,2,-2,WARM)
        if self.role == "REST":
            for s in (-1,1):
                for x in range(-2,3):
                    self.put(x,1,s*3,OAK)
                    self.put(x,2,s*4,BEAM)
            for x in (-1,0,1):
                self.post(x,-5,1,4,"bricks" if x else self.light)
        if self.role == "CHEST":
            for s in (-1,1):
                for t in (-1,1):
                    self.post(s*2,t*2,1,2,self.accent)
                    self.put(s*2,3,t*2,WARM)
            for z in range(-2,3):
                self.put(a-1,3-abs(z),z,self.accent)

    def stations(self):
        # Two short arcades face a shared open plaza. Access points are in front
        # of desks and targets. NPC anchors are separate from interactive cells.
        self.mark("SPAWN",0,0,tile=GOLD)
        self.mark("PORTAL",0,-16,"kingdom",COOL)
        self.mark("EXIT",0,16,"home",WARM)
        for s in (-1,1):
            for x in range(-4,5):
                self.post(x,s*18,1,9,PILLAR if abs(x)==4 else self.glass)
                self.put(x,9-abs(x),s*18,COOL if s<0 else WARM)
                self.put(x,10-abs(x),s*18,GOLD)
                self.put(x,10-abs(x),s*17,TILE)
            for x in (-4,4):
                self.post(x,s*15,1,6,CAP)
                self.put(x,4,s*15,WARM)
            for z in range(-17,18):
                if z%6==0:
                    self.post(s*6,z,1,4,PILLAR)
                    self.put(s*6,5,z,WARM)
                    self.put(s*6,6,z,GOLD)
        for i,kind in enumerate(("BARRACKS","ARMORY","TRAINING","TAVERN",
                                 "RELICS","TAILOR","CHALLENGES","NPC")):
            s = -1 if i<4 else 1
            z = -15+10*(i%4)
            self.mark(kind,13*s,z,"herald" if i==7 else kind.lower(),GOLD)
            for d in range(-4,5):
                for x in range(11,20):
                    self.put(s*x,0,z+d,OAK if abs(d)<4 else BEAM)
                    self.put(s*x,10-abs(d),z+d,TILE if x>11 else GOLD)
                    if abs(d)==4 or x==19:
                        self.post(s*x,z+d,1,5,BEAM if x%3==0 else "tuff_bricks")
                        if x==19 and abs(d)<2:
                            self.post(s*x,z+d,2,4,WARM)
                if d%3 == 0:
                    self.put(s*14,6,z+d,WARM)
            self.put(13*s,0,z,GOLD)
            for d in (-3,3):
                self.post(11*s,z+d,1,6,BEAM)
                self.put(11*s,3,z+d,WARM)
                self.post(16*s,z+d,1,4,"bookshelf" if kind in ("RELICS","CHALLENGES") else BEAM)
            if kind=="TRAINING":
                for d in (-2,0,2):
                    self.post(17*s,z+d,1,2,BEAM)
                    self.put(17*s,2,z+d,"target")
            elif kind=="ARMORY":
                self.put(16*s,1,z,"anvil")
                self.post(18*s,z,1,4,"polished_blackstone")
                self.put(18*s,2,z,WARM)
            elif kind=="CHALLENGES":
                for d in range(-2,3):
                    self.post(17*s,z+d,1,3,OAK)
                    self.put(17*s,2,z+d,"birch_planks" if d%2==0 else BEAM)
            elif kind=="BARRACKS":
                for d in (-2,2):
                    for x in range(14,18):
                        self.put(s*x,1,z+d,"white_wool" if x==17 else "red_wool")
            elif kind=="RELICS":
                for d in (-2,2):
                    self.post(16*s,z+d,1,2,GOLD)
                    self.put(16*s,3,z+d,"amethyst_block" if d<0 else "raw_gold_block")
            elif kind=="TAILOR":
                for d,color in enumerate(("purple","red","yellow","blue","cyan")):
                    self.post(18*s,z+d-2,1,4,color+"_wool")
            else:
                for d in range(-2,3):
                    self.put(16*s,1,z+d,OAK)
                    if abs(d)==2:
                        self.put(16*s,2,z+d,WARM)
        for tag,x,z in (("smith",-17,-5),("keeper",14,-13),("tailor",14,-3),("innkeeper",-14,13),
                        ("guard_w",-8,0),("guard_e",8,0)):
            self.mark("NPC",x,z,tag)

    def furnish(self):
        self.walls()
        if self.role=="LOBBY":
            self.stations()
            return
        if self.name not in ("street","lists","rampart","elbow","cloister","bridge"):
            self.vault()
        if self.name in ("chapel","choir","vestry","hall","coronation"):
            self.arcade()
        self.wings()
        self.dais()
        self.mark("SPAWN",2-self.a,0)
        # Keep the throne and its stairs outside the exit marker.
        self.mark("PORTAL",self.a-3 if self.role=="FINAL_BOSS" else self.a-2,0)
        if self.role in ("BATTLE","MINIBOSS","FINAL_BOSS","OBJECTIVE"):
            self.mark("ENEMY",2,2)
            self.mark("SOUL",0,-3)
            # One survivor can bring three souls into a single boss room.
            if self.role in ("OBJECTIVE","MINIBOSS","FINAL_BOSS"):
                for x in (-3,3):
                    self.mark("SOUL",x,0)
            self.mark("OBJECTIVE",0,0,"centre",GOLD)
            if self.role=="OBJECTIVE":
                self.mark("OBJECTIVE",-3,3,"west",GOLD)
                self.mark("OBJECTIVE",3,-3,"east",GOLD)
                # Additional pads scale the final encounter without changing the short M1 party.
                for x,z in [(-4,-2),(4,2),(-2,4),(2,-4)]:
                    self.mark("ENEMY",x,z,"reserve")
        elif self.role in ("REST","CHEST","MERCHANT","EVENT"):
            self.mark(self.role,0,0,self.name,GOLD)
            if self.role=="EVENT":
                for x in (-3,3):
                    for z in (-3,3):
                        self.mark("ENEMY",x,z,"trial")

    def export(self):
        self.furnish()
        palette = {AIR:0}
        entries = List[Compound]()
        for (x,y,z),block in sorted(self.blocks.items(),key=lambda item:item[0][1]):
            if block == AIR:
                continue
            key = palette.setdefault(block,len(palette))
            entries.append(Compound(pos=List[Int](self.point(x,y,z).values()),state=Int(key)))
        size = dict(x=2*self.a+1,y=self.top+1,z=2*self.b+1)
        data = File(dict(DataVersion=Int(3955),size=List[Int](size.values()),blocks=entries,
                         entities=List[Compound](),palette=List[Compound](
                             [Compound(Name=String("minecraft:"+v)) for v in palette])))
        buffer = BytesIO()
        data.write(buffer)
        (STRUCTURES/(self.name+".nbt")).write_bytes(gzip.compress(buffer.getvalue(),mtime=0))
        tags = ["kingdom"]
        if self.role=="CHEST":
            tags.append("chest_"+self.name)
        return dict(name=self.name,role=self.role,size=size,doors=self.doors,markers=self.markers,tags=tags)


if __name__ == "__main__":
    STRUCTURES.mkdir(parents=True,exist_ok=True)
    records = [Room(*args).export() for args in ROOMS]
    assert len({r["name"] for r in records}) == 30
    (DATA/"gameplay/rooms.json").write_text(json.dumps(records,indent=2)+"\n",encoding="utf-8")
