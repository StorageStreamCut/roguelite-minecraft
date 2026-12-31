/* Только рисунки макета. Порядок ячеек слева направо, сверху вниз. */
const cells = new Map()
for (const [file, names] of Object.entries({
  rites:  ['clear','siege','ritual','rift'],
  chests: ['bronze','silver','gold','merchant'],
  fate:   ['rest','event','mini','king'],
  skills: ['ram','bastion','battle','banner'],
  crests: ['warrior','ranger','mage','priest','sword_shield','battle_axe'],
  relics: ['coin','hard','strength','bleed'],
  rims:   ['brass','compass','patina','thorns'],
  wares:  ['arbalest','swift_bow','judge','glass'],
  talents:['arrows','dash','hunt', 'meteor','ice','charge', 'smite','sanctify','grace'],
  treasures:['guard','rebound','order', 'chill','wound','breath', 'might','stride','vital']
})) {
  const rows = names.length === 9 ? 3 : 2
  const columns = names.length / rows
  names.forEach((name, i) => cells.set(name, {
    file, columns, rows, x:(i % columns)*100/(columns - 1), y:Math.floor(i / columns)*100/(rows-1)
  }))
}

function paint(name) {
  const {file,columns,rows,x,y} = cells.get(name)
  return `<i class="paint ${file} ${name}" aria-hidden="true"
    style="background-size:${columns*100}% ${rows*100}%;background-position:${x}% ${y}%"></i>`
}

function medal(name, rim = 'brass') {
  return `<span class="medal" aria-hidden="true">
    <i class="picture">${paint(name)}</i>${paint(rim)}
  </span>`
}

function coins(amount) {
  return `<span class="money" aria-label="Общий кошелёк, ${amount} монет">
    <i>${paint('coin')}</i>${amount}</span>`
}

/* Деления астролябии из V1. Ритм малых штрихов не участвует в таймерах. */
function dial(count, major, length) {
  return Array.from({length:count}, (_,i) =>
    `<path d="M0 -100v${i%major === 0 ? length : length*.4}" transform="rotate(${i*360/count})"/>`).join('')
}

function compass() {
  const points = [0,45,90,135,180,225,270,315].map((turn, i) =>
    `<g transform="rotate(${turn}) scale(${i%2 ? .54 : 1})">
      <path d="M0 -98L-12 -13 0 0 12 -13Z" fill="#171c1d" stroke="#d3b781" stroke-width="2"/>
      <path d="M0 -98L-12 -13 0 0Z" fill="#d9b880"/>
    </g>`).join('')
  return `<svg viewBox="-110 -110 220 220" class="compass-rose" aria-hidden="true">
    <g fill="none" stroke="#cdaf79">
      <circle r="88" stroke-width="1.5"/><circle r="71"/>
      <g transform="scale(.86)" stroke-width="2">${dial(72,3,14)}</g>
      <circle r="54" stroke-width="1.6"/>
    </g>${points}
    <circle r="12" stroke="#dcc394" stroke-width="3" fill="#191b1a"/>
    <circle r="5" fill="#eed5a3"/>
  </svg>`
}
