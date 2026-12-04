// n8n-Code-Knoten "Projektakte" – KEINE KI. Führt die Projektakte über beliebig viele Treffen fort.
// Eingabe: Formular (Stammdaten + Material dieses Treffens) und optional die Projektakte des letzten Laufs
//          (Datei-Upload .json oder Feld projektakte_json / projektakte).
// Ausgabe: form (zusammengeführt, kompatibel zum Prüfcode), akte (bisher + neu), dokumente (für Agenten und Prüfcode), runde.
// Dokument-IDs: M Stammdaten · N1, N2 … Gespräche/Kundenantworten · U1, U2 … Unterlagen · R1 Quellenregister · P Projektplanung.
// Hinweis für den Build: keine doppelten Backslashes in dieser Datei verwenden.
const eingabe = $input.first();
const f = eingabe.json || {};
const heute = new Date().toISOString().slice(0, 10);
const NL = String.fromCharCode(10);

// 1) Alte Projektakte lesen (Datei-Upload oder Text)
let altText = '';
const bin = eingabe.binary || {};
for (const k of Object.keys(bin)) {
  const b = bin[k] || {};
  if (/[.]json$/i.test(b.fileName || '') || /json/i.test(b.mimeType || '')) {
    try { altText = (await this.helpers.getBinaryDataBuffer(0, k)).toString('utf8'); }
    catch (e) { try { altText = Buffer.from(b.data || '', 'base64').toString('utf8'); } catch (e2) { altText = ''; } }
  }
}
if (!altText && typeof f.projektakte_json === 'string') altText = f.projektakte_json;
let akte = null, akteFehler = '';
try {
  const roh = (f.projektakte && typeof f.projektakte === 'object') ? f.projektakte : (altText.trim() ? JSON.parse(altText) : null);
  if (roh && roh.akte_version) akte = JSON.parse(JSON.stringify(roh));
  else if (roh) akteFehler = 'Datei ist keine Projektakte des Co-Piloten – neue Akte angelegt.';
} catch (e) { akteFehler = 'Projektakte nicht lesbar (' + e.message + ') – neue Akte angelegt.'; }
if (!akte) akte = { akte_version: 1, projekt: { firma: '', angelegt: heute }, stammdaten: {}, abgabefrist: null, dokumente: [], planung: null,
  vorhandene_unterlagen: [], fragen: [], runden: [],
  hinweis: 'Projektakte des ZIM-Co-Piloten. Beim nächsten Treffen zusammen mit dem neuen Material hochladen. Enthält Kundendaten – vertraulich behandeln.' };

// 2) Stammdaten und Frist fortschreiben (neue Angaben überschreiben alte)
const KEYS = ['firma', 'standort', 'beschaeftigte', 'geplante_kosten_eur', 'durchschnitt_personalkosten_eur_pro_pm', 'antragsdatum', 'projektstart', 'laufzeit_monate'];
const gesetzt = v => v !== undefined && v !== null && String(v).trim() !== '';
KEYS.forEach(k => { if (gesetzt(f[k])) akte.stammdaten[k] = f[k]; });
if (gesetzt(f.firma)) akte.projekt.firma = f.firma;
if (gesetzt(f.abgabefrist)) akte.abgabefrist = String(f.abgabefrist).slice(0, 10);
const runde = (akte.runden || []).length + 1;
const datum = gesetzt(f.treffen_datum) ? String(f.treffen_datum).slice(0, 10) : heute;

// 3) Neues Material dieses Treffens anhängen (identische Texte nicht doppelt)
const MATERIAL = [['notizen', 'Gesprächsnotiz', 'Gesprächsnotizen'], ['antworten_runde2', 'Kundenantworten', 'Antworten des Kunden'],
  ['unterlagen', 'Unterlagen', 'Unterlagen des Kunden'], ['gate_b_freigabe', 'Freigegebene Quelle', 'Vom Berater freigegebene Recherche']];
const neu = [];
MATERIAL.forEach(([feld, art, titel]) => {
  const text = String(f[feld] || '').trim();
  if (!text || akte.dokumente.some(d => String(d.text).trim() === text)) return;
  akte.dokumente.push({ art, titel: titel + ' (Treffen ' + runde + ', ' + datum + ')', text, runde, datum });
  neu.push(titel);
});
// Neuer Input vom Kunden (aus der App): je Kontakt – Treffen, Telefonat, E-Mail – ein eigenes Dokument mit Kanal und Datum
let eing = [];
try { eing = Array.isArray(f.eingaenge) ? f.eingaenge : (gesetzt(f.eingaenge) ? JSON.parse(f.eingaenge) : []); } catch (e) { akteFehler += ' Inputs nicht lesbar: ' + e.message; }
eing.forEach(x => {
  const text = String(x.text || '').trim();
  if (!text || akte.dokumente.some(d => String(d.text).trim() === text)) return;
  const kanal = x.art || 'Kontakt';
  const titel = (kanal === 'E-Mail' ? 'E-Mail des Kunden' : kanal) + (x.von ? ' (' + x.von + ')' : '') + ' vom ' + String(x.datum || datum).slice(0, 10);
  akte.dokumente.push({ art: kanal === 'E-Mail' ? 'Kundenantworten' : 'Gesprächsnotiz', titel, text, runde, datum: String(x.datum || datum).slice(0, 10), kanal });
  neu.push(titel);
});
// Literatur-Kandidaten (K…) aus der Recherche freigeben → dauerhaft ins Quellenregister
const freigabeIds = String(f.quellen_freigeben || '').toUpperCase().match(/K[0-9]+/g) || [];
akte.kandidaten = akte.kandidaten || [];
freigabeIds.forEach(id => {
  const k = akte.kandidaten.find(x => x.id === id);
  if (!k || k.status === 'freigegeben') return;
  k.status = 'freigegeben'; k.freigegeben_runde = runde;
  const text = '[' + k.id + '] ' + k.titel + ' (' + (k.jahr || 'o. J.') + ')' + (k.quelle ? '. ' + k.quelle : '') + '. ' + k.link + (k.abstract ? NL + 'Abstract: ' + k.abstract : '') + (k.zitat_geprueft ? NL + 'Geprüftes Zitat: ' + k.zitat_geprueft : '') + (k.auszug ? NL + 'Auszüge aus der Quelle (wörtlich): ' + k.auszug : '');
  akte.dokumente.push({ art: 'Freigegebene Quelle', titel: 'Freigegebene Literatur ' + k.id + ' (Treffen ' + runde + ', ' + datum + ')', text, runde, datum });
  neu.push('Freigabe ' + k.id);
});
// Vom Berater bearbeitete Fassung des Antrags (aus der App, letzter Stand vor diesem Treffen) → Dokument B: gilt als Beleg mit Herkunft „Berater“
let bfNeu = null;
try { bfNeu = (f.berater_fassung && typeof f.berater_fassung === 'object') ? f.berater_fassung : (gesetzt(f.berater_fassung) ? JSON.parse(f.berater_fassung) : null); } catch (e) { akteFehler += ' Fassung des Beraters nicht lesbar: ' + e.message; }
if (bfNeu && Object.keys(bfNeu).length) {
  const text = Object.keys(bfNeu).sort().map(id => 'Abschnitt ' + id + ':' + NL + String((bfNeu[id] || {}).text || '').trim()).join(NL + NL);
  if (text.trim() && !akte.dokumente.some(d => String(d.text).trim() === text.trim())) {
    akte.dokumente.push({ art: 'Beraterfassung', titel: 'Fassung des Beraters (bearbeitet nach Treffen ' + (runde - 1) + ')', text, runde, datum });
    neu.push('Fassung des Beraters');
  }
}
let planungNeu = null;
try { planungNeu = (f.planung && typeof f.planung === 'object') ? f.planung : (gesetzt(f.planung_json) ? JSON.parse(f.planung_json) : null); } catch (e) { akteFehler += ' Planung nicht lesbar: ' + e.message; }
if (planungNeu) { akte.planung = planungNeu.planung || planungNeu; akte.planung_runde = runde; neu.push('Projektplanung'); }
const vu = Array.isArray(f.vorhandene_unterlagen) ? f.vorhandene_unterlagen : (gesetzt(f.vorhandene_unterlagen) ? String(f.vorhandene_unterlagen).split(/[,;]/) : []);
akte.vorhandene_unterlagen = [...new Set((akte.vorhandene_unterlagen || []).concat(vu.map(x => String(x).trim()).filter(Boolean)))];

// Projekt-Steckbrief: vom Berater bestätigt/ergänzt (aus der App) → verbindliche Grundlage, Dokument S
let sbNeu = null;
try { sbNeu = (f.steckbrief && typeof f.steckbrief === 'object') ? f.steckbrief : (gesetzt(f.steckbrief_json) ? JSON.parse(f.steckbrief_json) : null); } catch (e) { akteFehler += ' Steckbrief nicht lesbar: ' + e.message; }
if (sbNeu && (sbNeu.punkte || []).length) { akte.steckbrief = { ...sbNeu, runde }; if (sbNeu.bestaetigt) neu.push('Projekt-Steckbrief bestätigt'); }

// 4) Dokumente für Agenten und Prüfcode
const sd = akte.stammdaten;
const docs = [{ id: 'M', art: 'Stammdaten', titel: 'Stammdaten', runde: 0, text: KEYS.filter(k => gesetzt(sd[k])).map(k => k + ': ' + sd[k]).join(NL) }];
let n = 0, u = 0, bz = 0; const register = [];
akte.dokumente.forEach(d => {
  if (d.art === 'Freigegebene Quelle') { register.push('[Q' + (register.length + 1) + '] ' + d.text); return; }
  if (d.art === 'Beraterfassung') { docs.push({ id: 'B' + (++bz), art: d.art, titel: d.titel, runde: d.runde, text: d.text }); return; }
  if (d.art === 'Unterlagen') docs.push({ id: 'U' + (++u), art: d.art, titel: d.titel, runde: d.runde, text: d.text });
  else docs.push({ id: 'N' + (++n), art: d.art, titel: d.titel, runde: d.runde, text: d.text, kanal: d.kanal || '' });
});
if (register.length) docs.push({ id: 'R1', art: 'Quellenregister', titel: 'Quellenregister (vom Berater freigegebene Recherche)', runde: runde, text: register.join(NL + NL) });
if (akte.steckbrief && akte.steckbrief.bestaetigt && (akte.steckbrief.punkte || []).length)
  docs.push({ id: 'S', art: 'Projekt-Steckbrief', titel: 'Projekt-Steckbrief (vom Berater bestätigt' + (akte.steckbrief.datum ? ' am ' + akte.steckbrief.datum : '') + ')', runde: akte.steckbrief.runde || runde,
    text: akte.steckbrief.punkte.map(p => p.art + ': ' + p.inhalt).join(NL) });
const pl = akte.planung;
if (pl && (pl.arbeitspakete || []).length) {
  const ok = st => st !== 'Benchmark' && st !== 'offen'; const pers = {}; (pl.personal || []).forEach(x => { pers[x.id] = x.rolle; });
  const z = pl.arbeitspakete.map(a => { const k = (a.kosten || []).filter(x => ok(x.status) && x.betrag_eur != null);
    return a.id + ' ' + a.titel + ' (Monat ' + a.start_monat + ' bis ' + a.ende_monat + ')'
      + (a.ziel ? NL + 'Ziel: ' + a.ziel : '') + ((a.taetigkeiten || []).length ? NL + 'Tätigkeiten: ' + a.taetigkeiten.join('; ') : '')
      + ((a.meilensteine || []).length ? NL + 'Meilensteine: ' + a.meilensteine.map(m => 'Monat ' + m.monat + ': ' + m.text).join('; ') : '')
      + ((a.personal || []).length ? NL + 'Personal: ' + a.personal.map(x => (pers[x.person] || x.person) + ' ' + x.pm + ' Personenmonate').join('; ') : '')
      + (k.length ? NL + 'Kosten: ' + k.map(x => x.bezeichnung + ' ' + x.betrag_eur + ' EUR (' + x.status + ')').join('; ') : ''); });
  docs.push({ id: 'P', art: 'Projektplanung', titel: 'Projektplanung des Unternehmens (Arbeitspakete, Personal, Kosten)', runde: akte.planung_runde || runde, text: z.join(NL + NL) });
}

// 5) Zusammengeführtes Formular (kompatibel zum Prüfcode)
const textVon = art => akte.dokumente.filter(d => d.art === art).map(d => d.text).join(NL + NL);
const form = { ...sd, abgabefrist: akte.abgabefrist, notizen: textVon('Gesprächsnotiz'), antworten_runde2: textVon('Kundenantworten'), unterlagen: textVon('Unterlagen'),
  gate_b_freigabe: register.join(NL + NL), planung: akte.planung || null, vorhandene_unterlagen: akte.vorhandene_unterlagen, treffen_datum: datum, berater_texte: f.berater_texte || null, fragen_buendelung: f.fragen_buendelung || null, fragen_abgleich: f.fragen_abgleich || null, abbildungen: f.abbildungen || null };
return [{ json: { form, akte, dokumente: docs, runde, datum, neu_in_dieser_runde: neu, akte_fehler: akteFehler } }];
