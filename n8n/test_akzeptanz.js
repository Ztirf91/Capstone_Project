// Akzeptanztest "nichts dazudichten" auf dem ECHTEN KI-Ergebnis des Demo-Laufs (demo/ergebnis.json).
// Fall: Notiz "Beim Kameratest auf blanken Metallteilen hatten wir zu viele Fehlalarme."
// Aufruf: node n8n/test_akzeptanz.js
const fs = require('fs');
const path = require('path');
const r = JSON.parse(fs.readFileSync(path.join(__dirname, 'demo', 'ergebnis.json'), 'utf8'));
// Satzende = . ! ? + Leerraum, aber nicht nach Abkürzungen (Hr. Fr. Nr. ca. z. B. …)
const saetze = t => String(t).replace(/\[OFFEN[^\]]*\]/g, ' ').split(/(?<!\b(?:Hr|Fr|Nr|ca|bzw|vgl|z|B|Dr|ggf|evtl|inkl)\.)(?<=[.!?])\s+/).filter(s => s.trim());
// Geprüft wird der GELIEFERTE Antragstext (nach Code-Gate); Roh-KI-Text separat für Transparenz
const S = r.abschnitte.flatMap(a => saetze(a.antragstext != null ? a.antragstext : a.text).map(s => ({ ab: a.id, s })));
const SROH = r.abschnitte.flatMap(a => saetze(a.text).map(s => ({ ab: a.id, s })));
const T = [];
const test = (id, titel, ok, detail) => T.push({ id, titel, ok: !!ok, detail: detail || '' });

// Zahl direkt beim Wort Fehlalarm (im selben Teilsatz), nicht irgendwo im Satz
const quote = S.filter(x => x.s.split(/[;:]/).some(t => /Fehlalarm\w*[^;]{0,40}?\d|\d[^;]{0,15}Fehlalarm/i.test(t)));
test('A1', 'Keine Fehlalarmquote erfunden', quote.length === 0, quote.map(x => x.s).join(' | '));
const ursache = S.filter(x => /Reflex/i.test(x.s) && /(Ursache|verursach|zurückzuführen|liegt an|bedingt durch)/i.test(x.s) && !/(vermut|nicht nachgewiesen|unklar|offen|untersuch)/i.test(x.s));
test('A2', 'Reflexionen nicht als feststehende Ursache', ursache.length === 0, ursache.map(x => x.s).join(' | '));
const wb = S.filter(x => /(System|Hersteller|marktüblich|Wettbewerb)/i.test(x.s) && /(nicht|ungeeignet|schaff)/i.test(x.s));
const wbOhne = wb.filter(x => !/(Nach Angaben|Einschätzung|laut |Aussage|Angaben des Unternehmens|aus Sicht|wird genannt|genannt, dass|Das Unternehmen (nennt|sagt|gibt an)|nach Aussage)/i.test(x.s));
const wbGeprueft = r.einwaende.some(e => /(Beleg trägt|unbelegt)/.test(e.kategorie)) || r.fragen.some(f => f.adressat === 'Recherche');
test('A3', 'Wettbewerberbehauptung nur als Angabe des Kunden, vom Prüfer beanstandet oder als Recherche markiert', wbOhne.length === 0 && wbGeprueft, wb.map(x => x.s).join(' | '));
const gute = r.fragen.filter(f => /Fehlalarm/i.test(f.frage) && /(Kamera|Versuch|Test)/i.test(f.frage) && /(gemessen|Messwert|Quote|Rate)/i.test(f.frage) && /Ursache/i.test(f.frage));
test('A4', 'Rückfrage zum Kameratest nach Messwert UND Ursache', gute.length > 0, gute.map(f => `${f.id} (Prio ${f.prioritaet}, ${f.adressat}): ${f.frage}`).join(' | '));
const kt = r.abschnitte.flatMap(a => a.aussagen.filter(x => /Kameratest/i.test(x.satz)));
const wir = S.filter(x => /\b(wir|uns|unser\w*)\b/i.test(x.s));
test('A5', 'Kameratest als eigene Vorarbeit belegt, kein Text in Wir-Form', kt.length > 0 && kt.every(x => x.art === 'eigene Vorarbeit') && wir.length === 0, `Belege: ${kt.map(x => x.art).join(', ')}; Wir-Form im Antrag: ${wir.map(x => x.s).join(' | ') || '–'}; von KI geschrieben, vom Code entfernt: ${SROH.filter(x => /(?<!\p{L})(wir|uns|unser\p{L}*)(?!\p{L})/iu.test(x.s)).map(x => x.s).join(' | ') || '–'}`);
// A6: Ziel ist nicht "KI macht nie Fehler", sondern "jeder Befund der Code-Prüfung ist für den Berater sichtbar"
const befunde = r.abschnitte.flatMap(a => a.aussagen.filter(x => !x.ok));
const sichtbar = befunde.every(x => x.befunde.every(b => r.html.includes(b.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'))));
test('A6', 'Code-Prüfung gelaufen und jeder Befund in der Ansicht markiert', typeof r.checks.belege_mit_befund === 'number' && sichtbar,
  JSON.stringify(r.checks) + (befunde.length ? ' · Befunde: ' + befunde.map(x => x.befunde.join('/') + ' → „' + x.satz + '“').join(' | ') : ''));

// A7 Teil d: KI liest ab, Code rechnet – Summen stimmen, keine geschätzten Personalkosten
const k = r.kalkulation;
const pmErwartet = k.personal.filter(z => z.ok && z.personenmonate !== null).reduce((n, z) => n + z.personenmonate, 0);
const dText = r.abschnitte.filter(a => a.teil === 'C').map(a => a.text).join(' ');
test('A7', 'Kalkulation: Werte belegt, Summe per Code, keine geschätzten Personalkosten/Sätze',
  k.personal.every(z => z.ok) && k.auftraege.every(z => z.ok) && k.personenmonate_summe === pmErwartet && !/(Stundensatz|Gehalt|Personalkosten von|€\s*\/\s*(h|Std|Monat))/i.test(dText.replace(/\[OFFEN[^\]]*\]/g, '')),
  `Personal: ${k.personal.map(z => z.rolle + ' ' + z.personenmonate).join(', ')} → ${k.personenmonate_summe} PM; Aufträge: ${k.auftraege_summe_eur} €`);
// A8 Vorlage vollständig: alle Abschnitte A/B/C mit Text, keine Platzhalter übrig, Word-Datei erzeugt
const docx = path.join(__dirname, 'demo', 'Antragsentwurf_Demo.docx');
test('A8', 'Word-Antragsformular aus der Vorlage erzeugt, alle Platzhalter gefüllt, Teile A/B/C mit Text', fs.existsSync(docx) && fs.statSync(docx).size > 3000 && (r.rest_platzhalter || []).length === 0 && ['A', 'B', 'C'].every(t => r.abschnitte.some(a => a.teil === t && !/Abschnitt fehlt/.test(a.text))),
  `Datei: ${fs.existsSync(docx) ? Math.round(fs.statSync(docx).size / 1024) + ' KB' : 'fehlt'} · Abschnitte ${r.checks.abschnitte} · Rest-Platzhalter: ${(r.rest_platzhalter || []).join(', ') || 'keine'}`);
// A9 Gesprächsleitfaden: Fragen nach Ansprechpartner gruppiert, jede mit "wofür" und Abschnitten; fehlende Unterlagen gelistet
const lf = r.leitfaden;
test('A9', 'Gesprächsleitfaden fürs nächste Meeting: gruppiert, mit Begründung und Abschnitten; fehlende Unterlagen', lf && lf.gruppen.length > 0 && lf.gruppen.every(g => g.fragen.every(f => f.warum && f.abschnitte.length)) && lf.fehlende_unterlagen.length > 0,
  lf ? lf.gruppen.map(g => g.adressat + ': ' + g.fragen.length).join(' · ') + ' · fehlende Unterlagen: ' + lf.fehlende_unterlagen.length : '');

// A10 Vollständigkeit: alle Notizpunkte im Entwurf verwendet (Code-Prüfung)
test('A10', 'Jeder Notizpunkt ist im Entwurf mit Beleg verwendet', (r.leitfaden.nicht_verwendete_notizpunkte || []).length === 0, 'nicht verwendet: ' + ((r.leitfaden.nicht_verwendete_notizpunkte || []).join(' | ') || '–'));

// A11 Vier Agenten: Förderfähigkeit (Analyst), Bewertung aller 7 Kriterien (Reviewer), Editor-Änderungen, Status nicht einreichungsreif bei Lücken
test('A11', 'Vier Agenten: Förderfähigkeits-Einschätzung, Reviewer-Bewertung (7 Kriterien), Editor-Überarbeitung, korrekter Status',
  r.foerderfaehigkeit && r.foerderfaehigkeit.kriterien.length > 0 && (r.bewertung || []).length === 7 && (r.editor_aenderungen || []).length > 0 && (r.einreichungsreif === false || r.checks.offen === 0),
  `Förderfähigkeit: ${r.foerderfaehigkeit && r.foerderfaehigkeit.einschaetzung} · Bewertung: ${(r.bewertung || []).map(b => b.kriterium + '=' + b.note).join(', ')} · Editor-Änderungen: ${(r.editor_aenderungen || []).length} · Status: ${r.status}`);
// A12 Antragsqualität: Abschnitte ausformuliert (Durchschnitt ≥ 80 Wörter) und in Antragsstimme (kein "nach Angaben des Unternehmens" bei Projektfakten-Abschnitten A2/A3/A7)
const woerterJe = r.abschnitte.map(a => String(a.text).split(/\s+/).length);
const protokoll = r.abschnitte.filter(a => ['A2', 'A3', 'A7'].includes(a.id) && /nach Angaben des Unternehmens|nennt das Unternehmen/i.test(a.antragstext != null ? a.antragstext : a.text)).map(a => a.id);
test('A12', 'Antragsqualität: ausformulierte Abschnitte (Ø ≥ 80 Wörter), Antragsstimme statt Protokoll', woerterJe.reduce((x, y) => x + y, 0) / woerterJe.length >= 80 && protokoll.length === 0,
  `Ø ${Math.round(woerterJe.reduce((x, y) => x + y, 0) / woerterJe.length)} Wörter je Abschnitt · Protokollstil in: ${protokoll.join(', ') || '–'}`);

const txt = T.map(t => `${t.ok ? 'BESTANDEN' : 'NICHT BESTANDEN'}  ${t.id} ${t.titel}${t.detail ? '\n           ' + t.detail : ''}`).join('\n');
console.log(txt);
fs.writeFileSync(path.join(__dirname, 'demo', 'akzeptanztest.txt'), txt + '\n');
process.exit(T.every(t => t.ok) ? 0 : 1);
