"""One sparse StructureTemplate for mounting by ID, alongside the 48-cube editor exports."""
import json
import nbtlib as n

from save import HERE, VANILLA, SIZE, DVERSION, pack, state


def join():
    manifest = json.loads((HERE/'manifest.json').read_text(encoding='utf-8'))
    if manifest['template']['structure'] != 'lastcitadel:citadel/tidewatch':
        raise ValueError('Check ID in manifest')
    palette = n.List[n.Compound]()
    blocks = n.List[n.Compound]()
    lookup = {}
    chunks = manifest['workshop']['parts']
    for entry in chunks:
        tile = n.load(HERE/entry['file'])
        offset = [entry['offset'][a] for a in 'xyz']
        remap = []
        for item in tile['palette']:
            tag = state(item)
            if tag not in lookup:
                lookup[tag] = n.Int(len(palette))
                palette.append(item)
            remap.append(lookup[tag])
        if len(tile['blocks'])!=entry['blocks'] or tile['entities']:
            raise ValueError(f'Check {entry["file"]}')
        for cell in tile['blocks']:
            cell['state'] = remap[cell['state']]
            cell['pos'] = n.List[n.Int]([int(a)+b for a,b in zip(cell['pos'],offset)])
            blocks.append(cell)
    # Keep the game's relative order within each layer, with block entities last.
    blocks.sort(key=lambda c:(int('nbt' in c),int(c['pos'][1]),int(c['pos'][0]),int(c['pos'][2])))
    model = n.File({'DataVersion':n.Int(DVERSION),'size':n.List[n.Int](SIZE),'palette':palette,
                    'blocks':blocks,'entities':n.List[n.Compound]()})
    target = VANILLA/'tidewatch.nbt'
    target.write_bytes(pack(model))
    print(f'{len(chunks)} tiles, {len(blocks)} blocks, {len(palette)} states, {target.stat().st_size} bytes.')


if __name__ == '__main__':
    join()
