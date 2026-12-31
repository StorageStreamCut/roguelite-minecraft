/* Рисунок знаков LastCitadel. Единая сетка 64 × 64. */
const glyphs = {
  star: '<path fill="currentColor" stroke="none" d="M32 1 36 25 52 12 39 28 63 32 39 36 52 52 36 39 32 63 28 39 12 52 25 36 1 32 25 28 12 12 28 25Z"/>',
  crest: '<path d="M6 22 11 25 11 16 15 18 15 12 21 18 21 27 27 27 27 17 32 5 37 17 37 27 43 27 43 18 49 12 49 18 53 16 53 25 58 22 54 34 48 34 48 46 32 59 16 46 16 34 10 34Z"/><path stroke-width="1.5" d="M12 30 18 30 18 24 M52 30 46 30 46 24 M32 15V26M20 33V43L32 53 44 43V33 M25 48V39L32 32 39 39V48"/><path fill="currentColor" stroke="none" d="m32 36 4 7-4 7-4-7z"/>',
  crown: '<path d="m9 44-4-26 14 12 13-21 13 21 14-12-4 26z M11 51H53"/><path stroke-width="1.7" d="m12 30 6 8 4-2 10-16 10 16 4 2 6-8M16 20l5 8M48 20l-5 8"/><path fill="currentColor" d="m32 27 4 6-4 6-4-6z"/>',
  coin: '<circle cx="32" cy="32" r="28" fill="#584122" stroke="#eac279" stroke-width="2.6"/><circle cx="32" cy="32" r="23.7" fill="#231c12" stroke="#d4ae69" stroke-width="2" stroke-dasharray="1.7 2.8"/><path d="m32 10 5 16 12-10-9 13 13 3-13 3 9 13-12-10-5 16-5-16-12 10 9-13-13-3 13-3-9-13 12 10z" fill="#eac476" stroke-width=".7"/><path d="m32 21 6 11-6 11-6-11z" fill="#72522a" stroke="none"/>',
  skull: '<path d="M21 57v-9l-10-4 1-10-3-8C9 13 20 6 32 6s23 7 23 20l-3 8 1 10-10 4v9zM28 52v5m8-5v5"/><path fill="currentColor" stroke="none" d="M17 25 29 30Q28 40 20 36T17 25M47 25 35 30Q36 40 44 36T47 25M32 37l4 8h-8z"/>',
  soul: '<path d="M32 58C15 58 8 43 15 30c1 7 7 8 9 7-7-17 10-17 11-32 19 14-1 26 11 32 4-3 5-7 4-12 15 22-4 33-18 33Z"/><path d="M34 29c1 10-19 18-2 28 16-3 9-17 2-28Z" fill="currentColor" stroke-width="1"/>',
  eye: '<path d="M3 32C21 9 43 9 61 32 43 55 21 55 3 32Z"/><circle cx="32" cy="32" r="10"/><path fill="currentColor" d="m32 26 3 6-3 6-3-6z"/>',
  sand: '<path d="M13 6H51M13 58H51M18 7V17Q18 23 29 32 18 41 18 47V57M46 7V17Q46 23 35 32 46 41 46 47V57"/><path fill="currentColor" stroke="none" d="M22 18H42L32 28ZM21 53 32 43 43 53Z"/>',
  tick: '<path d="m7 33 16 16L57 13" stroke-width="5"/><path d="m18 27 6 6 22-20" stroke-width="1.6"/>',
  lock: '<path d="M15 27H49V54H15ZM21 26V17a11 11 0 0122 0V26M32 39V45"/><circle cx="32" cy="38" r="3" fill="currentColor"/>',
  warning: '<path d="M32 4 60 32 32 60 4 32Z M32 17V36M32 42V47" stroke-width="4"/>',
  plus: '<path d="M32 12V52M12 32H52" stroke-width="3.5"/>',
  target: '<circle cx="32" cy="32" r="20"/><circle cx="32" cy="32" r="11" stroke-width="2"/><path d="M32 2V20M32 44V62M2 32H20M44 32H62"/><circle cx="32" cy="32" r="3" fill="currentColor"/>',
  swords: '<path d="M7 6 18 10 45 38 38 45 10 18ZM31 52 52 31M44 44 56 56M53 59 59 53 M25 44 12 57M7 54 12 59 M12 31 33 52 M37 23 46 12 58 6 54 18 43 29M21 34 17 38 25 46 29 42"/><path d="m14 14 27 27" stroke-width="1.4"/>',
  chest: '<path d="M7 29V21Q7 13 17 13H47Q57 13 57 21V29ZM8 29V51H56V29M16 14V50M48 14V50"/><path fill="#161819" d="M26 26H38V36L32 41 26 36Z"/>',
  scales: '<path d="M32 6V51M16 56 32 49 48 56ZM6 16H58M15 17 5 38H25ZM49 17 39 38H59ZM5 38Q15 53 25 38M39 38Q49 53 59 38"/><path fill="currentColor" d="m32 6 5 8-5 8-5-8z"/>',
  fire: '<path d="M23 41C3 23 29 18 24 31 43 20 28 10 35 4 58 26 51 41 36 41 M12 56 53 44 M11 44 52 56"/><path fill="currentColor" d="M30 42c-3-5-2-9 5-15 3 7 5 12-5 15z"/>',
  mirror: '<path d="M32 3 53 28 32 57 11 28ZM32 15 43 28 32 44 21 28ZM4 28H20M44 28H60M32 0V16M32 44V64"/>',
  arrow: '<path d="M8 56 53 11M32 16 46 17 48 31 60 4ZM6 42 21 27 20 40 7 52ZM22 58 37 43 24 44 12 56Z"/>',
  fan: '<g stroke-width="2.4"><path d="M32 53V12M13 24 40 54M51 24 24 54"/><path fill="currentColor" stroke="none" d="M32 3 25 20 32 16 39 20ZM3 12 10 31 14 25 21 22ZM61 12 54 31 50 25 43 22Z M27 44 32 49 37 44V54L32 61 27 54Z"/><path stroke-width="1.3" d="M5 33Q31 54 59 33M13 14Q32 37 51 14M17 58 26 49M47 58 38 49"/></g>',
  wind: '<path d="M7 45Q45 57 55 23C47 13 40 11 31 18L13 34 31 30 21 39 37 35M17 40 2 41M12 53H34M25 25 5 27"/><path d="M47 13Q41-1 29 13L23 22M51 30 45 48 52 43 42 58 57 48" stroke-width="2"/>',
  bow: '<path d="M12 55C20 52 18 41 25 37C27 26 36 24 40 23C49 19 54 14 55 7L12 55ZM13 55 20 22 55 7M7 9 57 57M57 57 54 42 49 49 42 54Z"/>',
  spark: '<path d="m32 3 6 19 14-9-7 14 17 5-17 5 7 14-14-9-6 19-6-19-14 9 7-14L2 32l17-5-7-14 14 9z"/><path fill="currentColor" d="m32 21 5 11-5 11-5-11Z"/>',
  shield: '<path d="M7 13 32 5 57 13 54 32Q52 47 32 59 12 47 10 32ZM15 18 32 12 49 18 46 33Q45 41 32 50 19 41 18 33ZM32 12V50M18 27H46"/>',
  snow: '<path d="M32 3V61M7 18 57 46M7 46 57 18M22 10 32 20 42 10M22 54 32 44 42 54M8 30 22 26 18 12M46 12 42 26 56 30M8 34 22 38 18 52M46 52 42 38 56 34"/>',
  meteor: '<path d="M4 42Q4 54 19 58 32 60 39 45L59 6 32 28 37 14Q6 29 4 42ZM48 5 14 26M59 20 46 40"/><circle cx="20" cy="42" r="9"/>',
  sun: '<path d="M32 2V15M32 49V62M2 32H15M49 32H62M11 11 20 20M44 44 53 53M53 11 44 20M20 44 11 53"/><circle cx="32" cy="32" r="13"/><path d="m32 24 5 8-5 8-5-8z" fill="currentColor"/>',
  horn: '<path d="M7 50 21 57 32 49C45 42 45 26 57 10Q41 4 27 17C15 26 22 38 7 50ZM21 28 44 34M19 36 40 42M27 16 48 24M34 19 39 10M26 45 31 53"/>',
  group: '<circle cx="32" cy="19" r="10"/><path d="M15 53V48a17 15 0 0 1 34 0V53ZM14 18a8 8 0 0 0 2 16Q4 35 4 48H10M50 18a8 8 0 0 1-2 16Q60 35 60 48H54"/>',
  way: '<path d="M11 45 22 20 40 29 55 10M40 29 53 50"/><g fill="#121619"><circle cx="11" cy="45" r="6"/><circle cx="22" cy="20" r="5"/><circle cx="40" cy="29" r="6"/><circle cx="55" cy="10" r="4"/><circle cx="53" cy="50" r="5"/></g>',
  pin: '<path d="M32 7 53 32 32 57 11 32Z"/><path fill="currentColor" stroke="none" d="M32 15 36 28 45 32 36 36 32 49 28 36 19 32 28 28Z"/>'
}

function icon(id, size = 28, classes = '') {
  return `<svg class="icon ${classes}" width="${size}" height="${size}" viewBox="0 0 64 64"
      aria-hidden="true" fill="none" stroke="currentColor" stroke-width="3"
      stroke-linecap="round" stroke-linejoin="round">${glyphs[id]}</svg>`
}

// Тонкая насечка на дисках, в астролябии карты и над наградой.
function orbit(size, divisions = 72, classes = '') {
  let marks = ''
  for (let i = 0; i < divisions; i++) {
    const major = i % (divisions / 8) === 0
    marks += `<path transform="rotate(${360 * i / divisions} 50 50)" d="M50 3v${major ? 5 : i%2 ? 1.8 : 3}" stroke-width="${major ? 1 : .55}"/>`
  }
  return `<svg class="orbit ${classes}" viewBox="0 0 100 100" width="${size}" height="${size}" aria-hidden="true"
     fill="none" stroke="currentColor"><circle cx="50" cy="50" r="47.7" stroke-width=".65"/>
     <circle cx="50" cy="50" r="43" stroke-width=".5"/>${marks}</svg>`
}

function rule(width = 240) {
  return `<span class="rule" style="width:${width}px"><i></i>${icon('star',18)}<i></i></span>`
}
function corners() {
  return [0,1,2,3].map(q => `<svg viewBox="0 0 94 94" class="corner edge${q}" aria-hidden="true" stroke="currentColor" fill="none">
    <path d="M2 84V2H84M8 61V21L21 8H61M5 32L13 24 13 13 24 13 32 5"/>
    <path d="m2 2 8 2-6 6zm1 48 3 5-3 7-3-7zM50 3l5-3 7 3-7 3Z" fill="currentColor" stroke="none"/>
    <path d="M7 40Q22 34 23 18Q38 18 45 7M18 39Q32 30 33 17" stroke-width=".9"/>
  </svg>`).join('')
}
function portrait(role) {
  return `<span class="portrait ${role}" aria-hidden="true"></span>`
}
function gear(id) {
  return `<span class="gear ${id}" aria-hidden="true"></span>`
}
function seal(mark, size) {
  return `<span class="seal" style="width:${size}px;height:${size}px">${orbit(size)}${icon(mark, Math.round(size*.55))}</span>`
}
