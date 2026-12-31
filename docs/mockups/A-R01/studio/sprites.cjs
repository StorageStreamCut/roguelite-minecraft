/* node studio/sprites.cjs <папка PNG из Blender>. Фигуры, витрина, сетка предметов и плитка матовой стали. */
const sharp=require('sharp')
const path=require('node:path')
const png=s=>path.join(process.argv[2],s+'.png')
const art=s=>path.join(__dirname,'../art/',s+'.webp')
async function sheet(tiles,size,cols){
  const layers=await Promise.all(tiles.map(async(key,i)=>({
    input:await sharp(png(key)).resize(size,size).png().toBuffer(),
    left:(i%cols)*size,top:Math.floor(i/cols)*size
  })))
  return sharp({create:{width:size*cols,height:size*Math.ceil(tiles.length/cols),channels:4,background:'#00000000'}})
      .composite(layers).webp({quality:95,alphaQuality:100,effort:6})
}
async function forge(){
  await (await sheet(['warrior','ranger','mage','priest'],776,2)).toFile(art('heroes'))
  await (await sheet(['arbalest','swift_bow','battle_axe','sword_shield','short_bow','dagger','staff','wand'],344,4)).toFile(art('items'))
  await sharp(png('stall')).webp({quality:93,alphaQuality:100,effort:6}).toFile(art('stall'))
  const side=512
  const pixels=Buffer.alloc(side*side*3)
  let seed=161
  function noise(){seed=(1664525*seed+1013904223)>>>0;return seed/4294967296-.5}
  for(let y=0;y<side;y++){
    let streak=0
    const light=noise()*2
    for(let x=0;x<side;x++){
      streak=streak*.94+noise()*3.6
      const value=25+light+streak+noise()*15+noise()*9
      const j=3*(y*side+x)
      pixels[j]=value
      pixels[j+1]=value+4
      pixels[j+2]=value+6
    }
  }
  await sharp(pixels,{raw:{width:side,height:side,channels:3}}).webp({quality:94}).toFile(art('iron'))
}
forge()
