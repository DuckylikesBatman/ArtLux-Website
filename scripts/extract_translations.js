// Pulls the `T = { en: {...}, ar: {...} }` dictionary out of ../lang.js
// without running the rest of the file (which expects a DOM), and writes
// it to translations.json for generate_ar_site.py to consume.
//
// Usage: node scripts/extract_translations.js
const fs = require('fs');
const path = require('path');

const langJsPath = path.join(__dirname, '..', 'lang.js');
const outPath = path.join(__dirname, 'translations.json');

const content = fs.readFileSync(langJsPath, 'utf8');
const start = content.indexOf('var T = {');
if (start === -1) throw new Error('Could not find `var T = {` in lang.js');

const braceStart = content.indexOf('{', start);
let depth = 0, i = braceStart, inStr = false, strCh = '', esc = false;
for (; i < content.length; i++) {
  const c = content[i];
  if (inStr) {
    if (esc) { esc = false; }
    else if (c === '\\') { esc = true; }
    else if (c === strCh) { inStr = false; }
    continue;
  }
  if (c === '"' || c === "'") { inStr = true; strCh = c; continue; }
  if (c === '{') depth++;
  else if (c === '}') { depth--; if (depth === 0) { i++; break; } }
}

const objText = content.slice(braceStart, i);
const T = eval('(' + objText + ')');

const enKeys = Object.keys(T.en);
const arKeys = Object.keys(T.ar);
const enOnly = enKeys.filter(k => !(k in T.ar));
const arOnly = arKeys.filter(k => !(k in T.en));
if (enOnly.length || arOnly.length) {
  console.error('WARNING: translation key mismatch.');
  if (enOnly.length) console.error('  EN keys missing from AR:', enOnly);
  if (arOnly.length) console.error('  AR keys missing from EN:', arOnly);
}

fs.writeFileSync(outPath, JSON.stringify(T, null, 0));
console.log(`Wrote ${outPath} (${enKeys.length} EN keys, ${arKeys.length} AR keys)`);
