"""Local coordinates agreed in c76003c, confirmed by B in 20645a0. All blocks face north."""

from plans import Plan


class Stamp(Plan):
    def at(self, key, x=0, y=0, z=0):
        return self.put("ash_" + key, x, y, z)

    def pillar(self, x, height):
        self.at("foot", x)
        for y in range(1, height - 1):
            self.at("flute", x, y)
        return self.at("break", x, height - 1)

    def arch(self, x, broken=False):
        for dx in (0, 4) if x == 0 else (4,):
            for y, part in enumerate(("foot", "flute", "flute", "cap", "shard")):
                self.at(part, x + dx, y)
        pair = "spur" if broken else "span"
        self.at(pair + "_left", x + 1, 3).at(pair + "_right", x + 3, 3)
        if not broken:
            self.at("key", x + 2, 4).at("crown", x + 2, 5)
        return self


def collections(units):
    def single(key, group):
        u = units["ash_" + key]
        return Stamp(key, u.ru, (1, 2 if u.tall else 1, 1), group).at(key)

    yield Stamp("oath", "Последняя клятва", (1, 3, 1), "statues").at("plinth").at("oath", 0, 1)
    yield (
        Stamp("mourner", "Плакальщица", (3, 3, 1), "statues")
        .at("plinth", 1)
        .at("mourner", 1, 1)
        .at("wing_left", 0, 1)
        .at("wing_right", 2, 1)
    )
    yield single("helm", "statues")
    yield single("epitaph", "graves")
    yield single("cross", "graves")
    yield Stamp("tomb", "Гробница стража", (1, 2, 2), "graves").at("slab").at("cross", 0, 0, 1)
    yield Stamp("stump", "Обломок колонны", (1, 2, 1), "columns").pillar(0, 2)
    yield Stamp("pillar", "Руина колонны", (1, 3, 1), "columns").pillar(0, 3)
    yield single("drum", "columns")
    yield Stamp("arch", "Арка затмения", (5, 6, 1), "arches", [2]).arch(0)
    yield Stamp("breach", "Пролом в своде", (5, 5, 1), "arches", [2]).arch(0, True)
    yield Stamp("cloister", "Разрушенная галерея", (9, 6, 1), "arches", [2, 6]).arch(0).arch(4, True)
    yield single("chalice", "altar")
    yield single("lectern", "altar")
    yield single("votive", "altar")
    yield (Stamp("shrine", "Алтарь памяти", (3, 2, 1), "altar").at("votive").at("chalice", 1).at("votive", 2))
    yield (
        Stamp("obelisk", "Око бездны", (1, 4, 1), "stones")
        .at("root")
        .at("rune", 0, 1)
        .at("eye", 0, 2)
        .at("point", 0, 3)
    )
    yield (Stamp("splinter", "Осколок бездны", (1, 3, 1), "stones").at("root").at("rune", 0, 1).at("split", 0, 2))
    yield Stamp("gibbet", "Подвесная клетка темницы", (1, 3, 1), "hanging").at("chain", 0, 2).at("gibbet")
    yield single("cage", "prison")
    yield Stamp("fetters", "Оковы узника", (1, 2, 1), "hanging").at("chain", 0, 1).at("fetters")
    yield single("manacles", "wall")
    yield single("blades", "arms")
    yield single("pikes", "arms")
    yield Stamp("arsenal", "Арсенал гвардии", (2, 2, 1), "arms").at("blades").at("pikes", 1)
    yield single("stakes", "siege")
    yield single("mantlet", "siege")
    yield (
        Stamp("barricade", "Последняя баррикада", (3, 2, 1), "siege")
        .at("stakes")
        .at("mantlet", 1)
        .at("stakes", 2)
    )
    yield single("chips", "debris")
    yield single("scrap", "debris")
    wagon = Stamp("wagon", "Обоз короны", (3, 2, 2), "carts")
    for x, name in enumerate(("axle", "bed", "yoke")):
        wagon.at(name + "_near", x).at(name + "_far", x, 0, 1)
    yield wagon
    yield Stamp("handcart", "Ручная тележка", (2, 2, 1), "carts").at("tumbril").at("shafts", 1)
    for k in ("banner_crown", "banner_stag", "arms_crown", "arms_stag"):
        yield single(k, "wall")
