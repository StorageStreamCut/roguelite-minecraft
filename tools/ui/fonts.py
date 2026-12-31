"""Convert the four locally licensed WOFF2 subsets used in V3 to static, renamed TTFs."""
import json
from pathlib import Path
from shutil import copyfile
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'docs/mockups/A-R01/fonts'
DEST = ROOT / 'src/main/resources/assets/lastcitadel/font'
DEST.mkdir(parents=True, exist_ok=True)
for font, stem, weight in [('golos-text', 'body', 490), ('cormorant-garamond', 'title', 630)]:
    copyfile(SOURCE / f'{font}-OFL.txt', DEST / f'ofl_{font.split("-")[0]}.txt')
    providers = []
    for subset in ('latin', 'cyrillic'):
        original = TTFont(SOURCE / f'{font}-{subset}.woff2', recalcTimestamp=False)
        static = instantiateVariableFont(original, {'wght': weight})
        family = f'Citadel {stem.title()} {subset.title()}'
        names = {1: family, 2: 'Regular', 3: family, 4: family, 6: family.replace(' ', ''), 16: family, 17: 'Regular'}
        for entry in static['name'].names:
            if entry.nameID in names:
                entry.string = names[entry.nameID].encode(entry.getEncoding())
        static.flavor = None
        name = f'{stem}_{subset}.ttf'
        static.save(DEST / name)
        providers.append(dict(type='ttf', file='lastcitadel:'+name, shift=[0, 0],
                              size=40, oversample=1.5 if stem == 'title' else 1.0))
    providers.append(dict(type='reference', id='minecraft:default'))
    (DEST / f'{stem}.json').write_text(json.dumps(dict(providers=providers), indent=2)+'\n', encoding='utf-8')
