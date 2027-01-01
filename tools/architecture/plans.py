"""Reusable construction stamps. The socket at the centre never contains a marker."""

from gzip import compress
from io import BytesIO
from nbtlib import File, Compound, Int, String, List


class Plan:
    def __init__(self, key, name, size, group, socket=None):
        self.key = key
        self.name = name
        self.size = size
        self.group = group
        self.socket = socket
        self.parts = []

    def put(self, key, x=0, y=0, z=0, **properties):
        self.parts.append(dict(id=key, pos=[x, y, z], **properties))
        return self

    def post(self, key, x, h):
        self.put(key + "_base", x)
        for y in range(1, h - 1):
            self.put(key + "_shaft", x, y)
        self.put(key + "_cap", x, h - 1)
        return self

    def arch(self, x=0, first=True):
        if first:
            self.post("pier", x, 4).put("arch_spire", x, 4)
        self.post("pier", x + 4, 4).put("arch_spire", x + 4, 4)
        self.put("arch_spring_left", x + 1, 3)
        self.put("arch_spring_right", x + 3, 3)
        self.put("arch_key", x + 2, 4).put("arch_finial", x + 2, 5)
        return self

    def shutter(self, raised):
        for x in range(1, 4):
            self.put("gate_lintel", x, 5, 1)
            self.put("gate_teeth", x, 4 if raised else 0, 1)
            if not raised:
                for y in range(1, 5):
                    self.put("gate_grate", x, y, 1)
        for x in (0, 4):
            for y in range(6):
                self.put("gate_winch" if y == 1 else "gate_chain", x, y, 1)
        return self

    def save(self, path, units, *, folder="architecture"):
        palette, blocks = List[Compound](), List[Compound]()
        taken = set()
        for part in self.parts:
            key = part["id"]
            x, y, z = part["pos"]
            unit = units[key]
            for i in range(2 if unit.tall else 1):
                at = (x, y + i, z)
                assert at not in taken and all(0 <= a < b for a, b in zip(at, self.size)), (self.key, at)
                taken.add(at)
                state = {"facing": "north"}
                if unit.tall:
                    state["half"] = ("lower", "upper")[i]
                if unit.mount == "door":
                    state.update(hinge=part["hinge"], open="false", powered="false")
                props = Compound({k: String(v) for k, v in state.items()})
                item = Compound(Name=String("lastcitadel:" + key), Properties=props)
                if item not in palette:
                    palette.append(item)
                blocks.append(Compound(pos=List[Int](at), state=Int(palette.index(item))))
        if self.socket:
            for x in self.socket:
                assert all(
                    (x + i, j, z) not in taken
                    for i in (-1, 0, 1)
                    for j in range(4 - abs(i))
                    for z in range(self.size[2])
                ), self.key
        data = File(
            dict(
                DataVersion=Int(3955),
                size=List[Int](self.size),
                palette=palette,
                blocks=blocks,
                entities=List[Compound](),
            )
        )
        buf = BytesIO()
        data.write(buf)
        (path / (self.key + ".nbt")).write_bytes(compress(buf.getvalue(), mtime=0))
        if self.group == "hanging":
            supports = [[0, self.size[1], 0]]
            support_kind = "required_ceiling"
        elif self.group == "wall":
            supports = [[0, self.size[1] - 1, 1]]
            support_kind = "required_wall"
        else:
            supports = [[x, -1, z] for x, y, z in sorted(taken) if y == 0 and (self.group != "gates" or x in (0, 4))]
            support_kind = "required_floor" if self.group == "doors" else "recommended_floor"
        return dict(
            template=f"lastcitadel:{folder}/" + self.key,
            name=self.name,
            group=self.group,
            size=list(self.size),
            hall_centres=[[x, 0, 0] for x in self.socket or []],
            support=dict(kind=support_kind, positions=supports),
            cells=len(taken),
            parts=self.parts,
        )


def assemblies(units):
    for stem, title in (("vesper", "Капелла"), ("vigil", "Дозор")):
        leaf = stem + "_door"
        yield Plan(leaf, units[leaf].ru, (1, 2, 1), "doors").put(leaf, hinge="left")
        yield (
            Plan(stem + "_double", "Двустворчатая дверь · " + title, (2, 2, 1), "doors")
            .put(leaf, hinge="left")
            .put(leaf, 1, hinge="right")
        )
    yield Plan("vesper_arch", "Высокая арка", (5, 6, 1), "arches", [2]).arch()
    yield Plan("vesper_arcade", "Двойная аркада", (9, 6, 1), "arches", [2, 6]).arch().arch(4, False)
    yield (
        Plan("lancet_arch", "Малая стрельчатая арка", (3, 4, 1), "arches")
        .post("spire", 0, 3)
        .post("spire", 2, 3)
        .put("lancet_hood", 1, 2)
        .put("lancet_tip", 1, 3)
    )
    yield Plan("gate_raised", "Поднятая герса", (5, 6, 2), "gates", [2]).arch().shutter(True)
    yield Plan("gate_closed", "Опущенная герса", (5, 6, 2), "gates").arch().shutter(False)
    yield Plan("pier", "Столп дозора", (1, 5, 1), "columns").post("pier", 0, 5)
    yield Plan("spire", "Колонна капеллы", (1, 4, 1), "columns").post("spire", 0, 4)
    rose = Plan("sunrose", "Витраж «Солнечная роза»", (3, 4, 1), "windows")
    for x in range(3):
        for y in range(4):
            rose.put(f"rose_{x}{y}", x, y)
    yield rose
    yield (
        Plan("nocturne", "Витраж «Ноктюрн»", (1, 3, 1), "windows")
        .put("nocturne_foot")
        .put("nocturne_mid", 0, 1)
        .put("nocturne_head", 0, 2)
    )
    for k in ("sun_cresset", "moon_cresset", "banner_dawn", "banner_dusk", "arms_dawn", "arms_dusk"):
        yield Plan(k, units[k].ru, (1, 2 if units[k].tall else 1, 1), "wall").put(k)
