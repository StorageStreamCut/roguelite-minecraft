// Tidewatch sky. Hand-picked lunar features, layered sea haze and a seeded star field.
// Node >= 22. No external images, libraries, profile dependencies or game files.
import { deflateSync, crc32 } from 'node:zlib';
import { mkdirSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, resolve } from 'node:path';

const WIDTH = 4096, HEIGHT = 1152, rad = Math.PI / 180;
const moon = { bearing: -29, elevation: 31, radius: 4.12 };
const pixels = new Float32Array(WIDTH * HEIGHT * 3);
const clamp = t => Math.max(0, Math.min(1, t));
const smooth = (a, b, x) => {
    const t = clamp((x - a) / (b - a));
    return t * t * (3 - 2 * t);
};
const gaussian = r2 => Math.exp(-r2);
const lerp = (a, b, t) => a + t * (b - a);
let seed = 0x4a2966b;
const rand = () => ((seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296);
const grain = Float32Array.from({ length: 512 ** 2 }, rand);
const tap = (x, y) => grain[(x & 511) + (y & 511) * 512];
function noise(x, y) {
    const i = Math.floor(x), j = Math.floor(y);
    const u = smooth(0, 1, x - i), v = smooth(0, 1, y - j);
    return lerp(lerp(tap(i,j), tap(i+1,j), u), lerp(tap(i,j+1), tap(i+1,j+1), u), v);
}
function wisps(x, y) {
    let v = 0;
    for (let i = 0, w = .52; i < 5; i++, w *= .5) {
        v += w * noise(x, y);
        [x, y] = [1.73 * x + 1.07 * y + 100, -1.07 * x + 1.73 * y - 50];
    }
    return v;
}

// Carve the basalt basins by hand. Slightly stepped edges fit the painted stone and copper in town.
const seas = [[-.54,-.22,.31,.34],[-.18,-.42,.25,.23],[-.38,.13,.18,.33],[-.22,.31,.22,.11],
    [.33,-.26,.21,.23],[.5,.04,.16,.18],[.6,-.39,.12,.1],[.21,.12,.13,.11],[.67,.22,.12,.09]];
const pits = [[.1,.64,.088],[-.38,-.04,.113],[-.17,-.55,.064],[.49,.34,.075],
    [-.11,.06,.044],[-.67,.34,.051],[.55,-.56,.082],[-.46,.63,.03]];
for (let i = 0; i < 105; i++) {
    const x = rand() * 2 - 1, y = rand() * 2 - 1;
    if (x*x + y*y < .94) pits.push([x, y, .016 + .036 * rand() ** 3]);
}
function lunar(u, v) {
    const x = Math.round(u * 39) / 39, y = Math.round(v * 39) / 39;
    const r2 = x*x + y*y;
    const z = Math.sqrt(Math.max(0, 1-r2));
    const a = wisps(x*9 + 14, y*9 + 55) - .5, b = noise(x*35,y*35) - .5;
    let maria = 0, craters = 0;
    for (const [cx,cy,w,h] of seas) {
        const d = ((x-cx+.15*a)/w)**2 + ((y-cy+.28*a)/h)**2;
        maria = Math.max(maria, 1-smooth(.6, 1.25, d + b*.6 + .8*a));
    }
    for (const [cx,cy,r] of pits) {
        const dx = (x-cx) / r, dy = (y-cy) / r, d = Math.sqrt(dx*dx+dy*dy);
        craters += 24*gaussian(12*(d-1)**2) - (23+15*dy)*gaussian(2*d*d);
    }
    const rays = Math.atan2(y-.64,x-.1);
    const ejecta = (8 + 14 * Math.max(0, Math.cos(13*rays+.4*Math.sin(29*rays)))**12)
        * gaussian(3*((x-.1)**2 + (y-.64)**2));
    const rock = 214 + 24*z + 63*a + 18*b - maria*52 + craters + ejecta;
    const edge = smooth(.90,1,r2);
    return lerp(rock * (.89+.11*smooth(-.23,.20,z-.42*x-.16*y)), 243, edge);
}

function paint() {
    const cm = Math.cos(moon.elevation*rad), sm = Math.sin(moon.elevation*rad), mr = moon.radius * rad;
    for (let j = 0; j < HEIGHT; j++) {
        const lat = (90 - (j+.5) * 360 / WIDTH) * rad;
        const s = Math.sin(lat), c = Math.cos(lat), y = Math.max(0, s);
        const horizon = 19 * Math.exp(-7 * y) + 8 * Math.exp(-2.4 * y);
        const visible = smooth(.005,.15,s)*smooth(1,.7,s);
        for (let i = 0; i < WIDTH; i++) {
            const lon = ((i+.5) * 360 / WIDTH - 180) * rad;
            const a = lon - moon.bearing * rad, ca = Math.cos(a);
            const X = Math.sin(lon)*c, Z = -Math.cos(lon)*c;
            const d = Math.sqrt(Math.max(0,2 - 2 * (s * sm + c * ca * cm))) / mr;
            // Keep cloud structure off the horizon seam and zenith.
            const curl = noise(3*X+Z, 5*Z + 3*s) - .5;
            const sheet = visible * smooth(.46,.79, wisps(7*X - 4*Z + curl, 30*s + 3*Z + 2.8*curl));
            const band = .63*X - .54*Z - .55*s + .32*curl;
            const dust = wisps(21*X+15*s, 20*Z+7*s);
            const milkyWay = 10*gaussian(56*band*band) * smooth(.05,.4,s) * smooth(.23,.72,dust);
            const halo = 43*gaussian(.69*d*d) + 17*gaussian(.096*d*d)
                + 6*gaussian(.013*d*d) + 34*gaussian(18*(d-1)**2);
            const haze = sheet*(5.2 + 17*gaussian(.046*d*d) + 8*Math.exp(-4*y));
            let ink = 3.3 + horizon + milkyWay + haze + halo;
            let cool = 1.65 + horizon*.135 + halo*.086 + 1.9*sheet + 1.8*milkyWay/10;
            if (d < 1.02) {
                const px = c * Math.sin(a) / mr;
                const py = (sm * c * ca - cm * s) / mr;
                ink = lerp(lunar(px, py), ink, smooth(.985,1.012,d));
                cool = 7.5;
            }
            const k = (j*WIDTH + i)*3;
            pixels[k] = ink;
            pixels[k+1] = ink + .63*cool;
            pixels[k+2] = ink + cool;
        }
    }
}

function star(longitude, elevation, luminance, width, cross, amber) {
    const x = (longitude+180)/360*WIDTH, y = (90-elevation)/360*WIDTH;
    const c = Math.cos(elevation*rad);
    const dx = (longitude-moon.bearing)*c, dy = elevation-moon.elevation;
    luminance *= smooth(moon.radius*1.1, moon.radius*2.7, Math.hypot(dx,dy)) * smooth(0,10,elevation);
    const radius = cross ? 8 : 3;
    for (let j = Math.floor(y-radius); j <= y+radius; j++) {
        if (j < 0 || j >= HEIGHT) continue;
        for (let i = Math.floor(x-radius/c); i <= x+radius/c; i++) {
            const u = (i+.5-x)*c, v = j+.5-y;
            const r = (u*u+v*v) / (width*width);
            let p = gaussian(.56*r) + .065 * gaussian(.09*r);
            if (cross) p += .65 * (gaussian(2.5*u*u + .1*v*v) + gaussian(2.5*v*v + .1*u*u));
            const k = (j*WIDTH + ((i+WIDTH)%WIDTH))*3;
            pixels[k] += p*luminance*(amber ? 1 : .91);
            pixels[k+1] += p*luminance*(amber ? .91 : .97);
            pixels[k+2] += p*luminance*(amber ? .75 : 1);
        }
    }
}
paint();
for (let i = 0; i < 2450; i++) {
    const lon = 360*rand()-180, elevation = Math.asin(rand()*.9998)/rad;
    const intensity = rand()**2;
    star(lon, elevation, 45+182*intensity, .44+.53*intensity, rand()<.025 && intensity>.63, rand()<.16);
}
for (const [x,y] of [[-43,19],[-20,36],[23,31],[26,33],[30,35],[35,34],[39,32],[17,28],[-99,27],[93,41],[136,24],[172,40]]) {
    star(x, y, 169, .97, true, false);
}

function word(n) {
    const result = Buffer.alloc(4);
    result.writeUInt32BE(n);
    return result;
}
function chunk(type, data) {
    const payload = Buffer.concat([Buffer.from(type), data]);
    return Buffer.concat([word(data.length), payload, word(crc32(payload))]);
}
const data = Buffer.alloc((WIDTH*3 + 1)*HEIGHT);
for (let k = 0, offset = 0; k < pixels.length; k++) {
    if (k % (WIDTH*3) === 0) data[offset++] = 0;
    data[offset++] = Math.min(255, Math.round(pixels[k]));
}
const file = resolve(dirname(fileURLToPath(import.meta.url)), '../../src/main/resources/assets/lastcitadel/textures/environment/tide_night.png');
mkdirSync(dirname(file), {recursive:true});
writeFileSync(file, Buffer.concat([
    Buffer.from('89504e470d0a1a0a','hex'),
    chunk('IHDR',Buffer.concat([word(WIDTH),word(HEIGHT),Buffer.from([8,2,0,0,0])])),
    chunk('IDAT',deflateSync(data,{level:9})),
    chunk('IEND',Buffer.alloc(0))
]));
console.log(file);
