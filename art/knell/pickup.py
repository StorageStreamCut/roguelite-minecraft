"""Read a closed, joined Creative session. Keep just the 12 by 8 chunks of the district."""
import argparse
import io
import zipfile

from studio import NAME, SKY, WORK
import nbtlib as n

CHUNKS = [(x,z) for z in range(-4,4) for x in range(-6,6)]
REGIONS = [f'region/r.{rx}.{rz}.mca' for rx in (-1,0) for rz in (-1,0)]
ENTRY = (-55,84,47)
VERSION = 3955


def origin(x, z):
    return f'region/r.{x//32}.{z//32}.mca', 4*((x%32)+32*(z%32))


def payload(region, index):
    start = int.from_bytes(region[index:index+3],'big')*4096
    end = start+region[index+3]*4096
    size = int.from_bytes(region[start:start+4],'big')
    if not (8192<=start<start+5<start+4+size<=end<=len(region)) or region[start+4]!=2:
        raise ValueError(f'Expected an internal zlib chunk at sector {start//4096}')
    return region[start+5:start+4+size]


def append(region, index, compressed):
    data = (1+len(compressed)).to_bytes(4,'big') + b'\x02' + compressed
    count = (len(data)+4095)//4096
    region[index:index+3] = (len(region)//4096).to_bytes(3,'big')
    region[index+3] = count
    region.extend(data.ljust(count*4096,b'\0'))


def raw(tag):
    out = io.BytesIO()
    tag.write(out)
    return out.getvalue()


def packed(tag):
    # Identical gzip header on Linux and Windows.
    import gzip
    result = io.BytesIO()
    with gzip.GzipFile(fileobj=result,mode='wb',mtime=0,compresslevel=6) as out:
        out.write(raw(tag))
    return result.getvalue()


def entry(path):
    level = n.load(path)
    data = level['Data']
    if data['DataVersion']!=VERSION or data['LevelName']!=NAME or 'file/'+SKY not in data['DataPacks']['Enabled']:
        raise ValueError('This is not a Knell studio save')
    # Strip the camera profile before exporting even the intermediate archive.
    player = data['Player']
    for key in ('UUID','RootVehicle','ShoulderEntityLeft','ShoulderEntityRight','LastDeathLocation',
                'recipeBook','warden_spawn_tracker','neoforge:attachments','ForgeCaps','ForgeData'):
        player.pop(key,None)
    for key in ('Inventory','EnderItems'):
        player[key] = n.List[n.Compound]()
    x,y,z = ENTRY
    player['Pos'] = n.List[n.Double]([x+.5,y,z+.5])
    player['Motion'] = n.List[n.Double]([0,0,0])
    player['Rotation'] = n.List[n.Float]([180,-8])
    player['OnGround'] = n.Byte(1)
    player['abilities']['flying'] = n.Byte(0)
    data['SpawnX'],data['SpawnY'],data['SpawnZ'] = map(n.Int,ENTRY)
    data['SpawnAngle'] = n.Float(180)
    data['DayTime'] = n.Long(11400)
    data['GameType'] = player['playerGameType'] = n.Int(1)
    return packed(level)


def pickup(session):
    home = WORK/session
    if home.resolve().parent!=WORK.resolve():
        raise ValueError('Use a prepared session name')
    root = home/'saves'/NAME
    log = (WORK/(session+'.log')).read_text(encoding='utf-8-sig')
    if 'KNELL saved.' not in log or 'All dimensions are saved' not in log or 'BUILD SUCCESSFUL' not in log:
        raise RuntimeError('Wait for a complete save and a clean game shutdown')
    out = home/'district.zip'
    regions = {name:(root/name).read_bytes() for name in REGIONS}
    crop = {name:bytearray(8192) for name in REGIONS}
    for x,z in CHUNKS:
        name,i = origin(x,z)
        append(crop[name],i,payload(regions[name],i))
    with zipfile.ZipFile(out,'x',zipfile.ZIP_DEFLATED) as z:
        z.writestr('level.dat',entry(root/'level.dat'))
        for name,value in crop.items():
            z.writestr(name,value)
        if (root/'icon.png').is_file():
            z.write(root/'icon.png','icon.png')
        for f in (root/'datapacks'/SKY).rglob('*'):
            if f.is_file():
                z.write(f,f.relative_to(root).as_posix())
    print(out, out.stat().st_size, 'bytes')


if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('session')
    pickup(args.parse_args().session)
