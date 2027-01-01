"""Two-cell editor stamps for Tidewatch. Requires nbtlib 2.0.4. No block entity data."""
from pathlib import Path
import nbtlib as n
from save import pack, DVERSION
DEST = Path(__file__).resolve().parents[2]/'src/main/resources/data/lastcitadel/structure/props'


def pair(key):
    model = n.File({'DataVersion':n.Int(DVERSION), 'size':n.List[n.Int]([1,2,1]),
        'palette':n.List[n.Compound]([n.Compound(Name=n.String('lastcitadel:tide_'+key),
            Properties=n.Compound(facing=n.String('north'),half=n.String(half))) for half in ['lower','upper']]),
        'blocks':n.List[n.Compound]([n.Compound(pos=n.List[n.Int]([0,y,0]),state=n.Int(y)) for y in [0,1]]),
        'entities':n.List[n.Compound]()})
    (DEST/('tide_'+key+'.nbt')).write_bytes(pack(model))


if __name__ == '__main__':
    for name in ['warrior','mage','ranger','priest','quintain','buckler','dress','orrery']:
        pair(name)
