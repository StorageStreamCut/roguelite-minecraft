// Standalone silhouettes. The gradient and facets come from A-R02/marks.js.
const metal = (face, cut='') => '<path fill-rule="evenodd" d="'+face+'"/>' +
  (cut ? '<path fill="var(--incision)" opacity=".68" d="'+cut+'"/>' : '')
module.exports = {
  alias:{ arrows:'volley', dash:'step', hard:'hardened', sanctify:'ground', golden:'gold', crest:'warrior' },
  painted:['battle','banner','bronze','silver','golden','merchant','event','rest','mini','king',
    'arbalest','swift_bow','judge','glass','battle_axe','sword_shield','bleed','rift',
    'guard','rebound','order','chill','wound','breath','might','stride','vital'],
  paths:{
    rose:metal('M50 0 57 37 81 19 63 43 100 50 63 57 81 81 57 63 50 100 43 63 19 81 37 57 0 50 37 43 19 19 43 37Z',
      'M50 0V50L57 37ZM100 50H50L63 57ZM50 100V50L43 63ZM0 50H50L37 43Z'),
    crown:metal('M4 23 32 44 50 10 68 44 96 23 84 70H16ZM18 76H82L80 85H20Z',
      'M50 16V67L33 48ZM9 30 18 64 28 46ZM91 30 72 46 82 64Z'),
    group:metal('M50 9A14 15 0 1 1 49 9ZM23 86V71Q24 47 50 44 76 47 77 71V86ZM17 23A10 11 0 1 1 16 23ZM1 76V66Q2 48 24 48L29 50Q17 58 17 76ZM83 23A10 11 0 1 0 84 23ZM99 76V66Q98 48 76 48L71 50Q83 58 83 76Z'),
    tick:metal('M5 51 18 44 38 62 91 12 96 22 38 86Z'),
    sand:metal('M17 7H83L80 16H20ZM21 20H79L74 35 56 50 74 65 79 80H21L26 65 44 50 26 35ZM17 93H83L80 84H20Z',
      'M32 25H68L63 34 50 43 37 34ZM32 74 50 57 68 74Z'),
    warning:metal('M50 5 98 89H2ZM45 35 47 64H53L55 35ZM45 70H55V80H45Z'),
    lock:metal('M24 42V31A26 26 0 0 1 76 31V42H84V89H16V42ZM35 42H65V31A15 15 0 0 0 35 31ZM47 67A7 7 0 1 1 53 67L54 77H46Z'),
    star:metal('M50 1 61 39 99 50 61 61 50 99 39 61 1 50 39 39Z'),
    pointer:metal('M7 13 50 42 93 13 50 78Z')
  }
}
