// n8n-Code-Knoten "Belegprüfung + Antragsformular" – KEINE KI.
// build_workflow.py ersetzt __KB__ (Förderwissen + Word-Vorlage) und __DOKUMENTE__ (Projektwissen-Aufbereitung,
// identisch mit den KI-Knoten) und bettet die Datei in workflow.json ein.
// Ausgabe: JSON (Prüfergebnis, Gesprächsleitfaden), HTML-Ansicht und das ausgefüllte Word-Antragsformular (binary "antrag").
const KB = __KB__;
const dokumente = __DOKUMENTE__;

const norm = s => String(s || '').toLowerCase().replace(/[„“”"«»‚‘’']/g, '').replace(/[–—]/g, '-').replace(/\s+/g, ' ').trim();
function zahlen(text) {
  const MON = { januar: 1, februar: 2, märz: 3, maerz: 3, april: 4, mai: 5, juni: 6, juli: 7, august: 8, september: 9, oktober: 10, november: 11, dezember: 12 };
  const t = String(text || '')
    .replace(/\b(\d{1,2})\.\s*(Januar|Februar|März|Maerz|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember)\s+(\d{4})\b/gi,
      (m, d, mo, y) => y + String(MON[mo.toLowerCase()]).padStart(2, '0') + d.padStart(2, '0'))
    .replace(/\b(\d{4})-(\d{2})-(\d{2})\b/g, '$1$2$3')
    .replace(/\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b/g, (m, d, mo, y) => y + mo.padStart(2, '0') + d.padStart(2, '0'));
  return [...t.matchAll(/(?<![\p{L}\d.,])\d+(?:[.,]\d+)*/gu)].map(m => {
    let x = m[0]; if (/^\d{1,3}(\.\d{3})+$/.test(x)) x = x.replace(/\./g, '');
    return { roh: m[0], wert: parseFloat(x.replace(',', '.')) };
  });
}
const esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const eur = n => Math.round(n).toLocaleString('de-DE') + ' €';

const form = $('Unterlagen eingeben').first().json;
const inhalt = n => JSON.parse($(n).first().json.choices[0].message.content);
const analyse = inhalt('KI 1 · Analyst');
const writer = inhalt('KI 2 · Writer');
const gutachten = inhalt('KI 3 · Reviewer');
const editor = JSON.parse($input.first().json.choices[0].message.content);
// Endfassung = Editor (Fallback: Writer). Einwände des Reviewers beziehen sich auf die Writer-Fassung.
const red = (editor.abschnitte || []).length ? editor : writer;
const pr = { einwaende: gutachten.einwaende || [], fragen: (analyse.fragen || []).concat(gutachten.fragen || []) };
const docs = dokumente(form);
const G = KB.gliederung;

// 1) Belege der Textabschnitte
const abschnitte = G.abschnitte.map(g => {
  const a = (red.abschnitte || []).find(x => x.id === g.id) || { text: '[OFFEN: Abschnitt fehlt]', aussagen: [], vorschlaege: [] };
  const aussagen = (a.aussagen || []).map(x => {
    const befunde = [];
    const d = docs.find(k => k.id === x.quelle_dok);
    const fachwissen = x.quelle_dok === 'Fachwissen' || x.art === 'fachliche Herleitung';
    if (fachwissen) { if (zahlen(x.satz).length) befunde.push('Fachliche Herleitung enthält Zahlen – Projektfakt ohne Beleg?'); }
    else if (!d) befunde.push('Quelle ' + x.quelle_dok + ' unbekannt');
    else if (!norm(d.text).includes(norm(x.zitat))) befunde.push('Zitat nicht wörtlich in ' + x.quelle_dok);
    const verankert = norm(a.text).includes(norm(x.satz)); // Satz wortgleich im Text? (nach Editor-Überarbeitung oft umformuliert – kein Fehler, nur Hinweis)
    if (/\b(wir|uns|unser\w*|ich)\b/i.test(x.satz)) befunde.push('Notizsatz in Ich-/Wir-Form übernommen – umformulieren');
    const zz = new Set(zahlen(x.zitat).map(z => z.wert));
    zahlen(x.satz).filter(z => !zz.has(z.wert)).forEach(z => befunde.push('Zahl ' + z.roh + ' nicht im Zitat'));
    return { ...x, ok: befunde.length === 0, befunde, verankert };
  });
  const belegt = new Set(aussagen.filter(x => x.ok).flatMap(x => zahlen(x.satz).concat(zahlen(x.zitat)).map(z => z.wert)));
  const ohneBeleg = zahlen(String(a.text).replace(/\[OFFEN[^\]]*\]/g, ' ')).filter(z => !belegt.has(z.wert)).map(z => z.roh);
  const offen = [...String(a.text).matchAll(/\[OFFEN:?\s*([^\]]*)\]/g)].map(m => m[1].trim() || 'Angabe fehlt');
  // Wir-/Ich-Form irgendwo im Text (auch in unbelegten Sätzen) = übernommener Notizsatz -> Befund
  const wirSaetze = String(a.text).split(/(?<=[.!?])\s+/).filter(z => /(?<!\p{L})(wir|uns|unser\p{L}*|ich)(?!\p{L})/iu.test(z) && !aussagen.some(x => x.satz === z));
  wirSaetze.forEach(z => aussagen.push({ satz: z, quelle_dok: '–', zitat: '–', art: 'unbelegt', ok: false, befunde: ['Notizsatz in Ich-/Wir-Form übernommen – umformulieren'] }));
  return { id: g.id, teil: g.teil, titel: g.titel, platzhalter: g.platzhalter, text: a.text, aussagen, vorschlaege: a.vorschlaege || [], zahlen_ohne_beleg: ohneBeleg, offen };
});

// 1b) Vollständigkeit: Jeder Stichpunkt der Gesprächsnotizen muss durch mindestens einen Beleg abgedeckt sein
const alleZitate = abschnitte.flatMap(a => a.aussagen.map(x => norm(x.zitat))).concat(((red.kalkulation || {}).personal || []).concat((red.kalkulation || {}).auftraege || []).map(z => norm(z.zitat)));
const notizpunkte = String(form.notizen || '').split(/\n/).map(z => z.replace(/^\s*[-•*]\s*/, '').trim()).filter(z => z.length > 25 && !/^Erstgespräch/i.test(z));
const entwurfNorm = norm(abschnitte.map(a => a.text).join(' '));
const woerter = z => norm(z).split(/[^a-zäöüß0-9]+/).filter(w => w.length >= 5);
const nichtVerwendet = notizpunkte.filter(z => !alleZitate.some(q => q.length > 8 && (norm(z).includes(q) || q.includes(norm(z))))
  && woerter(z).filter(w => entwurfNorm.includes(w)).length < 0.6 * woerter(z).length);

// 2) Einwände (Fundstelle im Text?) und Fragen
const einwaende = (pr.einwaende || []).map(e => {
  const abW = (writer.abschnitte || []).find(a => a.id === e.abschnitt_id);
  const abE = abschnitte.find(a => a.id === e.abschnitt_id);
  const imEntwurf = !!abW && norm(abW.text).includes(norm(e.textstelle));
  return { ...e, regel_id: e.fundstelle || 'keine', fundstelle_ok: imEntwurf, im_endtext: !!abE && norm(abE.text).includes(norm(e.textstelle)) };
});
const menschlichPruefen = abschnitte.flatMap(a => a.aussagen.filter(x => x.quelle_dok === 'Fachwissen' || x.art === 'fachliche Herleitung').map(x => `${a.id}: fachliche Herleitung bestätigen – „${x.satz}“`))
  .concat((gutachten.menschliches_urteil || []).map(m => 'Fachurteil: ' + m));
// Code-Regel (Expertenregel, unabhängig von der KI): Eigene Vorarbeit ohne Messwert -> Frage nach Messwert und Ursache
const kiFragen = [];
(analyse.fragen || []).forEach(f => kiFragen.push({ ...f, quelle: 'Analyst (KI)' }));
(gutachten.fragen || []).forEach(f => { if (!kiFragen.some(g => norm(g.frage).slice(0, 45) === norm(f.frage).slice(0, 45))) kiFragen.push({ ...f, quelle: 'Reviewer (KI)' }); });
abschnitte.forEach(a => a.aussagen.filter(x => x.art === 'eigene Vorarbeit' && zahlen(x.satz).length === 0).forEach(x => {
  const kern = woerter(x.satz).filter(w => !['angaben', 'unternehmens', 'bisherigen', 'traten'].includes(w));
  const abgedeckt = kiFragen.some(f => kern.some(w => norm(f.frage).includes(w.slice(0, 7))) && /(gemessen|messwert|quote|rate)/i.test(f.frage) && /ursache/i.test(f.frage));
  if (!abgedeckt && !kiFragen.some(f => f.quelle === 'Code-Regel' && f.zu === x.satz)) kiFragen.push({
    frage: `Zur Vorarbeit „${x.satz}“: Wurde dazu ein Messwert erhoben (mit Bezugsgröße, z. B. Anzahl geprüfter Teile)? Ist die Ursache bekannt, oder soll sie im FuE-Projekt erst untersucht werden?`,
    adressat: 'Kunde: Entwicklung/Technik', prioritaet: 1, abschnitte: [a.id], zu: x.satz, quelle: 'Code-Regel',
    warum: 'Entscheidet, was als gesicherte Vorarbeit und was als offene technische Frage (technisches Risiko) in den Antrag kommt.' });
}));
const fragen = kiFragen.slice().sort((a, b) => a.prioritaet - b.prioritaet).map((f, i) => ({ id: 'F' + (i + 1), ...f }));

// 3) Harte Prüfhinweise aus Stammdaten (Hinweise, keine Urteile)
const k = Number(form.geplante_kosten_eur), b = Number(form.beschaeftigte);
const hinweise = [
  !form.geplante_kosten_eur ? '? Kosten fehlen (Nr. 5.4.1)' : k > 690000 ? `ℹ Kosten ${eur(k)} über der Obergrenze zuwendungsfähiger Kosten von 690.000 € (Nr. 5.4.1) – kein Ausschluss, gefördert werden höchstens 690.000 €` : '✓ Kosten innerhalb 690.000 € zuwendungsfähig (Nr. 5.4.1)',
  !form.beschaeftigte ? '? Beschäftigte fehlen (Nr. 3.1.1)' : b >= 500 ? `⚠ ${b} Beschäftigte – Einzelprojekt nur unter 500 inkl. verbundener Unternehmen (Nr. 3.1.1)` : `✓ ${b} Beschäftigte, unter 500 (Nr. 3.1.1)`,
  !(form.projektstart && form.antragsdatum) ? '? Antragsdatum/Projektstart fehlen (Nr. 4.5.2 b)' : String(form.projektstart) <= String(form.antragsdatum) ? '⚠ Projektstart nicht nach Antragsdatum – vorzeitiger Beginn schließt Förderung aus (Nr. 4.5.2 b)' : '✓ Projektstart nach Antragsdatum (Nr. 4.5.2 b)',
];

// 4) Teil C – Personalaufwand: KI hat nur abgelesen, hier wird gerechnet
const kal = red.kalkulation || { personal: [], auftraege: [] };
const zeile = (z, feld) => {
  const d = docs.find(x => x.id === z.quelle_dok), bef = [];
  if (!d || !norm(d.text).includes(norm(z.zitat))) bef.push('Zitat nicht wörtlich in ' + z.quelle_dok);
  if (z[feld] !== null && !zahlen(z.zitat).some(q => q.wert === z[feld])) bef.push('Wert ' + z[feld] + ' nicht im Zitat');
  return { ...z, ok: bef.length === 0, befunde: bef };
};
const personal = (kal.personal || []).map(z => zeile(z, 'personenmonate'));
const auftraege = (kal.auftraege || []).map(z => zeile(z, 'betrag_eur'));
const pm = personal.filter(z => z.ok && z.personenmonate !== null).reduce((n, z) => n + z.personenmonate, 0);
const auftragSumme = auftraege.filter(z => z.ok && z.betrag_eur !== null).reduce((n, z) => n + z.betrag_eur, 0);
const lz = Number(form.laufzeit_monate) || null;
const kalkulation = {
  personal, auftraege, personenmonate_summe: pm, auftraege_summe_eur: auftragSumme, laufzeit_monate: lz,
  vollzeitaequivalent: lz ? Math.round(pm / lz * 10) / 10 : null, anteil_auftraege: k ? Math.round(auftragSumme / k * 100) : null,
  offen: [
    'Personalkosten: Gehälter bzw. Stundensätze liegen nicht vor – der Co-Pilot schätzt sie nicht.',
    ...personal.filter(z => z.personenmonate === null).map(z => 'Personenmonate für ' + z.rolle),
    ...auftraege.filter(z => z.betrag_eur === null).map(z => 'Betrag für Auftrag an ' + z.auftragnehmer),
    'Personenmonate je Arbeitspaket, übrige Kosten und Höchstgrenzen beim Personal nach den offiziellen ZIM-Hinweisen ergänzen.',
  ],
};

// 5) Checkliste der Pflichtunterlagen (Richtlinie 6.1.1 a/d, 4.1.4)
const vorhanden = Array.isArray(form.vorhandene_unterlagen) ? form.vorhandene_unterlagen
  : String(form.vorhandene_unterlagen || '').split(/[,;\n]/).map(x => x.trim()).filter(Boolean);
const checkliste = G.checkliste_a
  .filter(c => c.nur_wenn !== 'auftraege' || auftraege.length > 0)
  .map(c => ({ id: c.id, titel: c.id === 'kmu' && b >= 250 ? 'Erklärung zur Einstufung als antragsberechtigtes Unternehmen (250–499 Beschäftigte)' : c.titel, rl: c.rl, vorhanden: vorhanden.includes(c.kurz) }));

// 6) Gesprächsleitfaden für das nächste Kundengespräch + was noch offen ist
const ADR = ['Kunde: Entwicklung/Technik', 'Kunde: Geschäftsführung', 'Recherche', 'Entscheidung Berater'];
const titelVon = id => (abschnitte.find(a => a.id === id) || { titel: id }).titel;
const leitfaden = {
  gruppen: ADR.map(ad => ({ adressat: ad, fragen: fragen.filter(f => f.adressat === ad) })).filter(g => g.fragen.length),
  offene_stellen: abschnitte.flatMap(a => a.offen.map(o => ({ abschnitt: a.id, titel: a.titel, was: o }))),
  fehlende_unterlagen: checkliste.filter(c => !c.vorhanden).map(c => c.titel + ' (Nr. ' + c.rl + ')'),
  kalkulation_offen: kalkulation.offen,
  nicht_verwendete_notizpunkte: nichtVerwendet,
};

const alle = abschnitte.flatMap(a => a.aussagen);
const checks = {
  abschnitte: abschnitte.filter(a => !/Abschnitt fehlt/.test(a.text)).length + '/' + abschnitte.length,
  belege: alle.length, belege_mit_befund: alle.filter(x => !x.ok).length, belege_nicht_am_satz_verankert: alle.filter(x => x.ok && x.verankert === false).length,
  zahlen_ohne_beleg: abschnitte.reduce((n, a) => n + a.zahlen_ohne_beleg.length, 0),
  einwaende: einwaende.length, fundstellen_nicht_gefunden: einwaende.filter(e => !e.fundstelle_ok).length,
  offen: leitfaden.offene_stellen.length, fragen: fragen.length, notizpunkte_nicht_verwendet: nichtVerwendet.length + '/' + notizpunkte.length,
  kalkulationszeilen_mit_befund: personal.concat(auftraege).filter(z => !z.ok).length,
  unterlagen_fehlen: checkliste.filter(c => !c.vorhanden).length + '/' + checkliste.length,
  menschlich_pruefen: menschlichPruefen.length,
};
const ff = analyse.foerderfaehigkeit || { einschaetzung: 'unklar', begruendung: '', kriterien: [] };
const bewertung = gutachten.bewertung || [];
const einreichungsreif = checks.offen === 0 && checks.belege_mit_befund === 0 && checks.zahlen_ohne_beleg === 0
  && ff.einschaetzung === 'voraussichtlich förderfähig' && !fragen.some(f => f.prioritaet === 1) && !bewertung.some(b => ['schwach', 'fehlt'].includes(b.note));
const status = einreichungsreif ? 'Entwurf vollständig – fachliche Freigabe durch den Berater erforderlich' : 'NICHT EINREICHUNGSREIF – offene Informationen, Befunde oder Schwächen (siehe Prüfliste)';
const kopf = {
  unternehmen: form.firma || '[OFFEN]',
  vorhabentitel: (red.kopf && red.kopf.vorhabentitel) || '[OFFEN]',
  akronym: (red.kopf && red.kopf.akronym) || '[OFFEN]',
  laufzeit: (lz ? lz + ' Monate' : '[OFFEN]') + (form.projektstart ? ', geplanter Start ' + form.projektstart : ''),
};

// 7) Word-Antragsformular: Platzhalter der Arbeitsvorlage füllen, .docx (ZIP, ohne Kompression) bauen
const wRun = (t, opt = {}) => `<w:r>${opt.b || opt.i || opt.hl || opt.c ? '<w:rPr>' + (opt.b ? '<w:b/>' : '') + (opt.i ? '<w:i/>' : '') + (opt.c ? '<w:color w:val="' + opt.c + '"/>' : '') + (opt.hl ? '<w:highlight w:val="' + opt.hl + '"/>' : '') + '</w:rPr>' : ''}<w:t xml:space="preserve">${esc(t)}</w:t></w:r>`;
const wPara = (text, opt = {}) => `<w:p>${opt.style ? '<w:pPr><w:pStyle w:val="' + opt.style + '"/></w:pPr>' : ''}${String(text).split(/(\[OFFEN[^\]]*\])/).filter(Boolean).map(t => /^\[OFFEN/.test(t) ? wRun(t, { hl: 'yellow' }) : wRun(t, opt)).join('')}</w:p>`;
const wTabelle = rows => `<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblBorders>${['top', 'left', 'bottom', 'right', 'insideH', 'insideV'].map(x => `<w:${x} w:val="single" w:sz="4" w:space="0" w:color="999999"/>`).join('')}</w:tblBorders></w:tblPr>` +
  rows.map((r, i) => `<w:tr>${r.map(c => `<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/></w:tcPr>${wPara(c, i === 0 ? { b: true } : {})}</w:tc>`).join('')}</w:tr>`).join('') + '</w:tbl>';
const absatzXml = t => String(t || '').split(/\n+/).filter(x => x.trim()).map(x => wPara(x)).join('') || wPara('[OFFEN]');
const blocks = {};
abschnitte.forEach(a => { blocks[a.platzhalter] = absatzXml(a.text); });
blocks.arbeitsplan = absatzXml((abschnitte.find(a => a.id === 'C') || {}).text) +
  wPara('Personalaufwand (Personenmonate aus den Unterlagen abgelesen, Summe vom Code gerechnet)', { b: true }) +
  wTabelle([['Person / Rolle', 'Personenmonate', 'Quelle'], ...personal.map(z => [z.rolle, z.personenmonate === null ? '[OFFEN]' : String(z.personenmonate).replace('.', ',') + ' PM', z.quelle_dok + (z.ok ? '' : ' ⚠')]),
    ['Summe', pm.toLocaleString('de-DE') + ' PM' + (lz ? ' ≈ ' + kalkulation.vollzeitaequivalent.toLocaleString('de-DE') + ' Vollzeitkräfte über ' + lz + ' Monate' : ''), 'Code']]) +
  (auftraege.length ? wPara('Aufträge an Dritte', { b: true }) + wTabelle([['Auftragnehmer', 'Betrag', 'Quelle'], ...auftraege.map(z => [z.auftragnehmer, z.betrag_eur === null ? '[OFFEN]' : eur(z.betrag_eur), z.quelle_dok + (z.ok ? '' : ' ⚠')]),
    ['Summe', eur(auftragSumme) + (kalkulation.anteil_auftraege !== null ? ' (' + kalkulation.anteil_auftraege + ' % der geplanten Kosten von ' + eur(k) + ')' : ''), 'Code']]) : '') +
  kalkulation.offen.map(o => wPara('[OFFEN: ' + o + ']')).join('');
blocks.offene_fragen =
  wPara('Status: ' + status, { b: true, c: einreichungsreif ? '0F766E' : 'B42318' }) +
  wPara('Erste Einschätzung der Förderfähigkeit (Agent 1 – Analyst)', { style: 'Heading2' }) +
  wPara('Gesamteinschätzung: ' + ff.einschaetzung + ' – ' + ff.begruendung, { b: true }) +
  wTabelle([['Kriterium', 'Status', 'Begründung', 'Fundstelle'], ...(ff.kriterien || []).map(k => [k.kriterium, k.status, k.begruendung, k.fundstelle])]) +
  wPara('Fachliche Bewertung des Entwurfs (Agent 3 – Reviewer)', { style: 'Heading2' }) +
  wTabelle([['Kriterium', 'Bewertung', 'Begründung'], ...bewertung.map(x => [x.kriterium, x.note, x.begruendung])]) +
  wPara('Erfordert menschliches Fachurteil', { style: 'Heading2' }) +
  (menschlichPruefen.map(m => wPara('☐ ' + m)).join('') || wPara('Keine.')) +
  wPara('Überarbeitung durch Agent 4 – Editor', { style: 'Heading2' }) +
  ((editor.aenderungen || []).map(c => wPara(`${c.abschnitt_id}: ${c.was}`)).join('') || wPara('Keine Änderungen protokolliert.')) +
  wPara('Gesprächsleitfaden für das nächste Kundengespräch', { style: 'Heading2' }) +
  leitfaden.gruppen.map(g => wPara(g.adressat, { style: 'Heading3' }) + g.fragen.map(f =>
    wPara(`${f.id} (Priorität ${f.prioritaet}${f.quelle === "Code-Regel" ? ", Code-Regel" : ""}): ${f.frage}`) + wPara(`Wofür: ${f.warum || '–'} · vervollständigt ${(f.abschnitte || []).join(', ')}`, { i: true, c: '555555' })).join('')).join('') +
  wPara('Noch offene Stellen im Entwurf', { style: 'Heading2' }) +
  (leitfaden.offene_stellen.length ? leitfaden.offene_stellen.map(o => wPara(`${o.abschnitt} ${o.titel}: ${o.was}`)).join('') : wPara('Keine [OFFEN]-Markierungen im Text; offene Punkte siehe Fragen und Einwände.')) +
  (nichtVerwendet.length ? wPara('Nicht in den Entwurf übernommene Notizpunkte (prüfen!)', { style: 'Heading2' }) + nichtVerwendet.map(z => wPara('⚠ ' + z, { c: 'B42318' })).join('') : '') +
  wPara('Fehlende Unterlagen (Nr. 6.1.1 a/d)', { style: 'Heading2' }) +
  (leitfaden.fehlende_unterlagen.map(u => wPara('☐ ' + u)).join('') || wPara('Alle Pflichtunterlagen liegen vor.')) +
  wPara('Einwände des fachlichen Prüfers', { style: 'Heading2' }) +
  (einwaende.map(e => wPara(`${e.abschnitt_id} · ${e.kategorie}${e.regel_id !== 'keine' ? ' (' + e.regel_id + ')' : ''}: ${e.einwand}`) + wPara('Verbesserung: ' + (e.verbesserung || '–') + (e.im_endtext ? '' : ' [vom Editor überarbeitet]'), { c: '0F766E' }) + wPara('Textstelle (Writer-Fassung): „' + e.textstelle + '“', { i: true, c: '555555' })).join('') || wPara('Keine.')) +
  wPara('Prüfhinweise und Code-Prüfung', { style: 'Heading2' }) +
  hinweise.map(h => wPara(h)).join('') +
  wPara(`Belege: ${checks.belege - checks.belege_mit_befund}/${checks.belege} ok · Zahlen ohne Beleg: ${checks.zahlen_ohne_beleg} · Kalkulationszeilen mit Befund: ${checks.kalkulationszeilen_mit_befund}`) +
  abschnitte.flatMap(a => a.aussagen.filter(x => !x.ok).map(x => wPara(`⚠ ${a.id}: ${x.befunde.join(' · ')} – „${x.satz}“`, { c: 'B42318' }))).join('') +
  wPara('Vorschläge der KI zur Bestätigung (nicht im Antragstext)', { style: 'Heading2' }) +
  (abschnitte.flatMap(a => a.vorschlaege.map(v => wPara(`${a.id}: ${v.text}`))).join('') || wPara('Keine.')) +
  wPara('Belegverzeichnis', { style: 'Heading2' }) +
  abschnitte.flatMap(a => a.aussagen.map(x => wPara(`${a.id} – ${x.satz} ← ${x.quelle_dok}: „${x.zitat}“`, { c: '555555' }))).join('') +
  wPara('Fachliche Freigabe', { style: 'Heading2' }) +
  wPara('Geprüft und freigegeben durch (Berater): ______________________   Datum: __________') +
  wPara('Entwurf mit KI-Unterstützung erstellt. Der Antragsteller haftet für alle Angaben (§ 264 StGB).', { i: true, c: '555555' });

let docXml = KB.docx.document;
for (const [key, val] of Object.entries(kopf)) docXml = docXml.split('{{' + key + '}}').join(esc(val));
for (const [key, xml] of Object.entries(blocks)) docXml = docXml.replace(new RegExp('<w:p>(?:(?!<w:p>).)*?\\{\\{' + key + '\\}\\}.*?</w:p>', 's'), xml);
const restPlatzhalter = (docXml.match(/\{\{[a-z_]+\}\}/g) || []);

const utf8 = s => { const o = []; for (const ch of String(s)) { let c = ch.codePointAt(0); if (c < 128) o.push(c); else if (c < 2048) o.push(192 | c >> 6, 128 | c & 63); else if (c < 65536) o.push(224 | c >> 12, 128 | c >> 6 & 63, 128 | c & 63); else o.push(240 | c >> 18, 128 | c >> 12 & 63, 128 | c >> 6 & 63, 128 | c & 63); } return o; };
const CRC = Array.from({ length: 256 }, (_, n) => { let c = n; for (let j = 0; j < 8; j++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; return c >>> 0; });
const crc32 = bytes => { let c = 0xFFFFFFFF; for (const x of bytes) c = CRC[(c ^ x) & 255] ^ (c >>> 8); return (c ^ 0xFFFFFFFF) >>> 0; };
function zip(files) {
  const out = [], central = []; let offset = 0;
  const u16 = n => [n & 255, n >> 8 & 255], u32 = n => [n & 255, n >> 8 & 255, n >> 16 & 255, n >>> 24 & 255];
  for (const [name, content] of files) {
    const nb = utf8(name), data = utf8(content), crc = crc32(data);
    const head = [...u16(20), ...u16(0x0800), ...u16(0), ...u16(0), ...u16(33), ...u32(crc), ...u32(data.length), ...u32(data.length), ...u16(nb.length), ...u16(0)];
    out.push(...u32(0x04034b50), ...head, ...nb, ...data);
    central.push(...u32(0x02014b50), ...u16(20), ...head, ...u16(0), ...u16(0), ...u16(0), ...u32(0), ...u32(offset), ...nb);
    offset += 30 + nb.length + data.length;
  }
  return out.concat(central, [...u32(0x06054b50), ...u16(0), ...u16(0), ...u16(files.length), ...u16(files.length), ...u32(central.length), ...u32(offset), ...u16(0)]);
}
const B64 = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/';
const base64 = by => { let s = ''; for (let i = 0; i < by.length; i += 3) { const n = by[i] << 16 | (by[i + 1] || 0) << 8 | (by[i + 2] || 0); s += B64[n >> 18 & 63] + B64[n >> 12 & 63] + (i + 1 < by.length ? B64[n >> 6 & 63] : '=') + (i + 2 < by.length ? B64[n & 63] : '='); } return s; };
const docxB64 = base64(zip([
  ['[Content_Types].xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/></Types>'],
  ['_rels/.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'],
  ['word/_rels/document.xml.rels', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>'],
  ['word/document.xml', docXml],
  ['word/styles.xml', KB.docx.styles],
]));
const dateiname = 'ZIM_Antragsentwurf_' + String(kopf.akronym !== '[OFFEN]' ? kopf.akronym : form.firma || 'Entwurf').replace(/[^A-Za-z0-9ÄÖÜäöüß_-]+/g, '_') + '.docx';
const MIME = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document';

// 8) HTML-Ansicht (Ergebnisseite in n8n)
function markiert(a) {
  let t = a.text; const m = [];
  const setze = (s, html) => { if (!s) return; const i = t.indexOf(s); if (i < 0) return; m.push(html); t = t.slice(0, i) + '\u0001' + (m.length - 1) + '\u0002' + t.slice(i + s.length); };
  einwaende.filter(e => e.abschnitt_id === a.id).forEach(e => setze(e.textstelle, `<span style="background:#fff1d6;border-bottom:2px solid #e8a33d" title="Einwand: ${esc(e.einwand)}">${esc(e.textstelle)}</span>`));
  a.aussagen.forEach(x => setze(x.satz, `<span style="border-bottom:2px solid ${x.ok ? '#8fd0c6' : '#e5484d'}" title="${esc(x.quelle_dok)}: „${esc(x.zitat)}“">${esc(x.satz)}</span>`));
  return esc(t).replace(/\[OFFEN[^\]]*\]/g, s => `<span style="background:#fff3a8">${s}</span>`).replace(/\u0001(\d+)\u0002/g, (s, i) => m[+i]).replace(/\n/g, '<br>');
}
const box = a => `<div style="border:1px solid #dde1e8;border-radius:8px;padding:10px 14px;margin:8px 0;background:#fff"><b>${esc(a.id)} · ${esc(a.titel)}</b><p style="margin:6px 0">${markiert(a)}</p>
${einwaende.filter(e => e.abschnitt_id === a.id).map(e => `<div style="font-size:13px;background:#fff8ec;padding:6px;border-radius:6px;margin:4px 0">⚑ <b>${esc(e.kategorie)}</b>${e.regel_id !== 'keine' ? ' (' + esc(e.regel_id) + ')' : ''}: ${esc(e.einwand)}<br><span style="color:#0f766e">→ ${esc(e.verbesserung || '')}${e.im_endtext ? '' : ' <i>(vom Editor überarbeitet)</i>'}</span></div>`).join('')}
${a.aussagen.filter(x => !x.ok).map(x => `<div style="font-size:13px;color:#b42318">⚠ Beleg: ${esc(x.befunde.join(' · '))}</div>`).join('')}
${a.zahlen_ohne_beleg.length ? `<div style="font-size:13px;color:#b42318">⚠ Zahlen ohne Beleg: ${esc(a.zahlen_ohne_beleg.join(', '))}</div>` : ''}
${a.vorschlaege.map(v => `<div style="font-size:13px;color:#1d4ed8">💡 Vorschlag zur Bestätigung (nicht im Text): ${esc(v.text)}</div>`).join('')}</div>`;
const teilKopf = id => { const t = G.teile.find(x => x.id === id); return `<h3 style="margin:22px 0 4px;border-bottom:2px solid #0f766e;padding-bottom:3px">${esc(id)} ${esc(t.titel)} <span style="font-weight:normal;font-size:12px;color:#666">${esc(t.wer)}</span></h3>`; };
const td = 'style="border:1px solid #dde1e8;padding:4px 8px"';
const html = `<div style="font-family:system-ui,sans-serif;max-width:980px;margin:auto;text-align:left;line-height:1.5;font-size:15px">
<h2 style="margin-bottom:2px">ZIM FuE-Einzelprojekt – Antragsentwurf und Gesprächsleitfaden</h2>
<div style="color:#555;font-size:13px">${esc(kopf.unternehmen)} · Vorhaben: ${esc(kopf.vorhabentitel)} (${esc(kopf.akronym)}) · Laufzeit: ${esc(kopf.laufzeit)}<br>${esc(G.status)}</div>
<p><a download="${esc(dateiname)}" href="data:${MIME};base64,${docxB64}" style="display:inline-block;background:#0f766e;color:#fff;padding:9px 16px;border-radius:8px;text-decoration:none;font-weight:600">⬇ Antragsformular als Word herunterladen (${esc(dateiname)})</a></p>
<p style="font-size:13px">${hinweise.map(esc).join('<br>')}</p>
<p style="font-size:13px;background:#f4f6f8;padding:8px;border-radius:6px"><b>Code-Prüfung:</b> ${checks.abschnitte} Abschnitte · ${checks.belege - checks.belege_mit_befund}/${checks.belege} Belege ok · ${checks.zahlen_ohne_beleg} Zahlen ohne Beleg · ${checks.einwaende} Einwände · ${checks.offen} offene Stellen · ${checks.fragen} Fragen · Notizpunkte nicht verwendet: ${checks.notizpunkte_nicht_verwendet} · Unterlagen fehlen: ${checks.unterlagen_fehlen}</p>
<p style="font-weight:700;padding:8px 12px;border-radius:8px;background:${einreichungsreif ? '#e6f4f2;color:#0f766e' : '#fdecea;color:#b42318'}">${esc(status)}</p>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;font-size:13.5px">
<div style="border:1px solid #dde1e8;border-radius:8px;padding:8px 12px;background:#fff"><b>Förderfähigkeit (Analyst): ${esc(ff.einschaetzung)}</b><br><span style="color:#555">${esc(ff.begruendung)}</span>${(ff.kriterien || []).map(k => `<div>${k.status === 'erfüllt' ? '✓' : k.status === 'unklar' ? '?' : '✗'} ${esc(k.kriterium)} <span style="color:#777">(${esc(k.fundstelle)})</span></div>`).join('')}</div>
<div style="border:1px solid #dde1e8;border-radius:8px;padding:8px 12px;background:#fff"><b>Fachliche Bewertung (Reviewer)</b>${bewertung.map(x => `<div>${x.note === 'stark' ? '🟢' : x.note === 'ausreichend' ? '🟡' : '🔴'} ${esc(x.kriterium)}: <b>${esc(x.note)}</b> <span style="color:#777">– ${esc(x.begruendung)}</span></div>`).join('')}</div></div>
${menschlichPruefen.length ? `<div style="font-size:13.5px;margin-top:10px;border:1px solid #c7d6fb;background:#f3f6ff;border-radius:8px;padding:8px 12px"><b>Erfordert menschliches Fachurteil</b>${menschlichPruefen.map(m => `<div>☐ ${esc(m)}</div>`).join('')}</div>` : ''}

<div style="border:2px solid #0f766e;border-radius:10px;padding:10px 16px;background:#f2fbf9">
<h3 style="margin:4px 0">Gesprächsleitfaden für das nächste Kundengespräch</h3>
${leitfaden.gruppen.map(g => `<div style="margin-top:8px"><b>${esc(g.adressat)}</b>${g.fragen.map(f => `<div style="margin:4px 0 4px 10px">☐ <b>${f.id}</b> (Prio ${f.prioritaet})${f.quelle === "Code-Regel" ? " <i>[Code-Regel]</i>" : ""} ${esc(f.frage)}<br><span style="font-size:12.5px;color:#555">Wofür: ${esc(f.warum)} · vervollständigt ${esc((f.abschnitte || []).join(', '))}</span></div>`).join('')}</div>`).join('')}
${nichtVerwendet.length ? `<div style="margin-top:10px;color:#b42318"><b>⚠ Notizpunkte, die im Entwurf noch fehlen</b>${nichtVerwendet.map(z => `<div style="margin-left:10px">• ${esc(z)}</div>`).join('')}</div>` : ''}
<div style="margin-top:10px"><b>Unterlagen anfordern</b>${leitfaden.fehlende_unterlagen.map(u => `<div style="margin-left:10px">☐ ${esc(u)}</div>`).join('') || ' – keine'}</div>
${leitfaden.offene_stellen.length ? `<div style="margin-top:10px"><b>Noch offen im Entwurf</b>${leitfaden.offene_stellen.map(o => `<div style="margin-left:10px">• ${esc(o.abschnitt)}: ${esc(o.was)}</div>`).join('')}</div>` : ''}
</div>

${teilKopf('A')}${abschnitte.filter(a => a.teil === 'A').map(box).join('')}
${teilKopf('B')}${abschnitte.filter(a => a.teil === 'B').map(box).join('')}
${teilKopf('C')}${abschnitte.filter(a => a.teil === 'C').map(box).join('')}
<table style="border-collapse:collapse;font-size:13.5px;margin:6px 0"><tr><th ${td}>Person / Rolle</th><th ${td}>Personenmonate</th><th ${td}>Beleg</th></tr>${personal.map(z => `<tr><td ${td}>${esc(z.rolle)}</td><td ${td}>${z.personenmonate === null ? '<span style="background:#fff3a8">[OFFEN]</span>' : z.personenmonate + ' PM'}</td><td ${td} title="„${esc(z.zitat)}“">${esc(z.quelle_dok)} ${z.ok ? '✓' : '⚠'}</td></tr>`).join('')}
<tr><td ${td}><b>Summe (Code)</b></td><td ${td}><b>${pm} PM</b>${lz ? ' ≈ ' + kalkulation.vollzeitaequivalent + ' Vollzeitkräfte' : ''}</td><td ${td}></td></tr>
${auftraege.map(z => `<tr><td ${td}>Auftrag: ${esc(z.auftragnehmer)}</td><td ${td}>${z.betrag_eur === null ? '[OFFEN]' : eur(z.betrag_eur)}</td><td ${td}>${esc(z.quelle_dok)} ${z.ok ? '✓' : '⚠'}</td></tr>`).join('')}</table>
${teilKopf('D')}<p style="font-size:13.5px">Im Word-Dokument: Gesprächsleitfaden, offene Stellen, fehlende Unterlagen, Einwände, Prüfhinweise, KI-Vorschläge, Belegverzeichnis und Feld für die fachliche Freigabe.</p>
<p style="font-size:12px;color:#666">Entwurf zur Prüfung durch den Berater. Der Antragsteller haftet für alle Angaben (§ 264 StGB). KI schreibt, Code rechnet und prüft, der Berater entscheidet. Keine automatische Nachricht an den Kunden, keine Einreichung.</p></div>`;

return [{
  json: { status, einreichungsreif, foerderfaehigkeit: ff, bewertung, menschlich_pruefen: menschlichPruefen, editor_aenderungen: editor.aenderungen || [],
          kopf, checks, hinweise, checkliste, kalkulation, leitfaden, abschnitte, einwaende, fragen, dokumente: docs, rest_platzhalter: restPlatzhalter, dateiname, html },
  binary: { antrag: { data: docxB64, mimeType: MIME, fileName: dateiname, fileExtension: 'docx' } },
}];
