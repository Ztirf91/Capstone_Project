// Führt Knoten AUS workflow.json außerhalb von n8n aus (Ausdrücke der KI-Knoten, Code-Knoten).
// So nutzt der Python-Runner exakt die Logik des Workflows – keine zweite Implementierung.
// stdin: {"cmd": "<Knotenname> | code", "form": {...}, "antworten": {"KI 1 · Analyst": <OpenAI-Antwort>, ...}}
// form = Formulareingabe (wie im n8n-Formular); optional form.projektakte (Objekt) oder form.projektakte_json (Text) = Akte vom letzten Treffen.
const fs = require('fs');
const path = require('path');
const wf = JSON.parse(fs.readFileSync(path.join(__dirname, 'workflow.json'), 'utf8'));
const node = n => wf.nodes.find(x => x.name === n);
const ausdruck = (expr, $json, $) => new Function('$json', '$', 'return ' + expr.replace(/^=\{\{/, '').replace(/\}\}$/, ''))($json, $);
const AsyncFunction = Object.getPrototypeOf(async function () {}).constructor;
// Abruf-Helfer für die Quellenprüfung: Webseiten (fetch) und PDF-Text (lokal über pypdf; in n8n nicht verfügbar → PDF bleibt „selbst prüfen“)
const helferErstellen = () => ({ helpers: {
  httpRequest: async o => { const u = new URL(o.url); Object.entries(o.qs || {}).forEach(([k, v]) => u.searchParams.set(k, v));
    const r = await fetch(u, { headers: o.headers || {}, signal: AbortSignal.timeout(o.timeout || 20000) }); if (!r.ok) throw new Error('HTTP ' + r.status); return o.json === false ? r.text() : r.json(); },
  pdfText: async url => {
    const r = await fetch(url.replace(/#.*$/, ''), { headers: { 'User-Agent': 'Mozilla/5.0 (compatible; Glasbox-Recherchepruefung)' }, signal: AbortSignal.timeout(60000) });
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const buf = Buffer.from(await r.arrayBuffer());
    if (buf.slice(0, 4).toString() !== '%PDF') throw new Error('keine PDF-Datei');
    const os = require('os'), cp = require('child_process');
    const datei = path.join(os.tmpdir(), 'glasbox_' + process.pid + '_' + Date.now() + '.pdf');
    fs.writeFileSync(datei, buf);
    try { return cp.execFileSync('python', [path.join(__dirname, 'pdf_text.py'), datei], { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024, timeout: 120000 }); }
    finally { try { fs.unlinkSync(datei); } catch (e) { /* egal */ } }
  },
  // Grafik in einem PDF: Seite über die Bildunterschrift finden und prüfen, dass dort eine Grafik steht (pdf_seite.py, PyMuPDF)
  pdfSeite: async (url, seite, zitat) => {
    const r = await fetch(url.replace(/#.*$/, ''), { headers: { 'User-Agent': 'Mozilla/5.0 (compatible; Glasbox-Recherchepruefung)' }, signal: AbortSignal.timeout(60000) });
    if (!r.ok) throw new Error('HTTP ' + r.status);
    const buf = Buffer.from(await r.arrayBuffer());
    if (buf.slice(0, 4).toString() !== '%PDF') throw new Error('keine PDF-Datei');
    const os = require('os'), cp = require('child_process');
    const basis = path.join(os.tmpdir(), 'glasbox_' + process.pid + '_' + Date.now());
    fs.writeFileSync(basis + '.pdf', buf); fs.writeFileSync(basis + '.txt', String(zitat || ''), 'utf8');
    try { return JSON.parse(cp.execFileSync('python', [path.join(__dirname, 'pdf_seite.py'), basis + '.pdf', String(seite || 0), basis + '.txt'], { encoding: 'utf8', timeout: 120000 })); }
    finally { ['.pdf', '.txt'].forEach(x => { try { fs.unlinkSync(basis + x); } catch (e) { /* egal */ } }); }
  } } });

let s = '';
process.stdin.on('data', d => (s += d));
process.stdin.on('end', async () => {
  const { cmd, form, antworten } = JSON.parse(s);
  const daten = { 'Unterlagen eingeben': form, ...(antworten || {}) };
  const $ = n => ({ first: () => ({ json: daten[n] }) });
  if (node('Projektakte')) {
    const helfer = { helpers: { getBinaryDataBuffer: async () => { throw new Error('kein Binärdaten-Speicher in der Simulation'); } } };
    daten['Projektakte'] = (await new AsyncFunction('$', '$input', node('Projektakte').parameters.jsCode).call(helfer, $, { first: () => ({ json: form, binary: {} }) }))[0].json;
  }
  if (node('ZIM Knowledge Base')) daten['ZIM Knowledge Base'] = new Function('$', '$input', node('ZIM Knowledge Base').parameters.jsCode)($, null)[0].json;
  // Recherche (Quellenprüfung): einmal je Lauf abrufen (cmd "recherche") und vom Runner als Antwort mitgeben; ohne Abruf: nur Akte-Dokumente
  if (node('Recherche (Quellenprüfung)') && !daten['Recherche (Quellenprüfung)']) {
    if (cmd === 'recherche') {
      const helfer = helferErstellen();
      daten['Recherche (Quellenprüfung)'] = (await new AsyncFunction('$', '$input', node('Recherche (Quellenprüfung)').parameters.jsCode).call(helfer, $, null))[0].json;
    } else daten['Recherche (Quellenprüfung)'] = { dokumente: daten['Projektakte'].dokumente, kandidaten: (daten['Projektakte'].akte || {}).kandidaten || [], anfragen: [], fehler: ['nicht abgerufen'] };
  }
  // Nachrecherche (Quellenprüfung): derselbe Prüfcode, Fundstellen aus KI 2c, aufbauend auf der ersten Recherche
  if (node('Nachrecherche (Quellenprüfung)') && !daten['Nachrecherche (Quellenprüfung)'] && cmd === 'nachrecherche') {
    const helfer = helferErstellen();
    daten['Nachrecherche (Quellenprüfung)'] = (await new AsyncFunction('$', '$input', node('Nachrecherche (Quellenprüfung)').parameters.jsCode).call(helfer, $, null))[0].json;
  }
  let out;
  if (cmd === 'code') out = new Function('$', '$input', node('Belegprüfung + Antrag').parameters.jsCode)($, { first: () => ({ json: daten['KI 4 · Editor'] }) })[0];
  else if (cmd === 'akte') out = daten['Projektakte'];
  else if (cmd === 'recherche') out = daten['Recherche (Quellenprüfung)'];
  else if (cmd === 'nachrecherche') out = daten['Nachrecherche (Quellenprüfung)'];
  else out = JSON.parse(ausdruck(node(cmd).parameters.jsonBody, daten['Projektakte'] ? daten['Projektakte'].form : form, $));
  process.stdout.write(JSON.stringify(out));
});
