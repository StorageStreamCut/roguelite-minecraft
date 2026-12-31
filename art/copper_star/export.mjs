// node art/copper_star/export.mjs [optional-swatches.png]
import { assets, publish } from './pixels.mjs'
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs'
import { dirname } from 'node:path'

const names = {
  ashlar: ['Bastion ashlar', 'Кладка бастиона'],
  slate: ['Midnight shingles', 'Полуночная черепица'],
  patina: ['Verdigris shingles', 'Медная черепица с патиной'],
  flagstone: ['Worn flagstone', 'Тёртый плитняк'],
  clinker: ['Hearth brick', 'Печной кирпич'],
  limewash: ['Ochre limewash', 'Охристая штукатурка'],
  brace: ['Cross-braced daub', 'Расшивка фахверка'],
  wainscot: ['Enamel wainscot', 'Панель с эмалью'],
  boards: ['Alehouse boards', 'Дубовые половицы'],
  beam: ['Adzed oak beam', 'Тёсаная дубовая балка'],
  strap: ['Banded oak', 'Окованный дуб'],
  carving: ['Carved coffer', 'Резной кессон'],
  lens: ['Amber bullseyes', 'Янтарное стекло'],
  leaded: ['Evening glass', 'Сумеречный переплёт'],
  kiln: ['Sea-glaze stove tiles', 'Бирюзовые изразцы'],
  vine: ['Gilt hop frieze', 'Золочёный хмель'],
  embers: ['Pierced copper light', 'Светильник из просечной меди'],
  russet: ['Copper beech leaves', 'Медная листва бука'],
  honey: ['Sunlit beech leaves', 'Золотая листва бука'],
  cask: ['Cooper’s panel', 'Панель бондаря'],
  cupboard: ['Cellar shelves', 'Полки погреба'],
  star: ['Copper Star inlay', 'Инкрустация «Медная звезда»'],
  hearthrug: ['Madder weave', 'Мареновый ковёр'],
  selvedge: ['Border of stars', 'Звёздная кайма']
}
const languages = ['en_us','ru_ru'].map(key=>{
  const file=assets+'lang/'+key+'.json'
  return {file,json:JSON.parse(readFileSync(file,'utf8'))}
})
function write(path,data) {
  path=assets+path+'.json'
  mkdirSync(dirname(path),{recursive:true})
  writeFileSync(path,JSON.stringify(data,null,2)+'\n')
}
function add(key,variants,parent='inn/'+key) {
  const id='inn_'+key
  write('blockstates/'+id, {variants})
  write('models/item/'+id,{parent:'lastcitadel:block/'+parent})
  languages.forEach(({json},i)=>{json['block.lastcitadel.'+id]=names[key][i]})
}
function model(key,parent,textures) {
  write('models/block/inn/'+key,{parent:'minecraft:block/'+parent,textures})
}
const sprite=k=>'lastcitadel:block/inn/'+k
const state=(key,x=0,y=0,lock=false)=>({
  model:sprite(key), ...(x?{x}:{}), ...(y?{y}:{}), ...(lock?{uvlock:true}:{})
})
function trim(key) {
  const tex={bottom:sprite(key==='ashlar'?'ashlar0':key)}
  tex.side=tex.top=tex.bottom
  const slab=key+'_slab', stairs=key+'_stairs'
  const variations={
    ashlar:['Bastion slab','Плита бастиона','Bastion stairs','Ступени бастиона'],
    slate:['Midnight eaves','Полуночный карниз','Midnight roof slope','Скат полуночной кровли'],
    patina:['Verdigris eaves','Карниз с патиной','Verdigris roof slope','Скат кровли с патиной']
  }[key]
  names[slab]=variations.slice(0,2)
  names[stairs]=variations.slice(2)
  model(slab,'slab',tex);model(slab+'_top','slab_top',tex)
  add(slab,{'type=bottom':state(slab),'type=top':state(slab+'_top'),'type=double':state(key==='ashlar'?'ashlar0':key)})
  for (const shape of ['','inner_','outer_'])
    model(stairs+(shape?'_'+shape.slice(0,-1):''),shape+'stairs',tex)
  const variants={}
  const facing=['east','south','west','north']
  for(const d of facing) for(const half of ['bottom','top']) {
    for(const shape of ['straight','inner_left','inner_right','outer_left','outer_right']) {
      const suffix=shape==='straight'?'':'_'+shape.split('_')[0]
      const x=half==='top'?180:0
      let y=90*facing.indexOf(d)
      if(shape.endsWith('left'))y-=90
      if(suffix&&x)y+=90
      y=(360+y)%360
      variants['facing='+d+',half='+half+',shape='+shape]=state(stairs+suffix,x,y,!!(x||y))
    }
  }
  add(stairs,variants)
}
publish()
for(const key of Object.keys(names)) {
  if(key==='beam') {
    const tex={end:sprite('end'),side:sprite('beam')}
    model(key,'cube_column',tex)
    model(key+'_side','cube_column_horizontal',tex)
    add(key,{'axis=x':state('beam_side',90,90),'axis=y':state('beam'),'axis=z':state('beam_side',90)})
  } else if(['russet','honey'].includes(key)) {
    write('models/block/inn/'+key, {
      parent:'minecraft:block/cube_all', render_type:'minecraft:cutout_mipped',
      textures:{all:sprite(key)}
    })
    add(key,{'':[0,90,180,270].map(y=>state(key,0,y))})
  } else if(['ashlar','flagstone','boards','clinker','limewash'].includes(key)) {
    const versions=[0,1,2].map(n=>key+n)
    for(const v of versions) model(v,'cube_all',{all:sprite(v)})
    add(key,{'':versions.map(k=>state(k))},'inn/'+versions[0])
  } else {
    if(['cask','cupboard','wainscot','brace','strap','lens','leaded','vine'].includes(key))
      model(key,'cube_column',{side:sprite(key),end:sprite('boards2')})
    else model(key,'cube_all',{all:sprite(key)})
    add(key,{'':state(key)})
  }
}
for(const key of ['ashlar','slate','patina'])trim(key)
for(const {file,json} of languages) writeFileSync(file,JSON.stringify(json,null,2)+'\n')
console.log(Object.keys(names).length+' registered materials and matching items')
