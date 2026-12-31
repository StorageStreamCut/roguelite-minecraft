// Standalone visual review. Only Node's built-ins are needed. Never overwrite another review.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
// Produce the same review with CRLF and LF working trees.
const read = file => fs.readFileSync(path.join(__dirname, file), 'utf8').replace(/\r\n/g, '\n');
const inline = (file, type) => 'data:' + type + ';base64,' + fs.readFileSync(path.join(__dirname, file), 'base64');
const css = read('stage.css').replace(/url\('([^']+\.woff2)'\)/g,
  (_, file) => "url('" + inline(file, 'font/woff2') + "')");
const licenses = ['cormorant-garamond', 'golos-text']
  .map(name => read('../A-R01/fonts/' + name + '-OFL.txt')).join('\n');
const html = read('index.html')
  .replace('<link rel="stylesheet" href="stage.css">', () => '<style>\n' + css + '</style>')
  .replace('</head>', () => '<script type="text/plain" id="font-licenses">' + licenses + '</script>\n</head>')
  .replace(/src="(art\/[^"]+\.png)"/g, (_, file) => 'src="' + inline(file, 'image/png') + '"')
  .replace(/<script src="(marks\.js|review\.js)"><\/script>/g,
    (_, file) => '<script>\n' + read(file) + '</script>');
const output = process.argv[2] || 'Last-Citadel-A-R02.html';
fs.writeFileSync(output, html, {flag: 'wx'});
console.log(output);
