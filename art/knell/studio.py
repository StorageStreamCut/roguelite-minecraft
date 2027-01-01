"""Start a new 1.21.1 Creative workspace. Only the game itself writes chunks and captures NBT."""
from pathlib import Path
import argparse
import re
import shutil
import zipfile

import nbtlib as n

from desk import DIR, ROOT, ROUTE, minimum, record, xyz, TURNS

NAME='LastCitadel-BR02-Streets'
WORK=ROOT/'.tools/br02'
WORLD=DIR/'world'/NAME
PACK=NAME+'-1.0.zip'
SKY='KnellSky'
ALL=[r['key'] for r in ROUTE]


def pack(path):
    # Textures in the JAR are frame zero. Apply animation strips last.
    base=ROOT/'src/main/resources'
    textures=base/'assets/lastcitadel/textures/block/knell'
    content={p.relative_to(base).as_posix():p for p in textures.glob('*.png')}
    content.update({p.relative_to(DIR/'pack').as_posix():p for p in (DIR/'pack').rglob('*') if p.is_file()})
    path.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(path,'x',zipfile.ZIP_DEFLATED) as out:
        for key,p in sorted(content.items()):
            item=zipfile.ZipInfo(key,date_time=(2026,1,1,0,0,0))
            out.writestr(item,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED)


def new_world(path):
    path.mkdir(parents=True)
    dims=n.Compound()
    for key in ('the_nether','the_end'):
        biome_source=n.Compound(type=n.String('minecraft:the_end')) if key=='the_end' else n.Compound(
            type=n.String('minecraft:multi_noise'),preset=n.String('minecraft:nether'))
        kind='minecraft:'+key
        dims[kind]=n.Compound(type=n.String(kind), generator=n.Compound(
            type=n.String('minecraft:noise'),settings=n.String('minecraft:'+key[4:]),biome_source=biome_source))
    layers=[('bedrock',1),('stone',132),('gravel',1),('water',6)]  # y=-64..75
    settings=n.Compound(features=n.Byte(0),lakes=n.Byte(0),biome=n.String('lastcitadel:knell_ash'),
                        structure_overrides=n.List[n.String](),
                        layers=n.List[n.Compound]([n.Compound(block=n.String('minecraft:'+b),height=n.Int(h))
                                                 for b,h in layers]))
    dims['minecraft:overworld']=n.Compound(type=n.String('minecraft:overworld'),
                                          generator=n.Compound(type=n.String('minecraft:flat'),settings=settings))
    rules={k:n.String('false') for k in ('doDaylightCycle','doMobSpawning','doWeatherCycle','doFireTick',
                                          'doTileDrops','doEntityDrops','doTraderSpawning','doPatrolSpawning',
                                          'doInsomnia','sendCommandFeedback','announceAdvancements','mobGriefing')}
    rules.update(randomTickSpeed=n.String('0'),spawnRadius=n.String('0'))
    data=n.Compound(DataVersion=n.Int(3955),version=n.Int(19133),LevelName=n.String(NAME),
        Version=n.Compound(Name=n.String('1.21.1'),Id=n.Int(3955),Series=n.String('main'),Snapshot=n.Byte(0)),
        DataPacks=n.Compound(Enabled=n.List[n.String](['vanilla','mod_data','file/'+SKY]),
                             Disabled=n.List[n.String](['bundle','trade_rebalance'])),
        WorldGenSettings=n.Compound(dimensions=dims,seed=n.Long(990120712),bonus_chest=n.Byte(0),
                                    generate_features=n.Byte(0)),
        DragonFight=n.Compound(NeedsStateScanning=n.Byte(1),DragonKilled=n.Byte(0),PreviouslyKilled=n.Byte(0)),
        GameType=n.Int(1),Difficulty=n.Byte(0),initialized=n.Byte(1),allowCommands=n.Byte(1),
        Time=n.Long(0),DayTime=n.Long(11950),SpawnX=n.Int(-55),SpawnY=n.Int(84),SpawnZ=n.Int(47),
        SpawnAngle=n.Float(180),GameRules=n.Compound(rules),confirmedExperimentalSettings=n.Byte(1),
        forgeLifecycle=n.String('experimental'),WasModded=n.Byte(1))
    shutil.copytree(DIR/'sky',path/'datapacks'/SKY)
    n.File({'Data':data},gzipped=True).save(path/'level.dat')


def prepare(args):
    if not re.fullmatch('[a-z0-9_-]+',args.session):
        raise ValueError('Specify a new short session name')
    root=WORK/args.session
    sheets=args.sheets or ALL
    rooms=[r for r in ROUTE if r['key'] in sheets]
    scripts=[]
    exports=[]
    if args.mode=='paint':
        # Extend an existing Creative export without replaying the earlier building work.
        for r in ROUTE:
            if r['key'] in args.restore:
                if r['key'] in sheets:
                    raise ValueError(f"Choose either paint or restore for {r['key']}")
                scripts.append('place template lastcitadel:kingdom/knell_'+r['key']+' '+xyz(minimum(r)))
        scripts+=record(sheets)
        exports=['knell_'+r['key']+' '+xyz(minimum(r)) for r in rooms]
    elif args.mode=='join':
        # Read only exported NBT through the Minecraft resource loader.
        for r in rooms:
            scripts.append('place template lastcitadel:kingdom/knell_'+r['key']+' '+xyz(minimum(r)))
    elif args.mode=='turn':
        # The same two NBTs rotated clockwise, without their neighbours.
        # Scales EAST moves to SOUTH. Spillway WEST moves to NORTH.
        scripts=['place template lastcitadel:kingdom/knell_scales 27 76 -55 '+TURNS[1],
                 'place template lastcitadel:kingdom/knell_spillway 27 76 0 '+TURNS[1]]
    views=(DIR/'views'/(args.views+'.shots')).read_text(encoding='utf-8')
    path=root/'saves'/NAME
    root.mkdir(exist_ok=False,parents=True)
    if args.mode=='photos':
        # The published world has its own resources.zip. Select the pack once via the
        # studio profile so --still can also photograph just the static JAR materials.
        shutil.copytree(WORLD, path, ignore=shutil.ignore_patterns('resources.zip'))
    else:
        new_world(path)
    if not args.still:
        pack(root/'resourcepacks'/PACK)
    for name,lines in (('paper.mcfunction',scripts),('exports.txt',exports)):
        (root/name).write_text(''.join(line+'\n' for line in lines),encoding='utf-8')
    (root/'views.shots').write_text(views,encoding='utf-8')
    print(root,args.mode,len(scripts),'lines')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('session')
    cli.add_argument('views')
    cli.add_argument('--mode',choices=('paint','photos','join','turn'),default='paint')
    cli.add_argument('--sheets',nargs='+',choices=ALL)
    cli.add_argument('--restore',nargs='+',choices=ALL,default=[],help='Place earlier exports unchanged before painting new sheets')
    cli.add_argument('--still',action='store_true')
    prepare(cli.parse_args())
