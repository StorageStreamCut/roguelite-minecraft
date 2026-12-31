/* Рисунок знаков LastCitadel. Единая сетка 64 × 64. */
const glyphs = {
  crest: '<path d="M6 22 11 25 11 16 15 18 15 12 21 18 21 27 27 27 27 17 32 5 37 17 37 27 43 27 43 18 49 12 49 18 53 16 53 25 58 22 54 34 48 34 48 46 32 59 16 46 16 34 10 34Z"/><path stroke-width="1.5" d="M12 30 18 30 18 24 M52 30 46 30 46 24 M32 15V26M20 33V43L32 53 44 43V33 M25 48V39L32 32 39 39V48"/><path fill="currentColor" stroke="none" d="m32 36 4 7-4 7-4-7z"/>',
  crown: '<path d="m9 44-4-26 14 12 13-21 13 21 14-12-4 26z M11 51H53"/><path stroke-width="1.7" d="m12 30 6 8 4-2 10-16 10 16 4 2 6-8M16 20l5 8M48 20l-5 8"/><path fill="currentColor" d="m32 27 4 6-4 6-4-6z"/>',
  skull: '<path d="M21 57v-9l-10-4 1-10-3-8C9 13 20 6 32 6s23 7 23 20l-3 8 1 10-10 4v9zM28 52v5m8-5v5"/><path fill="currentColor" stroke="none" d="M17 25 29 30Q28 40 20 36T17 25M47 25 35 30Q36 40 44 36T47 25M32 37l4 8h-8z"/>',
  soul: '<path d="M32 58C15 58 8 43 15 30c1 7 7 8 9 7-7-17 10-17 11-32 19 14-1 26 11 32 4-3 5-7 4-12 15 22-4 33-18 33Z"/><path d="M34 29c1 10-19 18-2 28 16-3 9-17 2-28Z" fill="currentColor" stroke-width="1"/>',
  eye: '<path d="M3 32C21 9 43 9 61 32 43 55 21 55 3 32Z"/><circle cx="32" cy="32" r="10"/><path fill="currentColor" d="m32 26 3 6-3 6-3-6z"/>',
  sand: '<path d="M13 6H51M13 58H51M18 7V17Q18 23 29 32 18 41 18 47V57M46 7V17Q46 23 35 32 46 41 46 47V57"/><path fill="currentColor" stroke="none" d="M22 18H42L32 28ZM21 53 32 43 43 53Z"/>',
  tick: '<path d="m7 33 16 16L57 13" stroke-width="5"/><path d="m18 27 6 6 22-20" stroke-width="1.6"/>',
  lock: '<path d="M15 27H49V54H15ZM21 26V17a11 11 0 0122 0V26M32 39V45"/><circle cx="32" cy="38" r="3" fill="currentColor"/>',
  warning: '<path d="M32 4 60 32 32 60 4 32Z M32 17V36M32 42V47" stroke-width="4"/>',
  plus: '<path d="M32 12V52M12 32H52" stroke-width="3.5"/>',
  scales: '<path d="M32 6V51M16 56 32 49 48 56ZM6 16H58M15 17 5 38H25ZM49 17 39 38H59ZM5 38Q15 53 25 38M39 38Q49 53 59 38"/><path fill="currentColor" d="m32 6 5 8-5 8-5-8z"/>',
  group: '<circle cx="32" cy="19" r="10"/><path d="M15 53V48a17 15 0 0 1 34 0V53ZM14 18a8 8 0 0 0 2 16Q4 35 4 48H10M50 18a8 8 0 0 1-2 16Q60 35 60 48H54"/>',
  way: '<path d="M11 45 22 20 40 29 55 10M40 29 53 50"/><g fill="#121619"><circle cx="11" cy="45" r="6"/><circle cx="22" cy="20" r="5"/><circle cx="40" cy="29" r="6"/><circle cx="55" cy="10" r="4"/><circle cx="53" cy="50" r="5"/></g>',
  pin: '<path d="M32 7 53 32 32 57 11 32Z"/><path fill="currentColor" stroke="none" d="M32 15 36 28 45 32 36 36 32 49 28 36 19 32 28 28Z"/>'
}

function icon(id, size = 28, classes = '') {
  return `<svg class="icon ${classes}" width="${size}" height="${size}" viewBox="0 0 64 64"
      aria-hidden="true" fill="none" stroke="currentColor" stroke-width="3.3"
      stroke-linecap="round" stroke-linejoin="round">${glyphs[id]}</svg>`
}

const equipment = ['arbalest','swift_bow','battle_axe','sword_shield','short_bow','dagger','staff','wand']
function art(id, size=48, kind='mark') {
  const sprite = kind==='mark'?[tiles,8,5]:kind==='gear'?[equipment,4,2]:[['warrior','ranger','mage','priest'],2,2]
  const [list,cols,rows] = sprite, index=list.indexOf(id)
  if(index<0)throw new Error('В атласе отсутствует '+id)
  const x = (index%cols)*100/(cols-1), y = Math.floor(index/cols)*100/(rows-1)
  return `<i class="art ${kind}" data-art="${id}" aria-hidden="true"
     style="width:${size}px;height:${size}px;background-position:${x}% ${y}%"></i>`
}
const gear=(id,size)=>art(id,size,'gear')
const actor=(id,size)=>art(id,size,'actor')
const rule=(width=150)=>`<i class="rule" style="width:${width}px"></i>`
const cash=(n,size=28)=>`<span class="currency">${art('coin',size)}${n}</span>`
const wallet=n=>`<div class="wallet"><span>Общий кошелёк</span>${cash(n,33)}</div>`
const heading=(label,title)=>`<header class="title">
  <div class="eyebrow">${label}</div><h1>${title}</h1></header>`
const centered=(label,title)=>`<header class="centerTitle">
  <div class="eyebrow">${label}</div><h1>${title}</h1></header>`
function action(label,state='',mark='') {
  return `<div class="action ${state}">${mark?icon(mark,25):''}${label}</div>`
}
function footer(keys,note=''){
  return `<div class="footer">${keys.map(([key,label]) =>
    `<span><kbd>${key}</kbd>${label}</span>`).join('')}${note?`<span class="last">${note}</span>`:''}</div>`
}
