import {chart} from './sky.mjs'
import {stone} from './stone.mjs'
import {metal} from './metal.mjs'
import {cloth} from './cloth.mjs'
import {glasswork} from './glass.mjs'
import {lamps} from './lamps.mjs'
import {legend} from './tiles.mjs'

export function finishes(){
  stone()
  metal()
  cloth()
  glasswork()
  lamps()
  chart()
  legend()
}
