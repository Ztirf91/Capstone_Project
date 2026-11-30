// Brücke für run_eval.py: führt dieselbe Prüfung aus wie der n8n-Code-Knoten.
// stdin: {"profil": {...}, "ki": {...}, "anforderungen": [...]}  ->  stdout: Prüfergebnis (JSON)
const { pruefe } = require('../n8n/checks.js');
let input = '';
process.stdin.on('data', d => (input += d));
process.stdin.on('end', () => {
  const { profil, ki, anforderungen } = JSON.parse(input);
  const r = pruefe(profil, ki, anforderungen);
  delete r.bericht_html;
  process.stdout.write(JSON.stringify(r));
});
