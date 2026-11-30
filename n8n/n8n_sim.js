// Führt Knoten AUS workflow.json außerhalb von n8n aus (Ausdrücke der KI-Knoten, Code-Knoten).
// So nutzt der Python-Runner exakt die Logik des Workflows – keine zweite Implementierung.
// stdin: {"cmd": "<Knotenname> | code", "form": {...}, "antworten": {"KI 1 · Analyst": <OpenAI-Antwort>, ...}}
const fs = require('fs');
const path = require('path');
const wf = JSON.parse(fs.readFileSync(path.join(__dirname, 'workflow.json'), 'utf8'));
const node = n => wf.nodes.find(x => x.name === n);
const ausdruck = (expr, $json, $) => new Function('$json', '$', 'return ' + expr.replace(/^=\{\{/, '').replace(/\}\}$/, ''))($json, $);

let s = '';
process.stdin.on('data', d => (s += d));
process.stdin.on('end', () => {
  const { cmd, form, antworten } = JSON.parse(s);
  const daten = { 'Unterlagen eingeben': form, ...(antworten || {}) };
  const $ = n => ({ first: () => ({ json: daten[n] }) });
  if (node('ZIM Knowledge Base')) daten['ZIM Knowledge Base'] = new Function('$', '$input', node('ZIM Knowledge Base').parameters.jsCode)($, null)[0].json;
  let out;
  if (cmd === 'code') out = new Function('$', '$input', node('Belegprüfung + Antrag').parameters.jsCode)($, { first: () => ({ json: daten['KI 4 · Editor'] }) })[0];
  else out = JSON.parse(ausdruck(node(cmd).parameters.jsonBody, form, $));
  process.stdout.write(JSON.stringify(out));
});
