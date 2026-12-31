"""After quitting the client, copy just the built chunks, level data, exports and selected frames."""
from pathlib import Path
import argparse
import zipfile


def crop(source, rx, rz):
    original = source.read_bytes()
    out = bytearray(8192)
    for z in range(-10,5):
        for x in range(-6,6):
            if x//32 != rx or z//32 != rz:
                continue
            index = 4*((x%32)+32*(z%32))
            address = int.from_bytes(original[index:index+3], 'big') * 4096
            count = original[index+3]
            if not address or not count:
                if x in (-6,5) or z in (-10,4):
                    continue
                raise ValueError(f'Chunk not saved: {x}, {z}')
            record = original[address:address+count*4096]
            size = int.from_bytes(record[:4], 'big') + 4
            if size<6 or size>len(record) or record[4]!=2:
                raise ValueError(f'Unexpected sector in {source}, {x}, {z}')
            out[index:index+3] = (len(out)//4096).to_bytes(3, 'big')
            out[index+3] = count
            out.extend(record[:size])
            out.extend(bytes(count*4096-size))
    return out


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('client',type=Path)
    opt = args.parse_args()
    base = opt.client
    world = base/'saves/LastCitadel-BR01'
    if list((base/'tiles').glob('*.nbt')):
        if len(list((base/'tiles').glob('*.nbt'))) != 24:
            raise ValueError('Missing structure exports')
        with zipfile.ZipFile(base/'workshop.zip','x',zipfile.ZIP_DEFLATED) as out:
            out.write(world/'level.dat','level.dat')
            for rx in (-1,0):
                for rz in (-1,0):
                    name = f'region/r.{rx}.{rz}.mca'
                    out.writestr(name,crop(world/name,rx,rz))
            for part in sorted((base/'tiles').glob('*.nbt')):
                out.write(part,'tiles/'+part.name)
    # Optional contact sheet for the builder. The full in-game frames are kept separately.
    from PIL import Image,ImageOps,ImageDraw
    files=[base/(line.split()[0]+'.png') for line in (base/'views.shots').read_text(encoding='utf-8').splitlines()
           if line.strip() and not line.startswith('#')]
    sheet=Image.new('RGB',(480*3,294*((len(files)+2)//3)),(18,19,23))
    labels=ImageDraw.Draw(sheet)
    for i,f in enumerate(files):
        thumb=ImageOps.contain(Image.open(f),(480,270))
        x,y=i%3*480,i//3*294
        sheet.paste(thumb,(x+(480-thumb.width)//2,y))
        labels.text((x+12,y+274),f.stem,fill=(245,213,167))
    sheet.save(base/'sheet.jpg',quality=90)
    print(f'{len(files)} views. Originals in {base}')
