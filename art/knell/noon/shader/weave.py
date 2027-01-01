"""Reproducible, editable MakeUp 9.6c adaptation for the B-R02 preview, not a mod dependency."""
from pathlib import Path
import hashlib
import json
import re
import sys
import zipfile

HERE = Path(__file__).resolve().parent
STAMP = '// Grey Noon by LastCitadel B, modified 2027-01-01. See NOTICE.md and LICENSE.\n'


def adapt(path, source):
    def edit(old, new):
        nonlocal source
        if source.count(old) != 1:
            raise ValueError(f'Check upstream {path}, expected one {old!r}')
        source = source.replace(old, new)

    def option(key, value):
        old = re.search(r'^#define ' + key + r' [^\s]+', source, re.M)[0]
        edit(old, f'#define {key} {value}')

    if path == 'lib/config.glsl':
        for name, value in {
            'AO_STRENGTH': '0.55', 'AOSTEPS': '7', 'SHADOW_QTY_SLIDER': '3',
            'COLOR_SCHEME': '99', 'SHADOW_BLUR': '2.5', 'VOL_LIGHT': '2',
            'AVOID_DARK_LEVEL': '0.055', 'BLOCKLIGHT_TEMP': '0', 'FOG_ADJUST': '1.0',
            'SUN_REFLECTION': '0', 'OMNI_TINT_CUSTOM': '0.25',
        }.items():
            option(name, value)
        for group, values in {'LIGHT_DAY': (.48, .53, .59), 'ZENITH_DAY': (.24, .29, .35),
                              'HORIZON_DAY': (.37, .44, .48)}.items():
            for channel, value in zip('RGB', values):
                option(group + '_COLOR_' + channel, str(value))
        edit('const float sunPathRotation = -25.0; // [-40.0', 'const float sunPathRotation = 48.0; // [48.0 -40.0')
        source += '\n#define KNELL_MIST 1.0 // [0.0 0.5 0.75 1.0 1.25 1.5]\n#define KNELL_WET 0.65 // [0.0 0.25 0.5 0.65 0.8 1.0]\n'
    elif path == 'common/deferred_fragment.glsl':
        edit('// MAIN FUNCTION ------------------', '''#if !defined NETHER && !defined THE_END && !defined UNKNOWN_DIM && V_CLOUDS > 0
    uniform sampler2D gaux4;
    #include "/knell/upper.glsl"
#endif''')
        line = next(s for s in source.splitlines() if 'blockColor.rgb = get_cloud(' in s)
        edit(line, line + '\n                blockColor.rgb = knellSky(eyeDirection, blockColor.rgb);')
        edit('    // Underwater sky', '    #include "/knell/lower.glsl"\n    // Underwater sky')
    elif path in ('common/solid_blocks_fragment.glsl', 'common/solid_blocks_vertex.glsl'):
        edit('void main() {', '''#if defined GBUFFER_TERRAIN && !defined NETHER && !defined THE_END
    varying float knellWet;
    varying vec3 knellVertex;
#endif
void main() {''')
        if 'vertex' in path:
            edit('#include "/src/position_vertex.glsl"', '''#include "/src/position_vertex.glsl"
    #if defined GBUFFER_TERRAIN && !defined NETHER && !defined THE_END
        knellVertex = position.xyz;
        vec3 face = mat3(gbufferModelViewInverse) * (gl_NormalMatrix * gl_Normal);
        knellWet = mc_Entity.x == 10961.0 && face.y > .97 ? 1.0 : 0.0;
    #endif''')
        else:
            edit('#include "/src/finalcolor.glsl"', '#include "/knell/rain.glsl"\n    #include "/src/finalcolor.glsl"')
    elif path == 'common/composite_fragment.glsl':
        edit(' * 0.5;\n\n        blockColor = clamp(blockColor,', ' * 0.16;\n\n        blockColor = clamp(blockColor,')
    elif path == 'shaders.properties':
        edit('#Profiles', '''#Profiles
profile.grey_noon=SHADOW_CASTING SHADOW_QTY_SLIDER=3 SHADOW_DISTANCE_SLIDER=1 AO=1 AOSTEPS=7 AA_TYPE=2 VOL_LIGHT=2 BLOOM V_CLOUDS=1 CLOUD_STEPS_AVG=10 KNELL_MIST=1.0 KNELL_WET=0.65 !DOF !MOTION_BLUR
profile.grey_quick=SHADOW_CASTING SHADOW_QTY_SLIDER=1 SHADOW_DISTANCE_SLIDER=0 AO=0 AOSTEPS=5 AA_TYPE=2 VOL_LIGHT=0 !BLOOM V_CLOUDS=1 CLOUD_STEPS_AVG=7 KNELL_MIST=1.0 KNELL_WET=0.5 !DOF !MOTION_BLUR
texture.deferred.gaux4 = textures/knell_overcast.png''')
        edit('screen = <profile> ACERCADE', 'screen = <profile> ACERCADE KNELL_MIST KNELL_WET')
    elif path == 'block.properties':
        ids = 'sett stone pale moss drain mud ruin_sett ruin_shale ruin_silt ruin_slick ruin_drain ruin_rot ruin_pitch'
        source += '\nblock.10961 = ' + ' '.join('lastcitadel:knell_' + i for i in ids.split()) + '\n'
    elif path in ('lang/en_US.lang', 'lang/ru_RU.lang'):
        labels = (['Серый полдень', 'Серый полдень · быстро', 'Дымка в низинах', 'Мокрый камень']
                  if 'ru_RU' in path else ['Grey Noon', 'Grey Noon · Fast', 'Low mist', 'Wet flagstones'])
        fields = ['profile.grey_noon', 'profile.grey_quick', 'option.KNELL_MIST', 'option.KNELL_WET']
        source += '\n' + ''.join(k + '=' + v + '\n' for k,v in zip(fields,labels))
    else:
        return None
    return (STAMP if path.endswith('.glsl') else STAMP.replace('//','#')) + source


def weave(upstream, sky, out):
    lock = json.loads((HERE.parent/'modrinth.json').read_text(encoding='utf-8'))['makeup']
    if hashlib.sha512(upstream.read_bytes()).hexdigest() != lock['sha512']:
        raise ValueError(f"Expected {lock['file']} from {lock['url']}")
    with zipfile.ZipFile(upstream) as archive:
        files = {name:archive.read(name) for name in archive.namelist() if not name.endswith('/')}
    for name in list(files):
        if name.startswith('shaders/') and name.endswith(('.glsl','.properties','.lang')):
            text = adapt(name[8:], files[name].decode('utf-8-sig').replace('\r\n', '\n'))
            if text is not None:
                files[name] = text.encode('utf-8')
    for key in ('COPYING', 'NOTICE.md'):
        files[key] = (HERE/key).read_bytes().replace(b'\r\n',b'\n')
    files['shaders/textures/knell_overcast.png'] = sky.read_bytes()
    for path in sorted(HERE.glob('*.glsl')):
        files['shaders/knell/'+path.name] = path.read_bytes().replace(b'\r\n',b'\n')
    out.parent.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(out,'w') as archive:
        for name,value in sorted(files.items()):
            info = zipfile.ZipInfo(name,date_time=(2027,1,1,0,0,0))
            info.create_system = 3
            archive.writestr(info,value,compress_type=zipfile.ZIP_DEFLATED)
    print(out.name, hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == '__main__':
    weave(*map(Path,sys.argv[1:]))
