// Paritätstest: Führt die Code-Knoten AUS workflow.json mit den aufgezeichneten KI-Antworten aus
// (demo/roh_runde1.json, demo/roh_runde2.json) und vergleicht das Ergebnis mit dem Python-Runner
// (demo/runde1.json, demo/runde2.json). Gleich = n8n und Runner verarbeiten identisch.
// Aufruf: node n8n/test_parity.js
const fs = require('fs');
const path = require('path');
const lese = p => JSON.parse(fs.readFileSync(path.join(__dirname, p), 'utf8'));
const wf = lese('workflow.json');
const node = n => { const x = wf.nodes.find(k => k.name === n); if (!x) throw new Error('Knoten fehlt: ' + n); return x; };

function fuehreAus(name, outputs, inputJson) {
  const $ = n => ({ first: () => ({ json: outputs[n] }) });
  const $input = { first: () => ({ json: inputJson }) };
  return new Function('$', '$input', node(name).parameters.jsCode)($, $input)[0].json;
}
const ohne = (o, keys) => { const c = JSON.parse(JSON.stringify(o)); keys.forEach(k => delete c[k]); return c; };
let fehler = 0;
const pruefe = (titel, a, b) => { const ok = JSON.stringify(a) === JSON.stringify(b); if (!ok) fehler++; console.log((ok ? 'OK   ' : 'FEHLER ') + titel); };

// ---- Runde 1 ----
const roh1 = lese('demo/roh_runde1.json'), r1 = lese('demo/runde1.json');
const out = { 'Entwurf anfordern': { body: roh1.eingabe } };
out['Auftrag Redakteur'] = fuehreAus('Auftrag Redakteur', out, null);
out['Belegprüfung + Auftrag Prüfer'] = fuehreAus('Belegprüfung + Auftrag Prüfer', out, roh1.antworten['1 Redakteur']);
out['Auftrag Rückfragen-Agent'] = fuehreAus('Auftrag Rückfragen-Agent', out, roh1.antworten['2 Fachlicher Prüfer']);
const n8n1 = fuehreAus('Antragsentwurf zusammenstellen', out, roh1.antworten['3 Rückfragen-Agent']);
pruefe('HTTP-Knoten senden $json.request unverändert', node('1 Redakteur').parameters.jsonBody, '={{ JSON.stringify($json.request) }}');
pruefe('Runde 1: Ergebnis n8n-Code-Knoten == Python-Runner', ohne(n8n1, ['erstellt']), ohne(r1, ['erstellt', 'laufzeit_s']));

// ---- Runde 2 ----
const roh2 = lese('demo/roh_runde2.json'), r2 = lese('demo/runde2.json');
const out2 = { 'Kundenantwort einarbeiten': { body: roh2.eingabe } };
out2['Auftrag Überarbeiter'] = fuehreAus('Auftrag Überarbeiter', out2, null);
const n8n2 = fuehreAus('Änderungen prüfen', out2, roh2.antworten['4 Überarbeiter']);
pruefe('Runde 2: Ergebnis n8n-Code-Knoten == Python-Runner', n8n2, ohne(r2, ['antwort', 'laufzeit_s']));

console.log(fehler ? `${fehler} Unterschied(e)` : 'Alle Paritätstests bestanden.');
process.exit(fehler ? 1 : 0);
