"""Print only the two hand-authored Creative passes following the recovered scales edit.

Coordinates in the drawings are local to the street datum, like the other Knell sheets.
These commands are a record of the edits. They are never run to open the saved district.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from desk import ROUTE, command, material, strokes  # noqa: E402

# Keep glasswork, the belfry and the toll house on their existing materials.
# Match the wet timber, plaster and iron of the fractured market building.
SURFACES = {
    'sett': 'sett', 'stone': 'shale', 'pale': 'pale', 'soot': 'soot', 'moss': 'rot',
    'mud': 'silt', 'coping': 'course', 'plaster': 'render', 'vermilion': 'ochre',
    'oak': 'coal', 'stud': 'coal', 'herringbone': 'lath', 'shutter': 'shutter',
    'shingles': 'slate', 'kiln': 'kiln', 'drain': 'drain', 'verdigris': 'rust',
    'rosette': 'course', 'waylight': 'rust', 'crack': 'scar', 'rift': 'pox',
    'blind': 'lead', 'window': 'lead', 'hearth': 'embers', 'ruby': 'rose',
    'azure': 'woad', 'ice': 'lead', 'madder': 'rose', 'indigo': 'woad',
    'damask': 'rose', 'brocade': 'woad', 'canvas': 'flax',
}
TIMBER = {
    'spruce_planks': 'plank', 'red_terracotta': 'rust', 'cyan_terracotta': 'slick',
    'blue_terracotta': 'slick', 'waxed_weathered_cut_copper': 'rust',
    'waxed_exposed_cut_copper': 'rust', 'waxed_oxidized_cut_copper': 'rust',
}
# The lower run is offset from the upper street. Never include a neighbouring template.
AREAS = {
    'dyers': [((-24, -1, -24), (23, 10, 26)), ((-24, 11, -24), (23, 23, 26)),
              ((-16, 24, 8), (16, 33, 26))],
    'spillway': [((-12, -6, -26), (14, 2, 26)), ((-13, 3, -26), (14, 15, 26))],
}


def edits(key):
    centre = next(r['centre'] for r in ROUTE if r['key'] == key)
    yield '# ' + key
    finishes = {'k:' + k: v for k, v in SURFACES.items()} | TIMBER
    for a, b in AREAS[key]:
        for old, new in finishes.items():
            fill = command(centre, material('k:ruin_' + new, 0), a, b, '')
            yield fill + ' replace ' + material(old, 0)
    for stroke in strokes(HERE/(key + '.draw')):
        yield command(centre, *stroke)


if __name__ == '__main__':
    for name in AREAS:
        for line in edits(name):
            print(line)
