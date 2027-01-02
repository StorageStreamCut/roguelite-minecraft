"""D-R02 wardrobe. One rig, one atlas, one copy of each interchangeable part."""

import json
from copy import deepcopy

import garrison
import quay_parts as parts
from quay_paint import tile
from workshop import GEO, ZERO, paint, write

PREFIX = "lastcitadel:npc/"
ATLAS = "quay.png"
SLOTS = ("face", "hair", "headwear", "outfit", "shoes", "back", "belt", "grip_r", "grip_l")
# Look ID, stature, head pitch/yaw/roll, slots in SLOTS order. '-' is an empty socket.
LOOKS = {
    "merchant": (
        "Торговец",
        [],
        [
            ("default", 0.955, (2, -7, 3), "amber van_dyke chaperon broker pumps ledger purse scales -"),
            ("monger", 0.94, (3, -6, 4), "sable bob coif oilcloth clogs - - scales -"),
            ("buyer", 0.96, (2, 8, -3), "rain crop band clerk slip postbag purse - slate"),
            ("factor", 0.92, (-2, 6, -4), "pearl bob bonnet factor slip - purse - volume"),
        ],
    ),
    "smith": (
        "Кузнец",
        ["smith"],
        [
            ("default", 1.012, (5, 6, -2), "ember fork band forge iron - tongs hammer -"),
            ("apprentice", 0.93, (1, -8, 3), "rain queue kerchief apprentice fold - tongs mallet -"),
        ],
    ),
    "traveler": (
        "Путешественница",
        [],
        [
            ("default", 0.936, (1, 6, -3), "wind bob ranger wayfarer gaiters pack bottle staff -"),
            ("pilgrim", 0.964, (4, -7, 2), "stone silver hood pilgrim fold postbag purse - lantern"),
        ],
    ),
    "keeper": (
        "Служитель реликвария",
        ["keeper"],
        [
            ("default", 0.968, (4, -5, 1), "salt sage hood vigil slip - keys lantern volume"),
            ("scribe", 0.934, (3, 5, -4), "honey bun pins vigil pumps ledger keys - volume"),
        ],
    ),
    "dockworker": (
        "Портовый рабочий",
        [],
        [
            ("default", 0.972, (-3, -8, 4), "tide crop watchcap wharf clogs hawser - hook -"),
            ("stevedore", 0.987, (-2, 6, 2), "rain queue band canvas fold hawser - hook -"),
            ("skipper", 0.966, (4, -7, -2), "salt silver mariner tarcoat iron - keys - lantern"),
            ("barge", 0.951, (2, 4, -3), "ember shag band barge iron - bottle hook lantern"),
            ("carpenter", 0.973, (1, 6, 3), "amber silver watchcap joiner iron - wedges - stein"),
        ],
    ),
    "citizen": (
        "Горожанка",
        [],
        [
            ("default", 0.924, (-2, 7, 4), "rose bun wreath garden pumps - - basket -"),
            ("sunday", 0.96, (1, -7, -3), "sable page bonnet guest slip - purse - -"),
            ("minstrel", 0.939, (-3, 8, 5), "reed shag bonnet song fold lute bottle - -"),
        ],
    ),
    "herald": (
        "Глашатай",
        ["herald"],
        [
            ("default", 0.922, (-4, -4, 2), "reed page plumes crier fold - - decree horn"),
            ("courier", 0.948, (1, 6, -3), "sable crop band crier gaiters postbag purse decree -"),
        ],
    ),
    "tailor": (
        "Портная",
        ["tailor"],
        [
            ("default", 0.928, (3, 7, -4), "pearl loop pins stitch pumps shears_case cushion shears -"),
            ("cutter", 0.962, (1, -8, 2), "stone silver kerchief stitch clogs - cushion shears -"),
        ],
    ),
    "cook": (
        "Кухарка",
        ["cook"],
        [
            ("default", 0.949, (-3, -6, 3), "honey curls coif kitchen clogs - - ladle -"),
            ("tea_host", 0.956, (1, 5, 2), "stone van_dyke kerchief tea slip - - teapot -"),
            ("baker", 0.922, (2, 8, -4), "rose queue toque kitchen slip - - basket pan"),
        ],
    ),
}
VARIANT_MARKERS = {"carpenter": ["guest"], "minstrel": ["minstrel"]}


def module(slot, key):
    f = parts.frame(key)
    bones = set(f.nodes)
    if slot.startswith("grip_"):
        parts.held(f, key, slot[-1])
    else:
        func = {"back": parts.cargo, "belt": parts.waist_item}.get(slot) or getattr(parts, slot)
        func(f, key)
    assert all(not f.nodes[k]["boxes"] for k in bones)
    f.nodes = {k: v for k, v in f.nodes.items() if k not in bones}
    return f


def pose(head, selected):
    pose = dict(head=head)
    for s, sign in (("r", -1), ("l", 1)):
        hand = "grip_" + s
        item = selected.get(hand, "").split("/")[-1]
        # Pitch of shoulder/elbow, spread, tool roll. Only for still presentation.
        up, low, spread, roll = {
            "scales": (13, 49, 9, 0),
            "hammer": (8, 45, 10, 12),
            "mallet": (6, 41, 9, 8),
            "staff": (7, 34, 8, 0),
            "volume": (10, 55, 1, 12),
            "lantern": (10, 35, 9, 0),
            "hook": (5, 24, 8, -9),
            "basket": (8, 33, 12, 0),
            "decree": (12, 57, 2, -8),
            "horn": (6, 24, 6, 0),
            "shears": (10, 54, 6, -9),
            "ladle": (8, 38, 9, 13),
            "teapot": (11, 45, 5, 0),
            "slate": (8, 52, 2, 9),
            "pan": (12, 49, -10, -5),
            "stein": (10, 52, 3, 0),
        }.get(item, (-5 if s == "l" else 1, 18 if s == "l" else 24, 7, 0))
        pose["upper_" + s] = (up, 0, sign * spread)
        pose["lower_" + s] = (low, 0, 0)
        if item:
            pose[hand] = (-up - low, 0, 0)
            pose[item] = (0, 0, roll - sign * spread)
    if selected.get("back") == "back/lute":
        pose["lute"] = (0, 0, -31)
    if selected.get("back") == "back/ledger":
        pose["ledger"] = (0, 0, -15)
    return pose


def assemble(base, modules, selected, angles, scale, name):
    f = deepcopy(base)
    f.name = name
    for part in selected.values():
        m = deepcopy(modules[part])
        assert f.nodes.keys().isdisjoint(m.nodes)
        f.nodes.update(m.nodes)
        f.origins.update(m.origins)
        f.parts.extend(m.parts)
    assert angles.keys() <= f.nodes.keys()
    f.show = dict.fromkeys(f.nodes, ZERO) | angles
    return f.fit(scale)


def build():
    base = parts.frame("quay")
    parts.body(base)
    modules = {}
    for _, _, looks in LOOKS.values():
        for _, _, _, recipe in looks:
            for slot, key in zip(SLOTS, recipe.split(), strict=True):
                path = slot + "/" + key
                if key != "-" and path not in modules:
                    modules[path] = module(slot, key)
    atlas = paint([base, *modules.values()], ATLAS, (1024, 512), tile)
    legacy = json.loads((GEO / "manifest.json").read_text(encoding="utf-8"))
    catalog = dict(
        schema=1,
        rig=legacy["rig"],
        unitsPerBlock=16,
        sockets=legacy["sockets"],
        poses=legacy["poses"],
        legacyManifest="lastcitadel:figures/npc/manifest.json",
        library="lastcitadel:figures/npc/quay.json",
        fit="quay",
        slots=SLOTS,
        figures=[{k: row[k] for k in ("id", "title", "geometry", "suggestedMarkers")} for row in legacy["figures"]],
    )
    for name, (title, markers, looks) in LOOKS.items():
        row = dict(id=PREFIX + name, title=title, suggestedMarkers=markers, variants=[])
        catalog["figures"].append(row)
        for key, scale, head, recipe in looks:
            selected = {slot: slot + "/" + k for slot, k in zip(SLOTS, recipe.split(), strict=True) if k != "-"}
            angles = pose(head, selected)
            f = assemble(base, modules, selected, angles, scale, name)
            hidden = [k for k, n in f.nodes.items() if n["parent"] in ("grip_r", "grip_l")]
            figure_id = row["id"] if key == "default" else row["id"] + "/" + key
            row["variants"].append(
                dict(
                    key=key,
                    figureId=figure_id,
                    scale=scale,
                    parts=selected,
                    presentation=angles,
                    hideInNeutral=hidden,
                    boxes=len(f.parts),
                    suggestedMarkers=markers if key == "default" else VARIANT_MARKERS.get(key, []),
                )
            )
            if key == "default":
                f.blockbench(atlas, ATLAS, hidden)
    # F-R01 76d1418. Character identity, location and appearance are independent.
    cast = {
        "innkeeper": "innkeeper",
        "cook": "cook",
        "guest": "dockworker/carpenter",
        "minstrel": "citizen/minstrel",
        "watchman": "guard",
        "weaver": "weaver",
    }
    catalog["bindings"] = [
        dict(
            npcId=PREFIX + "copper_star/" + tag,
            markerTag=None if tag == "weaver" else tag,
            figureId=PREFIX + figure,
        )
        for tag, figure in cast.items()
    ]
    # F-R02 50472f9. No NPC marker tags have been assigned on B's map.
    harbour = {
        "stevedore": "dockworker/stevedore",
        "skipper": "dockworker/skipper",
        "monger": "merchant/monger",
        "buyer": "merchant/buyer",
        "tea_host": "cook/tea_host",
        "patrol": "guard",
    }
    catalog["proposedBindings"] = [
        dict(npcId=PREFIX + "harbour/" + tag, markerTag=None, figureId=PREFIX + figure)
        for tag, figure in harbour.items()
    ]
    write(
        GEO / "quay.json",
        dict(
            rig=legacy["rig"],
            units=16,
            atlas=atlas.size,
            texture="lastcitadel:textures/entity/npc/" + ATLAS,
            nodes=base.nodes,
            modules={k: v.nodes for k, v in modules.items()},
        ),
    )
    garrison.register(catalog)
    write(GEO / "catalog.json", catalog, pretty=True)
    print(len(modules), "modules,", sum(len(row[2]) for row in LOOKS.values()), "recipes")


if __name__ == "__main__":
    build()
