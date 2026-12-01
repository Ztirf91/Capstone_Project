// n8n-Code-Knoten "Belegprüfung + Antragsformular" – KEINE KI.
// build_workflow.py ersetzt __KB__ und __DOKUMENTE__ und bettet die Datei in workflow.json ein.
// Ausgabe: JSON, HTML (Antrag + Beraterblatt), Word-Antrag (A–C gereinigt) + binary.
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
// Zitatprüfung: Teile (mit „…“ getrennt) müssen je wörtlich in der Quelle stehen; Aufzählungszeichen ignoriert;
// höchstens EIN Wort mit Tippfehler (Editierdistanz ≤ 2) toleriert → markiert als 'Tippfehler im Zitat'.
const normQ = s => norm(String(s || '').replace(/(^|\n)\s*[-•*]\s+/g, ' '));
const lev = (a, b) => { const m = a.length, n = b.length; if (Math.abs(m - n) > 2) return 3; let p = Array.from({ length: n + 1 }, (_, j) => j);
  for (let i = 1; i <= m; i++) { const c = [i]; for (let j = 1; j <= n; j++) c[j] = Math.min(p[j] + 1, c[j - 1] + 1, p[j - 1] + (a[i - 1] === b[j - 1] ? 0 : 1)); p = c; } return p[n]; };
function zitatPruefen(quelle, zitat) {
  const q = normQ(quelle);
  const teile = normQ(zitat).split(/\s*(?:…|\.\.\.|\[…\]|\|)\s*|\s+\/\s+/).map(x => x.trim()).filter(x => x.length >= 4);
  if (!teile.length) return { ok: false, tippfehler: false };
  let tipp = 0;
  for (const teil of teile) {
    if (q.includes(teil)) continue;
    const w = teil.split(' ');
    let treffer = false;
    for (let i = 0; i < w.length && !treffer; i++) {
      const [vor, nach] = [w.slice(0, i).join(' '), w.slice(i + 1).join(' ')];
      const BS = String.fromCharCode(92), escRe = s => s.split('').map(ch => '.*+?^$()|[]{}'.includes(ch) || ch === BS ? BS + ch : ch).join('');
      const re = new RegExp((vor ? escRe(vor) + ' ' : '') + '([^ ]+)' + (nach ? ' ' + escRe(nach) : ''));
      const m = q.match(re);
      if (m && lev(m[1], w[i]) <= 2 && !/\d/.test(w[i])) treffer = true;
    }
    if (!treffer) return { ok: false, tippfehler: false };
    tipp++;
  }
  return { ok: tipp <= 1, tippfehler: tipp === 1 };
}
const esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const eur = n => Math.round(n).toLocaleString('de-DE') + ' €';
const splitSaetze = t => String(t || '').split(/(?<=[.!?])\s+/).map(s => s.trim()).filter(Boolean);
const FLOSKEL = /im vorliegenden wissen|für den antrag|muss (?:ergänzt|konkretisiert)|noch zu (?:ergänzen|konkretisieren)|typischerweise|diese punkte müssen|ist noch \[offen/i;
const istFachwissen = x => x.quelle_dok === 'Fachwissen' || x.art === 'fachliche Herleitung';
const istVersuchssatz = s => /(versuch|labor|vorarbeit|gemessen|messwert|zurückgewonnen|geprüft|fehlalarm|prototype|muster)/i.test(s);

const form = $('Unterlagen eingeben').first().json;

// Planungsmodul (deterministisch; build_workflow.py fügt n8n/planung/planung.js ein; Regeln: KB.foerderregeln)
__PLANUNG__
const planung = (() => {
  try {
    const roh = form.planung || (form.planung_json && String(form.planung_json).trim() ? String(form.planung_json) : null);
    if (!roh) return null;
    const pin = typeof roh === 'string' ? JSON.parse(roh) : roh;
    return Planung.berechne(pin.planung || pin, KB.foerderregeln, form);
  } catch (e) { return { fehler: 'Planungsdaten nicht lesbar: ' + e.message }; }
})();
const inhalt = n => JSON.parse($(n).first().json.choices[0].message.content);
const analyse = inhalt('KI 1 · Analyst');
const research = (() => { try { return inhalt('KI 1b · Research'); } catch (e) { return { suchplan: [], vergleich_stand_technik: [], markt_bedarf: [], fragen_an_berater: [], hinweis: '' }; } })();
const strategy = (() => { try { return inhalt('KI 1c · Strategy'); } catch (e) { return { foerderstory: '', plan: [], spannungen_strategie: [], prioritaeten_berater: [], gate_a_checkliste: [] }; } })();
const writer = inhalt('KI 2 · Writer');
const gutachten = inhalt('KI 3 · Reviewer');
const editor = JSON.parse($input.first().json.choices[0].message.content);
const red = (editor.abschnitte || []).length ? editor : writer;
const pr = { einwaende: gutachten.einwaende || [], fragen: (analyse.fragen || []).concat(gutachten.fragen || []) };
const docs = dokumente(form);
const G = KB.gliederung;
const spannungen = analyse.spannungen || [];
const luecken = analyse.luecken || [];
const hatN2 = docs.some(d => d.id === 'N2');
const hatR1 = docs.some(d => d.id === 'R1');
const expertGates = {
  A_strategy: { titel: 'Gate A – Strategy freigeben', status: 'offen', checkliste: strategy.gate_a_checkliste || [], story: strategy.foerderstory || '',
    plain: 'Welche Geschichte erzählen wir dem Gutachter? Story + Argumentplan abhaken.' },
  B_research: { titel: 'Gate B – Research übernehmen', status: hatR1 ? 'R1 freigegeben' : 'offen', fragen: research.fragen_an_berater || [], hinweis: research.hinweis || 'Treffer ungeprüft',
    plain: hatR1
      ? 'Freigegebene Zeilen liegen als Dokument R1 vor und dürfen in A6/A7/A1.'
      : 'Tabelle unten: Link öffnen → Zeile übernehmen oder streichen. Übernommenes als gate_b_freigabe (R1) einspielen.' },
  C_kunde: { titel: 'Gate C – Kundenkontakt', status: hatN2 ? 'Rücklauf N2 vorhanden' : 'offen', hinweis: 'Fragen selbst senden. Antworten als antworten_runde2 / N2 einspielen und Lauf wiederholen.',
    plain: 'Max. 8 Fragen schärfen und senden. KI mailt nicht. Rücklauf = Runde 2.' },
  D_freigabe: { titel: 'Gate D – Fachliche Freigabe', status: 'offen', hinweis: 'Unterschrift vor kundenreifem Pack; Antragsteller haftet (§ 264 StGB).',
    plain: 'Darf dieses Pack als kundenreif gelten?' },
};

// Generische Notiz-Muster (nicht fallspezifisch)
const ANREIZ = /\bsowieso\b|\bohnehin\b|auch ohne förderung|eigentlich.{0,40}(kaufen|anschaffen|machen|starten|beginnen)/i;
const NOTIZSTIL = /^(?:(?:Fr|Hr)\.\s*\p{Lu}[\p{L}-]+|Frau\s+\p{Lu}[\p{L}-]+|Herr\s+\p{Lu}[\p{L}-]+)\s*:|^(?:Idee|Patente?|Problem|Markt|Verfahren)\s*:|weiß man nicht|haben selbst keine|\bgeht bei\b/u;

// Rechenwerte: nur aus belegten Kalkulationszeilen (Zitat wörtlich, Wert im Zitat)
const kalRoh = red.kalkulation || { personal: [], auftraege: [] };
const zeileOk = (z, feld) => { const d = docs.find(x => x.id === z.quelle_dok); return !!d && zitatPruefen(d.text, z.zitat).ok && z[feld] !== null && zahlen(z.zitat).some(q => q.wert === z[feld]); };
const pm0 = (kalRoh.personal || []).filter(z => zeileOk(z, 'personenmonate')).reduce((n, z) => n + z.personenmonate, 0);
const auf0 = (kalRoh.auftraege || []).filter(z => zeileOk(z, 'betrag_eur')).reduce((n, z) => n + z.betrag_eur, 0);
const lz0 = Number(form.laufzeit_monate) || 0;
const fte0 = lz0 ? Math.round(pm0 / lz0 * 10) / 10 : 0;
const RECHENWERTE = new Set([pm0, auf0, lz0, fte0, Number(form.geplante_kosten_eur) || 0].filter(Boolean));

// 1) Belege + Antragsfließtext ohne Befund-Sätze
const abschnitte = G.abschnitte.map(g => {
  const a = (red.abschnitte || []).find(x => x.id === g.id) || { text: '', aussagen: [], vorschlaege: [] };
  const aussagen = (a.aussagen || []).map(x => {
    const befunde = [];
    const d = docs.find(k => k.id === x.quelle_dok);
    if (istFachwissen(x)) {
      befunde.push('Fachwissen/Hypothese gehört aufs Beraterblatt, nicht in den Antrag');
      if (zahlen(x.satz).length) befunde.push('Fachliche Herleitung enthält Zahlen – Projektfakt ohne Beleg?');
    } else if (!d) befunde.push('Quelle ' + x.quelle_dok + ' unbekannt');
    else { const zp = zitatPruefen(d.text, x.zitat); if (!zp.ok) befunde.push('Zitat nicht wörtlich in ' + x.quelle_dok); else if (zp.tippfehler) x.hinweis_zitat = 'Tippfehler im Zitat toleriert – Wortlaut prüfen'; }
    const verankert = norm(a.text).includes(norm(x.satz));
    if (/\b(wir|uns|unser\w*|ich)\b/i.test(x.satz)) befunde.push('Notizsatz in Ich-/Wir-Form übernommen – umformulieren');
    if (FLOSKEL.test(x.satz)) befunde.push('Meta-Floskel – Antragssatz neu formulieren oder streichen');
    const zq = zahlen(x.zitat).map(z => z.wert);
    const zz = new Set(zq);
    if (x.art === 'Rechnung') { zz.add(Math.round(zq.reduce((n, v) => n + v, 0) * 10) / 10); RECHENWERTE.forEach(v => zz.add(v)); }
    if (!istFachwissen(x)) zahlen(x.satz).filter(z => !zz.has(z.wert)).forEach(z => befunde.push('Zahl ' + z.roh + (x.art === 'Rechnung' ? ' rechnerisch nicht nachvollziehbar' : ' nicht im Zitat')));
    if (ANREIZ.test(x.satz)) befunde.push('Anreizeffekt-Aussage gehört nicht in den Antrag – Beraterblatt + Kundenfrage');
    return { ...x, ok: befunde.length === 0, befunde, verankert, gesperrt: befunde.length > 0 || istFachwissen(x) };
  });
  splitSaetze(a.text).filter(z => ANREIZ.test(z) && !aussagen.some(x => norm(x.satz) === norm(z))).forEach(z => aussagen.push({ satz: z, quelle_dok: '–', zitat: '–', art: 'unbelegt', ok: false, gesperrt: true, befunde: ['Anreizeffekt-Aussage gehört nicht in den Antrag – Beraterblatt + Kundenfrage'], verankert: true }));
  const wirSaetze = splitSaetze(a.text).filter(z => /(?<!\p{L})(wir|uns|unser\p{L}*|ich)(?!\p{L})/iu.test(z) && !aussagen.some(x => x.satz === z));
  wirSaetze.forEach(z => aussagen.push({ satz: z, quelle_dok: '–', zitat: '–', art: 'unbelegt', ok: false, gesperrt: true, befunde: ['Notizsatz in Ich-/Wir-Form übernommen – umformulieren'], verankert: true }));

  // Fließtext für den Antrag: Sätze mit Befund / Fachwissen / reiner Meta-Floskel raus
  const gesperrtNorm = new Set(aussagen.filter(x => x.gesperrt).map(x => norm(x.satz)));
  const antragSaetze = splitSaetze(a.text).filter(s => {
    if (gesperrtNorm.has(norm(s))) return false;
    if (FLOSKEL.test(s) && /\[OFFEN/.test(s) && s.replace(/\[OFFEN[^\]]*\]/g, '').trim().length < 40) return false;
    if (FLOSKEL.test(s) && !aussagen.some(x => !x.gesperrt && norm(x.satz) === norm(s))) return false;
    return true;
  });
  let antragstext = antragSaetze.join(' ').trim();
  const offen = [...String(antragstext || a.text).matchAll(/\[OFFEN:?\s*([^\]]*)\]/g)].map(m => m[1].trim() || 'Angabe fehlt');
  const belegt = new Set(aussagen.filter(x => x.ok).flatMap(x => zahlen(x.satz).concat(zahlen(x.zitat)).map(z => z.wert)));
  const ohneBeleg = zahlen(String(antragstext).replace(/\[OFFEN[^\]]*\]/g, ' ')).filter(z => !belegt.has(z.wert)).map(z => z.roh);
  // Vorschläge: Writer-Vorschläge + gesperrte Fachwissen-Sätze
  const vorschlaege = (a.vorschlaege || []).map(v => ({ text: v.text || v }))
    .concat(aussagen.filter(x => istFachwissen(x) || (x.gesperrt && x.befunde.some(b => /Fachwissen|Meta-Floskel|Zahl .* nicht im Zitat/.test(b))))
      .map(x => ({ text: '[aus Antrag entfernt] ' + x.satz })));
  const notizstil = g.id === 'C' ? [] : splitSaetze(antragstext).filter(s => NOTIZSTIL.test(s));
  const wortgleich = aussagen.filter(x => !x.gesperrt && String(x.zitat).length > 50 && norm(x.satz) === norm(x.zitat)).length;
  return { id: g.id, teil: g.teil, titel: g.titel, platzhalter: g.platzhalter, text: a.text, antragstext, aussagen, vorschlaege, zahlen_ohne_beleg: ohneBeleg, offen,
    notizstil, wortgleich, argumentation: g.argumentation || [], entfernt: aussagen.filter(x => x.gesperrt).map(x => x.satz) };
});

// 1a) Rechnung durch Code: Personalaufwand in C, falls nicht schon genannt
const abC = abschnitte.find(a => a.id === 'C');
if (abC && pm0 > 0 && !zahlen(abC.antragstext).some(z => z.wert === pm0)) {
  const satz = `Der Personalaufwand beträgt insgesamt ${pm0} Personenmonate` + (lz0 ? `, das entspricht ${fte0.toFixed(1).replace('.', ',')} Vollzeitäquivalenten über ${lz0} Monate.` : '.');
  abC.antragstext = (abC.antragstext ? abC.antragstext + ' ' : '') + satz;
  abC.aussagen.push({ satz, quelle_dok: 'Code', zitat: 'Summe der belegten Kalkulationszeilen', art: 'Rechnung', ok: true, gesperrt: false, befunde: [], verankert: true, vom_code: true });
}

// 1b) Notizpunkte + Aussagekerne (Warnsignale)
const alleZitate = abschnitte.flatMap(a => a.aussagen.map(x => norm(x.zitat))).concat(((red.kalkulation || {}).personal || []).concat((red.kalkulation || {}).auftraege || []).map(z => norm(z.zitat)));
const notizpunkte = String(form.notizen || '').split(/\n/).map(z => z.replace(/^\s*[-•*]\s*/, '').trim()).filter(z => z.length > 25 && !/^Erstgespräch/i.test(z));
const entwurfNorm = norm(abschnitte.map(a => a.antragstext || a.text).join(' '));
const woerter = z => norm(z).split(/[^a-zäöüß0-9]+/).filter(w => w.length >= 5);
const nichtVerwendet = notizpunkte.filter(z => !ANREIZ.test(z) && !alleZitate.some(q => q.length > 8 && (norm(z).includes(q) || q.includes(norm(z))))
  && woerter(z).filter(w => entwurfNorm.includes(w)).length < 0.6 * woerter(z).length);

const WARNSIGNALE = [
  { id: 'risiko_gering', re: /risiko.{0,40}gering|gering.{0,20}risiko|bewährte\s+pyrolyse|bewährte\s+technik/i, kerne: ['gering', 'bewährt'], abschnitte: ['A4'], label: 'technisches Risiko gering / bewährte Technik' },
  { id: 'nichts_vergleichbares', re: /nichts vergleichbares|wären die ersten|weltweit nichts/i, kerne: ['vergleichbar', 'ersten', 'weltweit'], abschnitte: ['A6', 'A7'], label: 'nichts Vergleichbares' },
  { id: 'landesfoerderung', re: /landesprogramm|landesförderung|laboranlage.{0,40}förderung|förderung.{0,40}laboranlage/i, kerne: ['landes', 'laboranlage'], abschnitte: ['A5', 'A8', 'C'], label: 'parallele Landesförderung' },
];
const kernBefunde = [];
WARNSIGNALE.forEach(w => {
  const treffer = notizpunkte.find(n => w.re.test(n));
  if (!treffer) return;
  const ok = w.abschnitte.some(id => {
    const t = norm((abschnitte.find(a => a.id === id) || {}).antragstext || '');
    return w.kerne.some(k => t.includes(k));
  });
  if (!ok) {
    kernBefunde.push({ id: w.id, label: w.label, notiz: treffer, abschnitte: w.abschnitte });
    // Kernsatz in den ersten Zielabschnitt setzen, wenn fehlend
    const ziel = abschnitte.find(a => a.id === w.abschnitte[0]);
    if (ziel && !norm(ziel.antragstext).includes(norm(treffer).slice(0, 40))) {
      const satz = 'Nach Angaben des Unternehmens: ' + treffer.replace(/^(?:Fr|Hr)\.\s*\w+:\s*[„"]?|[„"]$/g, '').trim();
      ziel.antragstext = (ziel.antragstext ? ziel.antragstext + ' ' : '') + satz;
      ziel.aussagen.push({ satz, quelle_dok: 'N1', zitat: treffer, art: 'Kundenangabe', ok: true, gesperrt: false, befunde: [], verankert: true, vom_code: true });
    }
  }
});

// 1c) Kein leerer Abschnitt: Lücken des Analysten (sonst Leitfragen) als [OFFEN] einsetzen
abschnitte.forEach(a => {
  const woerterOhneOffen = String(a.antragstext || '').replace(/\[OFFEN[^\]]*\]/g, ' ').split(/\s+/).filter(Boolean).length;
  if (woerterOhneOffen >= 5 || /\[OFFEN/.test(a.antragstext || '')) return;
  const was = luecken.filter(l => l.abschnitt_id === a.id).map(l => l.was_fehlt + (l.adresse ? ' (' + l.adresse + ')' : ''));
  const offenText = '[OFFEN: ' + (was.length ? was.join('; ') : a.argumentation.join('; ')) + ']';
  a.antragstext = ((a.antragstext || '') + ' ' + offenText).trim();
  a.vom_code_offen = true;
});
abschnitte.forEach(a => { a.offen = [...String(a.antragstext || '').matchAll(/\[OFFEN:?\s*([^\]]*)\]/g)].map(m => m[1].trim() || 'Angabe fehlt'); });

// 1d) Generische Notiz-Regeln → Hinweise, Recherche, Code-Fragen
const notizHinweise = [], codeFragen = [], codeRecherche = [];
const NOTIZREGELN = [
  { id: 'anreiz', re: ANREIZ,
    hinweis: n => `⚠ Anreizeffekt gefährdet (Nr. 4): „${n}“ – nicht in den Antrag. Der Kunde muss erklären, was ohne Förderung anders wäre; keine Begründung vorformulieren (Risiko § 264 StGB).`,
    frage: () => ({ frage: 'Was würde sich ohne Förderung an Startzeitpunkt, Umfang oder Ausgaben ändern? Ist die genannte Anschaffung bzw. Maßnahme unabhängig vom FuE-Projekt bereits beschlossen?', adressat: 'Kunde: Geschäftsführung', prioritaet: 1, abschnitte: ['A8'], warum: 'Anreizeffekt (Nr. 4) – würde das Vorhaben ohnehin so durchgeführt, ist es nicht förderfähig.' }),
    abgedeckt: /ohne förderung/i },
  { id: 'markt_unbelegt', re: /markt.{0,40}(riesig|enorm|gigantisch|sehr groß)|(riesig|enorm|gigantisch).{0,30}markt/i,
    hinweis: n => `ℹ Unbelegte Marktaussage „${n}“ – keine Zahl erfinden; Marktvolumen öffentlich recherchieren.`,
    recherche: () => ({ frage: 'Marktvolumen bzw. Stückzahlen im Zielmarkt mit öffentlicher Quelle belegen (Kundenaussage nur qualitativ).', adressat: 'Recherche', prioritaet: 1, abschnitte: ['A1', 'B1'], warum: 'Eine Marktaussage ohne Zahl und Quelle trägt im Antrag nicht.' }) },
  { id: 'vermutung', re: /vermutlich|vermuten|wahrscheinlich|nicht geprüft|noch nicht gemessen|nicht gemessen/i,
    frage: n => ({ frage: `Zur Notiz „${n}“: Wurde das inzwischen geprüft bzw. gemessen (mit Ergebnis)? Wenn nein: Soll die Klärung Teil des FuE-Projekts sein?`, adressat: 'Kunde: Entwicklung/Technik', prioritaet: 1, abschnitte: ['A4'], warum: 'Eine Vermutung darf im Antrag nicht als Tatsache stehen; eine geprüfte Ursache stärkt das Risikoargument.' }),
    abgedeckt: /geprüft|überprüft|ursache/i, wortbezug: 2 },
  { id: 'loi', re: /interesse bekundet|würde.{0,30}muster.{0,20}testen|schreiben gibt es (noch )?nicht|absichtserklärung/i,
    frage: () => ({ frage: 'Kann der interessierte Pilotkunde eine schriftliche Absichtserklärung (Letter of Intent) abgeben?', adressat: 'Kunde: Geschäftsführung', prioritaet: 2, abschnitte: ['A5', 'B3'], warum: 'Belegt den Marktbedarf im Markteinführungskonzept (Nr. 6.1.1 e).' }),
    abgedeckt: /absichtserklärung|letter of intent|\bloi\b/i },
];
NOTIZREGELN.forEach(r => notizpunkte.filter(n => r.re.test(n)).forEach(n => {
  if (r.hinweis) notizHinweise.push(r.hinweis(n));
  if (r.recherche) codeRecherche.push({ ...r.recherche(n), quelle: 'Code-Regel' });
  if (r.frage) codeFragen.push({ regel: r, notiz: n, f: { ...r.frage(n), zu: n } });
}));

// 2) Einwände und Fragen (Kunde max. 8, Recherche/Berater getrennt)
const einwaende = (pr.einwaende || []).map(e => {
  const abW = (writer.abschnitte || []).find(a => a.id === e.abschnitt_id);
  const abE = abschnitte.find(a => a.id === e.abschnitt_id);
  const imEntwurf = !!abW && norm(abW.text).includes(norm(e.textstelle));
  return { ...e, regel_id: e.fundstelle || 'keine', fundstelle_ok: imEntwurf, im_endtext: !!abE && norm(abE.antragstext || abE.text).includes(norm(e.textstelle)) };
});
// Leitplanke: beim Anreizeffekt keine vorformulierte Begründung durch die KI
spannungen.forEach(s => {
  if (ANREIZ.test(s.aussage || '') || /anreiz/i.test((s.warum_foerderung || '') + ' ' + (s.hypothese_blatt || '')))
    s.hypothese_blatt = 'Nur der Kunde kann das wahrheitsgemäß beantworten – keine Begründung vorformulieren (Erklärung zum Anreizeffekt, Risiko § 264 StGB).';
});
const menschlichPruefen = (gutachten.menschliches_urteil || []).map(m => 'Fachurteil: ' + m)
  .concat(spannungen.filter(s => s.hypothese_blatt).map(s => `Prüffrage zu Spannung ${s.abschnitt_id} („${s.aussage}“): ${s.hypothese_blatt}`));

const wortSet = t => new Set(norm(t).replace(/[^a-zäöüß0-9]+/g, ' ').split(' ').filter(w => w.length > 4));
const aehnlich = (a, b) => { const A = wortSet(a), B = wortSet(b); if (!A.size || !B.size) return false; let n = 0; A.forEach(w => { if (B.has(w)) n++; }); return n / Math.min(A.size, B.size) >= 0.6; };
const kiFragen = [];
const pushFrage = (f, quelle) => {
  if (kiFragen.some(g => g.adressat === f.adressat && aehnlich(g.frage, f.frage))) return;
  kiFragen.push({ ...f, quelle });
};
(analyse.fragen || []).forEach(f => pushFrage(f, 'Analyst (KI)'));
(gutachten.fragen || []).forEach(f => pushFrage(f, 'Reviewer (KI)'));
// Code-Regeln aus den Notizen: nur, wenn keine KI-Frage den Punkt schon abdeckt
codeFragen.forEach(({ regel, notiz, f }) => {
  const nw = woerter(notiz);
  const abgedeckt = kiFragen.some(g => regel.abgedeckt.test(g.frage) && (!regel.wortbezug || nw.filter(w => norm(g.frage).includes(w.slice(0, 6))).length >= regel.wortbezug));
  if (!abgedeckt) pushFrage(f, 'Code-Regel');
});
// Code-Regel: nur echte Versuchsvorarbeit ohne Messwert
abschnitte.forEach(a => a.aussagen.filter(x => x.art === 'eigene Vorarbeit' && !x.gesperrt && zahlen(x.satz).length === 0 && istVersuchssatz(x.satz)).forEach(x => {
  const abgedeckt = kiFragen.some(f => /(gemessen|messwert|quote|rate)/i.test(f.frage) && /ursache/i.test(f.frage)
    && woerter(x.satz).some(w => norm(f.frage).includes(w.slice(0, 7))));
  if (!abgedeckt) pushFrage({
    frage: `Zur Vorarbeit „${x.satz}“: Wurde dazu ein Messwert erhoben (mit Bezugsgröße)? Ist die Ursache bekannt, oder soll sie im FuE-Projekt erst untersucht werden?`,
    adressat: 'Kunde: Entwicklung/Technik', prioritaet: 1, abschnitte: [a.id], zu: x.satz,
    warum: 'Entscheidet, was als gesicherte Vorarbeit und was als offene technische Frage in den Antrag kommt.',
  }, 'Code-Regel');
}));

const istKunde = f => /^Kunde:/.test(f.adressat || '');
// Runde 2: Fragen, die N2 bereits beantwortet, nicht erneut stellen (auf dem Blatt als erledigt ausweisen)
const n2Doc = docs.find(d => d.id === 'N2');
const n2Zeilen = n2Doc ? String(n2Doc.text).split(/\n+/).map(z => z.trim()).filter(z => z.length > 20) : [];
const STOP = new Set(['welche', 'welcher', 'welches', 'wurde', 'wurden', 'inzwischen', 'konkret', 'konkrete', 'bitte', 'haben', 'sollen', 'sowie', 'gegenüber', 'zur', 'notiz', 'geprüft', 'gemessen', 'ergebnis', 'projekt', 'projekts', 'vorhaben', 'vorhabens', 'kunde', 'kunden']);
const kernWoerter = s => [...wortSet(s)].filter(w => !STOP.has(w));
const beantwortet = f => {
  if (!n2Zeilen.length) return null;
  if (/ohne förderung/i.test(f.frage)) return n2Zeilen.find(z => /ohne (förderung|zim)/i.test(z)) || null;
  if (/absichtserklärung|letter of intent|\bloi\b/i.test(f.frage)) return n2Zeilen.find(z => /absichtserklärung|letter of intent|\bloi\b/i.test(z) && /(unterschrieb|liegt vor|unterzeichnet)/i.test(z)) || null;
  if (/vergleichs(verfahren|lösung)|kennen sie selbst/i.test(f.frage)) return n2Zeilen.find(z => /bekannt sind uns|kennen wir|vergleichs/i.test(z)) || null;
  if (f.quelle === 'Code-Regel' && f.zu) {
    const nw = kernWoerter(f.zu);
    const z = n2Zeilen.find(z => /gemessen|geprüft|messung|messwert|untersuch/i.test(z) && nw.some(w => norm(z).includes(w.slice(0, 6))));
    if (z) return z;
  }
  const kw = kernWoerter(f.frage);
  if (kw.length < 3) return null;
  return n2Zeilen.find(z => { const zw = wortSet(z); return kw.filter(w => [...zw].some(v => v.slice(0, 6) === w.slice(0, 6))).length / kw.length >= 0.5; }) || null;
};
const erledigt = [];
kiFragen.filter(istKunde).forEach(f => { const z = beantwortet(f); if (z) { f.erledigt_durch_n2 = z; erledigt.push({ frage: f.frage, antwort: z }); } });
const kundenRoh = kiFragen.filter(f => istKunde(f) && !f.erledigt_durch_n2).sort((a, b) => (a.prioritaet - b.prioritaet) || ((a.quelle === 'Code-Regel' ? 0 : 1) - (b.quelle === 'Code-Regel' ? 0 : 1))).slice(0, 8);
const rechercheFragen = kiFragen.filter(f => f.adressat === 'Recherche').concat(codeRecherche)
  .concat(luecken.filter(l => l.adresse === 'recherche').map(l => ({
    frage: l.was_fehlt, adressat: 'Recherche', prioritaet: 2, abschnitte: [l.abschnitt_id],
    warum: 'Öffentliche Quelle – nicht den Kunden recherchieren lassen.', quelle: 'Analyst-Lücke',
  })));
const beraterFragen = kiFragen.filter(f => f.adressat === 'Entscheidung Berater')
  .concat(luecken.filter(l => l.adresse === 'berater').map(l => ({
    frage: l.was_fehlt, adressat: 'Entscheidung Berater', prioritaet: 2, abschnitte: [l.abschnitt_id],
    warum: 'Strategie/Haftung – Berater entscheidet.', quelle: 'Analyst-Lücke',
  })));
const ohneDubletten = l => l.filter((f, i) => !l.slice(0, i).some(g => aehnlich(g.frage, f.frage)));
const fragen = kundenRoh.concat(ohneDubletten(rechercheFragen)).concat(ohneDubletten(beraterFragen)).map((f, i) => ({ id: 'F' + (i + 1), ...f }));

// 3) Stammdaten-Hinweise (Gesamtkosten oft erst aus Planung)
const kRaw = form.geplante_kosten_eur;
const k = (kRaw !== undefined && kRaw !== null && String(kRaw).trim() !== '') ? Number(kRaw) : NaN;
const hatKosten = Number.isFinite(k) && k > 0;
const b = Number(form.beschaeftigte);
const ratePm = Number(form.durchschnitt_personalkosten_eur_pro_pm);
const hatRatePm = Number.isFinite(ratePm) && ratePm > 0;

// 4) Kalkulation zuerst (Hinweise nutzen PM/Aufträge)
const kal = red.kalkulation || { personal: [], auftraege: [] };
const zeile = (z, feld) => {
  const d = docs.find(x => x.id === z.quelle_dok), bef = [];
  if (!d || !zitatPruefen(d.text, z.zitat).ok) bef.push('Zitat nicht wörtlich in ' + z.quelle_dok);
  if (z[feld] !== null && !zahlen(z.zitat).some(q => q.wert === z[feld])) bef.push('Wert ' + z[feld] + ' nicht im Zitat');
  return { ...z, ok: bef.length === 0, befunde: bef };
};
const personal = (kal.personal || []).map(z => zeile(z, 'personenmonate'));
const auftraege = (kal.auftraege || []).map(z => zeile(z, 'betrag_eur'));
const pm = personal.filter(z => z.ok && z.personenmonate !== null).reduce((n, z) => n + z.personenmonate, 0);
const auftragSumme = auftraege.filter(z => z.ok && z.betrag_eur !== null).reduce((n, z) => n + z.betrag_eur, 0);
const lz = Number(form.laufzeit_monate) || null;
const personalSchaetzung = (hatRatePm && pm > 0) ? Math.round(ratePm * pm) : null;
const kostenSchaetzung = (personalSchaetzung !== null) ? personalSchaetzung + auftragSumme : null;
const kostenMitPauschale = (personalSchaetzung !== null) ? 2 * personalSchaetzung + auftragSumme : null; // + übrige Kosten pauschal bis 100 % der Personalkosten (Nr. 5.3.1 c)
const foerderMax = (kostenMitPauschale && b) ? Math.round(Math.min(kostenMitPauschale, 690000) * (b < 50 ? 0.40 : b < 250 ? 0.35 : 0.25)) : null;
const foerdersatzHinweis = !form.beschaeftigte ? null : b < 50 ? 0.40 : b < 250 ? 0.35 : 0.25;
const foerdersummeOrientierung = (hatKosten ? k : kostenSchaetzung);
const foerdersummeSchaetzung = (foerdersummeOrientierung && foerdersatzHinweis)
  ? Math.round(Math.min(foerdersummeOrientierung, 690000) * foerdersatzHinweis) : null;

const kalkulation = {
  personal, auftraege, personenmonate_summe: pm, auftraege_summe_eur: auftragSumme, laufzeit_monate: lz,
  vollzeitaequivalent: lz ? Math.round(pm / lz * 10) / 10 : null,
  anteil_auftraege: hatKosten ? Math.round(auftragSumme / k * 100) : (personalSchaetzung ? Math.round(auftragSumme / (personalSchaetzung || 1) * 100) : null),
  geplante_kosten_eur: hatKosten ? k : null,
  durchschnitt_personalkosten_eur_pro_pm: hatRatePm ? ratePm : null,
  personalkosten_schaetzung_eur: personalSchaetzung,
  gesamtkosten_schaetzung_eur: kostenSchaetzung,
  gesamtkosten_mit_pauschale_bis_eur: kostenMitPauschale,
  foerdersumme_orientierung_eur: foerdersummeSchaetzung,
  obergrenze_zuwendungsfaehig_eur: 690000,
  offen: [
    !hatKosten ? 'Gesamtkosten noch offen – ergeben sich aus Projektplanung (PM × Personalkosten + Aufträge + Sonstige), nicht als Fixwert im Erstgespräch.' : null,
    !hatRatePm ? 'Personalkosten: Gehälter bzw. Stundensätze liegen nicht vor – der Co-Pilot erfindet sie nicht. Optional Ø EUR/PM im Formular für eine Schätzung.' : null,
    ...personal.filter(z => z.personenmonate === null).map(z => 'Personenmonate für ' + z.rolle),
    ...auftraege.filter(z => z.betrag_eur === null).map(z => 'Betrag für Auftrag an ' + z.auftragnehmer),
    'Personenmonate je Arbeitspaket [OFFEN] – Feinjustierung und Ausschöpfung der zuwendungsfähigen Kosten nur mit Berater auf dem Blatt.',
  ].filter(Boolean),
  vorschlag_hinweis: 'Beratungspraxis: zuwendungsfähige Kosten im RL-Rahmen über belastbare AP/PM ausschöpfen (Orientierung 690.000 €). Keine Fantasiepositionen im Antragstext.',
};

const hinweise = [
  !hatKosten
    ? (pm > 0
      ? `? Gesamtkosten noch offen (Nr. 5.4.1) – bisher belegt: ${pm} PM` + (auftragSumme ? ` + Aufträge ${eur(auftragSumme)}` : '') + (kostenSchaetzung ? ` → Schätzung ${eur(kostenSchaetzung)} (Personal mit Ø-Satz + Aufträge); Obergrenze inkl. übriger Kosten (max. 100 % der Personalkosten, Nr. 5.3.1 c – keine automatische Pauschale, nur belegte Positionen) bis ${eur(kostenMitPauschale)}` + (kostenMitPauschale > 690000 ? ' – über 690.000 €, gefördert werden höchstens 690.000 €' : '') : ' · Gehälter für €-Summe nachliefern')
      : '? Gesamtkosten noch offen (Nr. 5.4.1) – erst aus Arbeitspaketen, PM und Personalkosten ableiten')
    : k > 690000
      ? `ℹ Kosten ${eur(k)} über der Obergrenze zuwendungsfähiger Kosten von 690.000 € (Nr. 5.4.1) – kein Ausschluss, gefördert werden höchstens 690.000 €`
      : `✓ Geplante Kosten ${eur(k)} innerhalb 690.000 € zuwendungsfähig (Nr. 5.4.1)`,
  !hatKosten ? 'ℹ Beratung: Kostenplanung mit Kunde so anlegen, dass zuwendungsfähige Kosten im Rahmen der RL sinnvoll ausgeschöpft werden (Fördersumme ↑) – über reale PM/Gehälter, nicht erfinden.' : '',
  foerdersummeSchaetzung ? `ℹ Orientierung Fördersumme (ohne Region/Jung-Bonus): ca. ${eur(foerdersummeSchaetzung)}` + (!hatKosten && foerderMax ? ` bis ${eur(foerderMax)} (mit Pauschale)` : '') + ` = ${Math.round(foerdersatzHinweis * 100)} % von min(Kosten, 690.000 €) – Pauschalsatz und Fördersatz prüfen` : '',
  !form.beschaeftigte ? '? Beschäftigte fehlen (Nr. 3.1.1)' : b >= 500 ? `⚠ ${b} Beschäftigte – Einzelprojekt nur unter 500 inkl. verbundener Unternehmen (Nr. 3.1.1)` : `✓ ${b} Beschäftigte, unter 500 (Nr. 3.1.1)`,
  !(form.projektstart && form.antragsdatum) ? '? Antragsdatum/Projektstart fehlen (Nr. 4.5.2 b)' : String(form.projektstart) <= String(form.antragsdatum) ? '⚠ Projektstart nicht nach Antragsdatum – vorzeitiger Beginn schließt Förderung aus (Nr. 4.5.2 b)' : '✓ Projektstart nach Antragsdatum (Nr. 4.5.2 b)',
  ...kernBefunde.map(x => `⚠ Warnsignal-Kern fehlte im Antrag – ergänzt: ${x.label}`),
  ...notizHinweise,
  !form.beschaeftigte ? '' : b < 50 ? `ℹ Fördersatz voraussichtlich 40 % (kleines Unternehmen, ${b} Beschäftigte); 45 % bei Sitz in strukturschwacher Region oder als junges Unternehmen – Umsatz/Bilanzsumme, Region und Gründungsjahr prüfen (Nr. 5.2.1)`
    : b < 250 ? `ℹ Fördersatz voraussichtlich 35 % (mittleres Unternehmen) – KMU-Einstufung mit Umsatz/Bilanzsumme prüfen (Nr. 5.2.1)` : `ℹ Fördersatz voraussichtlich 25 % (Unternehmen nach Nr. 3.1.1 b) (Nr. 5.2.1)`,
  auftragSumme > 0 ? (personalSchaetzung ? `${auftragSumme <= 0.35 * personalSchaetzung ? '✓' : '⚠'} Aufträge an Dritte ${eur(auftragSumme)} = ${Math.round(auftragSumme / personalSchaetzung * 100)} % der geschätzten Personalkosten (Grenze 35 %, Nr. 5.3.1 b; Schätzung mit Ø-Satz)`
    : `ℹ Aufträge an Dritte ${eur(auftragSumme)} – Grenze 35 % der Personaleinzelkosten (Nr. 5.3.1 b); prüfbar, sobald Gehälter vorliegen`) : '',
].filter(Boolean);

// 5) Checkliste
const vorhanden = Array.isArray(form.vorhandene_unterlagen) ? form.vorhandene_unterlagen
  : String(form.vorhandene_unterlagen || '').split(/[,;\n]/).map(x => x.trim()).filter(Boolean);
const checkliste = G.checkliste_a
  .filter(c => c.nur_wenn !== 'auftraege' || auftraege.length > 0)
  .map(c => ({ id: c.id, titel: c.id === 'kmu' && b >= 250 ? 'Erklärung zur Einstufung als antragsberechtigtes Unternehmen (250–499 Beschäftigte)' : c.titel, rl: c.rl, vorhanden: vorhanden.includes(c.kurz) }));

// 6) Leitfaden: Kundenfragen getrennt von Recherche/Berater
const ADR_KUNDE = ['Kunde: Entwicklung/Technik', 'Kunde: Geschäftsführung'];
const leitfaden = {
  gruppen: ADR_KUNDE.map(ad => ({ adressat: ad, fragen: fragen.filter(f => f.adressat === ad) })).filter(g => g.fragen.length),
  recherche: fragen.filter(f => f.adressat === 'Recherche'),
  berater: fragen.filter(f => f.adressat === 'Entscheidung Berater'),
  spannungen,
  luecken_recherche: luecken.filter(l => l.adresse === 'recherche'),
  luecken_berater: luecken.filter(l => l.adresse === 'berater'),
  offene_stellen: abschnitte.flatMap(a => a.offen.map(o => ({ abschnitt: a.id, titel: a.titel, was: o }))),
  fehlende_unterlagen: checkliste.filter(c => !c.vorhanden).map(c => c.titel + ' (Nr. ' + c.rl + ')'),
  kalkulation_offen: kalkulation.offen,
  nicht_verwendete_notizpunkte: nichtVerwendet,
  erledigt_runde2: erledigt,
  warnsignal_kerne: kernBefunde,
};

const alle = abschnitte.flatMap(a => a.aussagen);
const ff = analyse.foerderfaehigkeit || { einschaetzung: 'unklar', begruendung: '', kriterien: [] };
const bewertung = gutachten.bewertung || [];
const checks = {
  abschnitte: abschnitte.filter(a => (a.antragstext || a.text) && !/Abschnitt fehlt/.test(a.antragstext || a.text)).length + '/' + abschnitte.length,
  belege: alle.length, belege_mit_befund: alle.filter(x => !x.ok).length, belege_nicht_am_satz_verankert: alle.filter(x => x.ok && x.verankert === false).length,
  saetze_gesperrt: alle.filter(x => x.gesperrt).length,
  zahlen_ohne_beleg: abschnitte.reduce((n, a) => n + a.zahlen_ohne_beleg.length, 0),
  einwaende: einwaende.length, fundstellen_nicht_gefunden: einwaende.filter(e => !e.fundstelle_ok).length,
  offen: leitfaden.offene_stellen.length, fragen: kundenRoh.length, fragen_recherche: rechercheFragen.length,
  notizpunkte_nicht_verwendet: nichtVerwendet.length + '/' + notizpunkte.length,
  warnsignale_ohne_kern: kernBefunde.length,
  kalkulationszeilen_mit_befund: personal.concat(auftraege).filter(z => !z.ok).length,
  unterlagen_fehlen: checkliste.filter(c => !c.vorhanden).length + '/' + checkliste.length,
  menschlich_pruefen: menschlichPruefen.length,
  fragen_erledigt_durch_n2: erledigt.length,
  notizstil: abschnitte.reduce((n, a) => n + a.notizstil.length, 0),
  saetze_wortgleich_aus_notiz: abschnitte.reduce((n, a) => n + a.wortgleich, 0),
  abschnitte_vom_code_mit_offen_gefuellt: abschnitte.filter(a => a.vom_code_offen).length,
};
const einreichungsreif = checks.offen === 0 && checks.notizstil === 0 && checks.belege_mit_befund === 0 && checks.zahlen_ohne_beleg === 0
  && ff.einschaetzung === 'voraussichtlich förderfähig' && !kundenRoh.some(f => f.prioritaet === 1) && !bewertung.some(b => ['schwach', 'fehlt'].includes(b.note));
const status = einreichungsreif ? 'Entwurf vollständig – fachliche Freigabe durch den Berater erforderlich' : 'NICHT EINREICHUNGSREIF – offene Informationen, Befunde oder Schwächen (siehe Beraterblatt)';
const pkText = norm([form.notizen, form.unterlagen, form.firma, JSON.stringify(form)].join(' '));
const kopfRoh = red.kopf || {};
const titelOk = s => { const t = String(s || '').trim(); if (!t || /\[?\s*offen/i.test(t)) return '[OFFEN]'; return pkText.includes(norm(t).slice(0, 20)) || pkText.includes(norm(t.split(/[–—-]/)[0]).slice(0, 16)) ? t : '[OFFEN]'; };
const akroOk = s => { const t = String(s || '').trim(); if (!t || /\[?\s*offen/i.test(t)) return '[OFFEN]'; return pkText.includes(norm(t)) ? t : '[OFFEN]'; };
const kopf = {
  unternehmen: form.firma || '[OFFEN]',
  vorhabentitel: titelOk(kopfRoh.vorhabentitel),
  akronym: akroOk(kopfRoh.akronym),
  laufzeit: (lz ? lz + ' Monate' : '[OFFEN]') + (form.projektstart ? ', geplanter Start ' + form.projektstart : ''),
};

// 7) Word: Antrag A–C (gereinigter Text) + Beraterblatt in D
const wRun = (t, opt = {}) => `<w:r>${opt.b || opt.i || opt.hl || opt.c ? '<w:rPr>' + (opt.b ? '<w:b/>' : '') + (opt.i ? '<w:i/>' : '') + (opt.c ? '<w:color w:val="' + opt.c + '"/>' : '') + (opt.hl ? '<w:highlight w:val="' + opt.hl + '"/>' : '') + '</w:rPr>' : ''}<w:t xml:space="preserve">${esc(t)}</w:t></w:r>`;
const wPara = (text, opt = {}) => `<w:p>${opt.style ? '<w:pPr><w:pStyle w:val="' + opt.style + '"/></w:pPr>' : ''}${String(text).split(/(\[OFFEN[^\]]*\])/).filter(Boolean).map(t => /^\[OFFEN/.test(t) ? wRun(t, { hl: 'yellow' }) : wRun(t, opt)).join('')}</w:p>`;
const wTabelle = rows => `<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblBorders>${['top', 'left', 'bottom', 'right', 'insideH', 'insideV'].map(x => `<w:${x} w:val="single" w:sz="4" w:space="0" w:color="999999"/>`).join('')}</w:tblBorders></w:tblPr>` +
  rows.map((r, i) => `<w:tr>${r.map(c => `<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/></w:tcPr>${wPara(c, i === 0 ? { b: true } : {})}</w:tc>`).join('')}</w:tr>`).join('') + '</w:tbl>';
const absatzXml = t => String(t || '').split(/\n+/).filter(x => x.trim()).map(x => wPara(x)).join('') || wPara('[OFFEN: Inhalt fehlt – siehe Beraterblatt]');
const blocks = {};
abschnitte.forEach(a => { blocks[a.platzhalter] = absatzXml(a.antragstext || ''); });
const planungOk = planung && !planung.fehler;
blocks.arbeitsplan = planungOk
  ? absatzXml((abschnitte.find(a => a.id === 'C') || {}).antragstext) + Planung.wordAntrag(planung)
  : absatzXml((abschnitte.find(a => a.id === 'C') || {}).antragstext) +
  wPara('Personalaufwand (Personenmonate aus den Unterlagen abgelesen, Summe vom Code gerechnet)', { b: true }) +
  wTabelle([['Person / Rolle', 'Personenmonate', 'Quelle'], ...personal.map(z => [z.rolle, z.personenmonate === null ? '[OFFEN]' : String(z.personenmonate).replace('.', ',') + ' PM', z.quelle_dok + (z.ok ? '' : ' ⚠')]),
    ['Summe', pm.toLocaleString('de-DE') + ' PM' + (lz ? ' ≈ ' + kalkulation.vollzeitaequivalent.toLocaleString('de-DE') + ' Vollzeitkräfte über ' + lz + ' Monate' : ''), 'Code']]) +
  (auftraege.length ? wPara('Aufträge an Dritte', { b: true }) + wTabelle([['Auftragnehmer', 'Betrag', 'Quelle'], ...auftraege.map(z => [z.auftragnehmer, z.betrag_eur === null ? '[OFFEN]' : eur(z.betrag_eur), z.quelle_dok + (z.ok ? '' : ' ⚠')]),
    ['Summe', eur(auftragSumme) + (hatKosten && kalkulation.anteil_auftraege !== null ? ' (' + kalkulation.anteil_auftraege + ' % der geplanten Kosten von ' + eur(k) + ')' : ''), 'Code']]) : '') +
  wPara(hatKosten ? ('Geplante Gesamtkosten (Angabe): ' + eur(k)) : '[OFFEN: Gesamtkosten – aus PM × Personalkosten + Aufträge ableiten; Orientierung zuwendungsfähig bis 690.000 €.]') +
  (kostenSchaetzung ? wPara('Kostenschätzung (nur Beraterblatt, Ø-Satz × PM + Aufträge): ' + eur(kostenSchaetzung) + (foerdersummeSchaetzung ? ' · Fördersumme-Orientierung ca. ' + eur(foerdersummeSchaetzung) : ''), { i: true, c: '555555' }) : wPara(kalkulation.vorschlag_hinweis, { i: true, c: '555555' })) +
  wPara('[OFFEN: Personenmonate je Arbeitspaket – nicht belegt; Vorschlag nur auf dem Beraterblatt.]');

blocks.offene_fragen =
  wPara('BERATERBLATT – expert-backed – nicht mit einreichen', { b: true, c: 'B42318' }) +
  wPara('Status: ' + status, { b: true, c: einreichungsreif ? '0F766E' : 'B42318' }) +
  wPara('Expert Gates A–D (MVP – Berater entscheidet)', { style: 'Heading2' }) +
  wPara('☐ Gate A – Strategy: ' + expertGates.A_strategy.plain) +
  ((strategy.gate_a_checkliste || []).map(c => wPara('   ☐ ' + c)).join('') || wPara('   (keine Checkliste)')) +
  wPara('Förderstory (Vorschlag): ' + (strategy.foerderstory || '–'), { i: true, c: '555555' }) +
  wPara('☐ Gate B – Research: ' + expertGates.B_research.plain + (hatR1 ? ' · R1 liegt vor.' : '')) +
  wPara(hatR1 ? 'R1-Inhalt (gekürzt): ' + String(docs.find(d => d.id === 'R1').text).slice(0, 400) : 'Runde 2 Qualität: freigegebene SdT-Zeilen ins Feld gate_b_freigabe legen und Lauf erneut starten.', { i: true, c: '555555' }) +
  ((research.fragen_an_berater || []).map(c => wPara('   ☐ ' + c)).join('')) +
  wPara('☐ Gate C – Kundenkontakt: ' + expertGates.C_kunde.plain + (hatN2 ? ' · N2 liegt vor.' : '')) +
  wPara('☐ Gate D – Freigabe: ' + expertGates.D_freigabe.plain) +
  wPara('Runde 2: Antworten ins Formularfeld „antworten_runde2“ (z. B. F1: …) und Workflow erneut starten.', { i: true, c: '555555' }) +
  (planung ? Planung.wordBerater(planung, { pm_notizen: pm > 0 ? pm : null }) : '') +
  wPara('Strategy – Argumentplan', { style: 'Heading2' }) +
  ((strategy.plan || []).map(p => wPara(`${p.abschnitt_id} [${p.beleg_status}] ${p.behauptung} (${p.kriterium}) – fehlt: ${p.wenn_fehlt}`)).join('') || wPara('Kein Plan.')) +
  wPara('Research – Stand der Technik (ungeprüft)', { style: 'Heading2' }) +
  ((research.vergleich_stand_technik || []).map(r => wPara(`${r.abschnitt}: ${r.name_oder_ansatz} | ${r.parameter}: ${r.grenze_oder_wert} | ${r.quelle_url_oder_hinweis} [${r.status}]`)).join('') || wPara('Keine Zeilen.')) +
  wPara('Research – Markt/Bedarf (ungeprüft)', { style: 'Heading2' }) +
  ((research.markt_bedarf || []).map(r => wPara(`${(r.abschnitte || []).join(',')}: ${r.hinweis} ← ${r.quelle_hinweis} [${r.status}]`)).join('') || wPara('Keine Zeilen.')) +
  wPara('Suchplan', { style: 'Heading2' }) +
  ((research.suchplan || []).map(r => wPara(`${r.quelle_vorschlag}: ${r.anfrage} → ${(r.abschnitte || []).join(', ')}`)).join('') || wPara('Kein Suchplan.')) +
  wPara('Förderfähigkeit (Analyst)', { style: 'Heading2' }) +
  wPara('Gesamteinschätzung: ' + ff.einschaetzung + ' – ' + ff.begruendung, { b: true }) +
  wTabelle([['Kriterium', 'Status', 'Begründung', 'Fundstelle'], ...(ff.kriterien || []).map(x => [x.kriterium, x.status, x.begruendung, x.fundstelle])]) +
  wPara('Spannungen / Warnsignale', { style: 'Heading2' }) +
  (spannungen.map(s => wPara(`${s.abschnitt_id}: ${s.aussage}`) + wPara('Warum: ' + s.warum_foerderung, { i: true, c: '555555' }) + (s.hypothese_blatt ? wPara('Hypothese (nur Blatt): ' + s.hypothese_blatt, { c: '1d4ed8' }) : '')).join('')
    || kernBefunde.map(x => wPara('⚠ ' + x.label + ' – „' + x.notiz + '“')).join('')
    || wPara('Keine markierten Spannungen.')) +
  wPara('Gesprächsleitfaden – nur Kundenfragen (max. 8)', { style: 'Heading2' }) +
  (leitfaden.gruppen.map(g => wPara(g.adressat, { style: 'Heading3' }) + g.fragen.map(f =>
    wPara(`${f.id} (Priorität ${f.prioritaet}${f.quelle === 'Code-Regel' ? ', Code-Regel' : ''}): ${f.frage}`) + wPara(`Wofür: ${f.warum || '–'} · ${(f.abschnitte || []).join(', ')}`, { i: true, c: '555555' })).join('')).join('') || wPara('Keine.')) +
  wPara('Recherche (öffentlich, ungeprüft – nicht den Kunden fragen)', { style: 'Heading2' }) +
  (leitfaden.recherche.map(f => wPara(`${f.id || 'R'}: ${f.frage} · ${(f.abschnitte || []).join(', ')}`)).join('')
    || leitfaden.luecken_recherche.map(l => wPara(`${l.abschnitt_id}: ${l.was_fehlt}`)).join('')
    || wPara('Keine Recherchelücken markiert. Quellenkatalog: research_sources.md')) +
  wPara('Entscheidung Berater', { style: 'Heading2' }) +
  (menschlichPruefen.map(m => wPara('☐ ' + m)).join('') || wPara('Keine.')) +
  wPara('Aus dem Antrag entfernte / gesperrte Sätze', { style: 'Heading2' }) +
  (abschnitte.flatMap(a => a.entfernt.map(s => wPara(`${a.id}: ${s}`, { c: 'B42318' }))).join('') || wPara('Keine.')) +
  wPara('Vorschläge der KI (nicht im Antrag)', { style: 'Heading2' }) +
  (abschnitte.flatMap(a => a.vorschlaege.map(v => wPara(`${a.id}: ${v.text}`))).join('') || wPara('Keine.')) +
  wPara('Reviewer-Bewertung', { style: 'Heading2' }) +
  wTabelle([['Kriterium', 'Bewertung', 'Begründung'], ...bewertung.map(x => [x.kriterium, x.note, x.begruendung])]) +
  wPara('Editor-Änderungen', { style: 'Heading2' }) +
  ((editor.aenderungen || []).map(c => wPara(`${c.abschnitt_id}: ${c.was}`)).join('') || wPara('Keine.')) +
  wPara('Fehlende Unterlagen', { style: 'Heading2' }) +
  (leitfaden.fehlende_unterlagen.map(u => wPara('☐ ' + u)).join('') || wPara('Alle Pflichtunterlagen liegen vor.')) +
  wPara('Einwände', { style: 'Heading2' }) +
  (einwaende.map(e => wPara(`${e.abschnitt_id} · ${e.kategorie}: ${e.einwand}`) + wPara('→ ' + (e.verbesserung || '–'), { c: '0F766E' })).join('') || wPara('Keine.')) +
  wPara('Code-Prüfung', { style: 'Heading2' }) +
  hinweise.map(h => wPara(h)).join('') +
  wPara(`Belege: ${checks.belege - checks.belege_mit_befund}/${checks.belege} ok · gesperrt: ${checks.saetze_gesperrt} · Zahlen ohne Beleg: ${checks.zahlen_ohne_beleg}`) +
  abschnitte.flatMap(a => a.aussagen.filter(x => !x.ok).map(x => wPara(`⚠ ${a.id}: ${x.befunde.join(' · ')} – „${x.satz}“`, { c: 'B42318' }))).join('') +
  wPara('Belegverzeichnis (Antragssätze)', { style: 'Heading2' }) +
  abschnitte.flatMap(a => a.aussagen.filter(x => !x.gesperrt).map(x => wPara(`${a.id} – ${x.satz} ← ${x.quelle_dok}: „${x.zitat}“`, { c: '555555' }))).join('') +
  wPara('Fachliche Freigabe', { style: 'Heading2' }) +
  wPara('Geprüft und freigegeben durch (Berater): ______________________   Datum: __________') +
  wPara('Entwurf mit KI-Unterstützung. Antragsteller haftet für alle Angaben (§ 264 StGB). Recherchequellen: knowledge/program/research_sources.md. Datenschutz: privacy_trust.md.', { i: true, c: '555555' });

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
    out.push(...u32(0x04034b50), ...head, ...nb);
    for (let i = 0; i < data.length; i++) out.push(data[i]); // kein Spread: große Dokumente sprengen sonst den Stack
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

// 8) HTML: Antrag + Beraterblatt getrennt
function markiert(a) {
  let t = a.antragstext || a.text || ''; const m = [];
  const setze = (s, html) => { if (!s) return; const i = t.indexOf(s); if (i < 0) return; m.push(html); t = t.slice(0, i) + '\u0001' + (m.length - 1) + '\u0002' + t.slice(i + s.length); };
  a.aussagen.filter(x => !x.gesperrt).forEach(x => setze(x.satz, `<span style="border-bottom:2px solid ${x.ok ? '#8fd0c6' : '#e5484d'}" title="${esc(x.quelle_dok)}: „${esc(x.zitat)}“">${esc(x.satz)}</span>`));
  return esc(t).replace(/\[OFFEN[^\]]*\]/g, s => `<span style="background:#fff3a8">${s}</span>`).replace(/\u0001(\d+)\u0002/g, (s, i) => m[+i]).replace(/\n/g, '<br>');
}
const box = a => `<div style="border:1px solid #dde1e8;border-radius:8px;padding:10px 14px;margin:8px 0;background:#fff"><b>${esc(a.id)} · ${esc(a.titel)}</b><p style="margin:6px 0">${markiert(a) || '<i style="color:#888">[leer – siehe Beraterblatt]</i>'}</p>
${a.aussagen.filter(x => !x.ok).map(x => `<div style="font-size:13px;color:#b42318">⚠ Gesperrt/Befund: ${esc(x.befunde.join(' · '))}</div>`).join('')}
${a.notizstil.map(s => `<div style="font-size:13px;color:#b45309">✎ Notizstil – in Antragsstimme umformulieren: „${esc(s)}“</div>`).join('')}
${a.vorschlaege.map(v => `<div style="font-size:13px;color:#1d4ed8">💡 Beraterblatt: ${esc(v.text)}</div>`).join('')}</div>`;
const teilKopf = id => { const t = G.teile.find(x => x.id === id); return `<h3 style="margin:22px 0 4px;border-bottom:2px solid #0f766e;padding-bottom:3px">${esc(id)} ${esc(t.titel)} <span style="font-weight:normal;font-size:12px;color:#666">${esc(t.wer)}</span></h3>`; };
const td = 'style="border:1px solid #dde1e8;padding:4px 8px"';
const html = `<div style="font-family:system-ui,sans-serif;max-width:980px;margin:auto;text-align:left;line-height:1.5;font-size:15px">
<h2 style="margin-bottom:2px">ZIM FuE-Einzelprojekt – Antragsentwurf</h2>
<div style="color:#555;font-size:13px">${esc(kopf.unternehmen)} · Vorhaben: ${esc(kopf.vorhabentitel)} (${esc(kopf.akronym)}) · Laufzeit: ${esc(kopf.laufzeit)}<br>${esc(G.status)}</div>
<p><a download="${esc(dateiname)}" href="data:${MIME};base64,${docxB64}" style="display:inline-block;background:#0f766e;color:#fff;padding:9px 16px;border-radius:8px;text-decoration:none;font-weight:600">⬇ Word herunterladen (${esc(dateiname)})</a></p>
<p style="font-size:13px">${hinweise.map(esc).join('<br>')}</p>
<p style="font-size:13px;background:#f4f6f8;padding:8px;border-radius:6px"><b>Code-Prüfung:</b> ${checks.abschnitte} Abschnitte · ${checks.belege - checks.belege_mit_befund}/${checks.belege} Belege ok · ${checks.saetze_gesperrt} Sätze gesperrt · ${checks.zahlen_ohne_beleg} Zahlen ohne Beleg · Kundenfragen: ${checks.fragen} · Recherche: ${checks.fragen_recherche} · Warnsignale ohne Kern: ${checks.warnsignale_ohne_kern} · Notizstil-Sätze: ${checks.notizstil}</p>
<p style="font-weight:700;padding:8px 12px;border-radius:8px;background:${einreichungsreif ? '#e6f4f2;color:#0f766e' : '#fdecea;color:#b42318'}">${esc(status)}</p>

${teilKopf('A')}${abschnitte.filter(a => a.teil === 'A').map(box).join('')}
${teilKopf('B')}${abschnitte.filter(a => a.teil === 'B').map(box).join('')}
${teilKopf('C')}${abschnitte.filter(a => a.teil === 'C').map(box).join('')}
<table style="border-collapse:collapse;font-size:13.5px;margin:6px 0"><tr><th ${td}>Person / Rolle</th><th ${td}>Personenmonate</th><th ${td}>Beleg</th></tr>${personal.map(z => `<tr><td ${td}>${esc(z.rolle)}</td><td ${td}>${z.personenmonate === null ? '<span style="background:#fff3a8">[OFFEN]</span>' : z.personenmonate + ' PM'}</td><td ${td}>${esc(z.quelle_dok)} ${z.ok ? '✓' : '⚠'}</td></tr>`).join('')}
<tr><td ${td}><b>Summe (Code)</b></td><td ${td}><b>${pm} PM</b>${lz ? ' ≈ ' + kalkulation.vollzeitaequivalent + ' Vollzeitkräfte' : ''}</td><td ${td}></td></tr></table>
<div style="border:1px solid #dde1e8;border-radius:8px;padding:10px 12px;margin:10px 0;background:#fafafa;font-size:13.5px">
<b>Kostenplanung (aus Projektplanung, nicht raten)</b>
<div>Gesamtkosten Formular: ${hatKosten ? esc(eur(k)) : '<span style="background:#fff3a8">[OFFEN]</span> – ergeben sich aus PM × Gehälter + Aufträge'}</div>
<div>Aufträge belegt: ${auftragSumme ? esc(eur(auftragSumme)) : '–'}</div>
<div>Ø Personalkosten/PM: ${hatRatePm ? esc(eur(ratePm)) : '<span style="background:#fff3a8">[OFFEN]</span>'}${personalSchaetzung ? ' → Personalkosten-Schätzung ' + esc(eur(personalSchaetzung)) : ''}</div>
${kostenSchaetzung ? `<div>Gesamtschätzung (PM×Satz + Aufträge): <b>${esc(eur(kostenSchaetzung))}</b>${foerdersummeSchaetzung ? ' · Fördersumme-Orientierung ca. <b>' + esc(eur(foerdersummeSchaetzung)) + '</b>' : ''}</div>` : ''}
<div style="color:#555;margin-top:4px">${esc(kalkulation.vorschlag_hinweis)}</div>
</div>

<div style="border:2px solid #1d4ed8;border-radius:10px;padding:12px 16px;background:#f8faff;margin-top:28px">
<h2 style="margin:4px 0;color:#1d4ed8">Beraterblatt · expert-backed</h2>
<p style="font-size:13px;color:#555">Nicht einreichen. Gates A–D maximieren Qualität, Erfolgsquote und Kundenzufriedenheit – KI entwirft, Berater entscheidet.</p>
<div style="font-size:13.5px;background:#fff;border:1px solid #c7d6fb;border-radius:8px;padding:10px 12px;margin:8px 0">
<b>Expert Gates A–D (MVP)</b>
<div style="margin-top:6px">☐ <b>A Strategy</b> – ${esc(expertGates.A_strategy.plain)}${(strategy.gate_a_checkliste || []).map(c => `<div style="margin-left:18px">☐ ${esc(c)}</div>`).join('')}</div>
<div style="margin-top:4px;color:#555;font-size:12.5px">${esc(strategy.foerderstory || '')}</div>
<div style="margin-top:8px">☐ <b>B Research</b> – ${esc(expertGates.B_research.plain)}${hatR1 ? ' <span style="color:#0f766e">· R1 vorhanden</span>' : ''}${(research.fragen_an_berater || []).map(c => `<div style="margin-left:18px">☐ ${esc(c)}</div>`).join('')}</div>
<div style="margin-top:8px">☐ <b>C Kundenkontakt</b> – ${esc(expertGates.C_kunde.plain)}${hatN2 ? ' <span style="color:#0f766e">· N2 vorhanden</span>' : ''}</div>
<div style="margin-top:8px">☐ <b>D Freigabe</b> – ${esc(expertGates.D_freigabe.plain)}</div>
<p style="font-size:12.5px;color:#555;margin:8px 0 0">Runde 2: Antworten nach C ins Feld <code>antworten_runde2</code> (z.&nbsp;B. <code>F1: Messwert war …</code>) und Lauf erneut starten.</p>
</div>
<div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;font-size:13.5px;margin:10px 0">
<div style="border:1px solid #dde1e8;border-radius:8px;padding:8px 12px;background:#fff"><b>Förderfähigkeit: ${esc(ff.einschaetzung)}</b><br><span style="color:#555">${esc(ff.begruendung)}</span>${(ff.kriterien || []).map(x => `<div>${x.status === 'erfüllt' ? '✓' : x.status === 'unklar' ? '?' : '✗'} ${esc(x.kriterium)}</div>`).join('')}</div>
<div style="border:1px solid #dde1e8;border-radius:8px;padding:8px 12px;background:#fff"><b>Reviewer</b>${bewertung.map(x => `<div>${esc(x.kriterium)}: <b>${esc(x.note)}</b></div>`).join('')}</div></div>
<h3>Strategy – Argumentplan</h3>
${(strategy.plan || []).map(p => `<div style="margin:3px 0 3px 8px"><b>${esc(p.abschnitt_id)}</b> <span style="background:#eef2ff;padding:1px 6px;border-radius:4px;font-size:12px">${esc(p.beleg_status)}</span> ${esc(p.behauptung)} <span style="color:#777">(${esc(p.kriterium)})</span><br><span style="font-size:12.5px;color:#b42318">fehlt: ${esc(p.wenn_fehlt)}</span></div>`).join('') || '<p>Kein Plan.</p>'}
<h3>Research – Vergleich / Markt (ungeprüft)</h3>
${(research.vergleich_stand_technik || []).map(r => `<div style="margin-left:8px;font-size:13px">🔬 ${esc(r.name_oder_ansatz)} · ${esc(r.parameter)}: ${esc(r.grenze_oder_wert)} · <a href="${esc(r.quelle_url_oder_hinweis)}" style="color:#1d4ed8">${esc(r.quelle_url_oder_hinweis)}</a> <i>[${esc(r.status)}]</i></div>`).join('')}
${(research.markt_bedarf || []).map(r => `<div style="margin-left:8px;font-size:13px">📈 ${esc(r.hinweis)} ← ${esc(r.quelle_hinweis)} <i>[${esc(r.status)}]</i></div>`).join('') || ((research.vergleich_stand_technik || []).length ? '' : '<p>Keine Research-Zeilen.</p>')}
<h3>Kundenfragen (max. 8)</h3>
${leitfaden.gruppen.map(g => `<div style="margin-top:6px"><b>${esc(g.adressat)}</b>${g.fragen.map(f => `<div style="margin:4px 0 4px 10px">☐ <b>${f.id}</b> (Prio ${f.prioritaet}) ${esc(f.frage)}<br><span style="font-size:12.5px;color:#555">Wofür: ${esc(f.warum)} · ${esc((f.abschnitte || []).join(', '))}</span></div>`).join('')}</div>`).join('') || '<p>Keine.</p>'}
<h3>Recherche (öffentlich)</h3>
${(leitfaden.recherche.length ? leitfaden.recherche : leitfaden.luecken_recherche).map(f => `<div style="margin-left:10px">🔍 ${esc(f.frage || f.was_fehlt)} <span style="color:#777">(${esc((f.abschnitte || [f.abschnitt_id]).filter(Boolean).join(', '))})</span></div>`).join('') || '<p>Keine markiert – siehe research_sources.md</p>'}
${erledigt.length ? `<h3>In Runde 2 beantwortet (N2) – nicht erneut fragen</h3>${erledigt.map(e => `<div style="margin:4px 0">✓ ${esc(e.frage)}<br><span style="color:#555">← ${esc(e.antwort)}</span></div>`).join('')}` : ''}
<h3>Spannungen</h3>
${spannungen.map(s => `<div style="margin:4px 0"><b>${esc(s.abschnitt_id)}</b> ${esc(s.aussage)}<br><span style="color:#555">${esc(s.warum_foerderung)}</span>${s.hypothese_blatt ? `<br><span style="color:#1d4ed8">Hypothese: ${esc(s.hypothese_blatt)}</span>` : ''}</div>`).join('') || kernBefunde.map(x => `<div>⚠ ${esc(x.label)}</div>`).join('') || '<p>Keine.</p>'}
<h3>Entscheidung Berater</h3>
${menschlichPruefen.map(m => `<div>☐ ${esc(m)}</div>`).join('') || '<p>Keine.</p>'}
<div style="margin-top:10px"><b>Unterlagen</b>${leitfaden.fehlende_unterlagen.map(u => `<div style="margin-left:10px">☐ ${esc(u)}</div>`).join('') || ' – keine fehlend'}</div>
</div>
${planung ? Planung.kurzHtml(planung) : ''}<p style="font-size:12px;color:#666;margin-top:16px">KI schreibt Klasse-1-Sätze, Code sperrt Befunde und rechnet, der Berater entscheidet. Datenschutz: privacy_trust.md. Keine automatische Nachricht an den Kunden, keine Einreichung.</p></div>`;

return [{
  json: { status, einreichungsreif, foerderfaehigkeit: ff, bewertung, menschlich_pruefen: menschlichPruefen, editor_aenderungen: editor.aenderungen || [],
          spannungen, luecken, research, strategy, expert_gates: expertGates, kopf, checks, hinweise, checkliste, kalkulation, planung, leitfaden, abschnitte, einwaende, fragen, dokumente: docs, rest_platzhalter: restPlatzhalter, dateiname, html },
  binary: { antrag: { data: docxB64, mimeType: MIME, fileName: dateiname, fileExtension: 'docx' } },
}];
