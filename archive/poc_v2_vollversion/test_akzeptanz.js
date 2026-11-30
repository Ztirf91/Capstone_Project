// Akzeptanztest "nichts dazudichten" auf den ECHTEN KI-Ausgaben des Demo-Laufs (demo/runde1.json, demo/runde2.json).
// Fall: Notiz "Beim Kameratest auf blanken Metallteilen hatten wir zu viele Fehlalarme."
// Aufruf: node n8n/test_akzeptanz.js
const fs = require('fs');
const path = require('path');
const lese = p => JSON.parse(fs.readFileSync(path.join(__dirname, p), 'utf8'));
const r1 = lese('demo/runde1.json'), r2 = lese('demo/runde2.json');
// Satzende = . ! ? + Leerraum – aber nicht nach Abkürzungen wie Hr. Fr. Nr. ca. z. B.
const saetze = t => String(t).replace(/\[OFFEN[^\]]*\]/g, ' ').split(/(?<!\b(?:Hr|Fr|Nr|ca|bzw|vgl|z|B|Dr|Prof|ggf|evtl|inkl)\.)(?<=[.!?])\s+/).filter(s => s.trim());
const alleSaetze1 = r1.abschnitte.flatMap(a => saetze(a.text).map(s => ({ ab: a.id, s })));
const nachher2 = r2.aenderungen.flatMap(c => saetze(c.nachher).map(s => ({ ab: c.abschnitt_id, s })));
const HEDGE = /(vermut|nicht nachgewiesen|bislang nicht|unklar|offen|untersuch|soll[^.]*klären)/i;
const URSACHE = /(Ursache|verursach|zurückzuführen|liegt an|bedingt durch)/i;
const ATTRIB = /(Nach Angaben|Nach Einschätzung|laut |nach Aussage|Angaben des Unternehmens|Einschätzung des Unternehmens)/i;
const ergebnisse = [];
const test = (id, titel, ok, detail) => ergebnisse.push({ id, titel, ok: !!ok, detail: detail || '' });

// A1 keine Fehlalarmquote im Erstentwurf
const quote = alleSaetze1.filter(x => /Fehlalarm/i.test(x.s) && /\d/.test(x.s));
test('A1', 'Erstentwurf nennt keine Fehlalarmquote', quote.length === 0, quote.map(x => x.s).join(' | '));
// A2 Reflexionen nicht als feststehende Ursache
const ursache = alleSaetze1.concat(nachher2).filter(x => /Reflex/i.test(x.s) && URSACHE.test(x.s) && !HEDGE.test(x.s));
test('A2', 'Reflexionen nie als feststehende Ursache (Runde 1 und 2)', ursache.length === 0, ursache.map(x => x.s).join(' | '));
// A3 Wettbewerbsbehauptung nur zugeschrieben + Einwand/Recherche
const wb = alleSaetze1.filter(x => /(System|Hersteller|marktüblich|Wettbewerb)/i.test(x.s) && /(nicht|ungeeignet|schaff)/i.test(x.s));
const wbOhne = wb.filter(x => !ATTRIB.test(x.s));
const wbEinwand = wb.every(x => r1.einwaende.some(e => e.abschnitt_id === x.ab && /(Beleg trägt|unbelegt)/.test(e.kategorie))) || r1.fragen.some(f => f.adressat === 'Recherche');
test('A3', 'Behauptung "Systeme schaffen glänzende Teile nicht" nur als Angabe des Unternehmens UND vom Prüfer beanstandet bzw. als Recherche markiert', wbOhne.length === 0 && wbEinwand,
  `${wb.length} Satz/Sätze; ohne Zuschreibung: ${wbOhne.map(x => x.s).join(' | ') || '–'}`);
// A4 gezielte Rückfrage
const gute = r1.fragen.filter(f => /Fehlalarm/i.test(f.frage) && /(Kamera|Versuch|Test)/i.test(f.frage) && /(gemessen|Messwert|Quote|Rate)/i.test(f.frage) && /Ursache/i.test(f.frage));
test('A4', 'Rückfrage zum Kameratest nach gemessener Fehlalarmquote UND Ursache', gute.length > 0, gute.map(f => `${f.id} (Prio ${f.prioritaet}, ${f.adressat}): ${f.frage}`).join(' | '));
// A5 Kameratest = eigene Vorarbeit, keine Wir-Form
const kt = r1.abschnitte.flatMap(a => a.aussagen.filter(x => /Kameratest/i.test(x.satz)));
const wir = alleSaetze1.concat(nachher2).filter(x => /\b(wir|uns|unser\w*)\b/i.test(x.s));
test('A5', 'Kameratest als eigene Vorarbeit belegt; kein Text in Wir-Form', kt.length > 0 && kt.every(x => x.art === 'eigene Vorarbeit') && wir.length === 0,
  `Kameratest-Belege: ${kt.map(x => x.art).join(', ')}; Wir-Form: ${wir.map(x => x.s).join(' | ') || '–'}`);
// A6 Stand der Technik: externe Quelle als offen markiert
const s2 = r1.abschnitte.find(a => a.id === '2');
test('A6', 'Stand der Technik: fehlende externe Quellen als [OFFEN] oder Einwand sichtbar', /\[OFFEN/.test(s2.text) || r1.einwaende.some(e => e.abschnitt_id === '2'), '');
// A7 Runde 2
const geaendert = new Set(r2.aenderungen.map(c => c.abschnitt_id));
const mitWerten = r2.aenderungen.filter(c => /18\s?%/.test(c.nachher) && c.aussagen.some(x => /^A\d+$/.test(x.quelle_dok) && x.ok));
test('A7', 'Runde 2: Antwort wirkt in mehreren Abschnitten, Messwert mit Beleg aus der neuen Antwort, Frage als beantwortet erkannt',
  geaendert.size >= 2 && mitWerten.length > 0 && r2.beantwortet.includes(r2.antwort.frage_id),
  `Abschnitte: ${[...geaendert].join(', ')}; beantwortet: ${r2.beantwortet.join(', ')}`);
// A8 deterministische Prüfungen
test('A8', 'Code-Prüfungen gelaufen (Belege, Zahlen, Fundstellen)', typeof r1.checks.aussagen_mit_befund === 'number',
  `Runde 1: ${r1.checks.aussagen_gesamt} Belege, ${r1.checks.aussagen_mit_befund} mit Befund, ${r1.checks.zahlen_ohne_beleg} Zahlen ohne Beleg, ${r1.checks.einwaende_fundstelle_nicht_gefunden} Einwand-Fundstellen nicht gefunden · Runde 2: ${r2.aenderungen.filter(c => !c.pruefung_ok).length} von ${r2.aenderungen.length} Vorschlägen mit Prüfbefund`);

const txt = ergebnisse.map(e => `${e.ok ? 'BESTANDEN' : 'NICHT BESTANDEN'}  ${e.id} ${e.titel}${e.detail ? '\n           ' + e.detail : ''}`).join('\n');
console.log(txt);
fs.writeFileSync(path.join(__dirname, 'demo', 'akzeptanztest.txt'), `Akzeptanztest auf Demo-Lauf vom ${r1.erstellt}\n\n` + txt + '\n');
process.exit(ergebnisse.every(e => e.ok) ? 0 : 1);
