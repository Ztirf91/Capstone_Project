// n8n-Code-Knoten "Belegprüfung + Antragsformular" – KEINE KI.
// build_workflow.py setzt Wissensbasis und Planungsmodul ein und bettet die Datei in workflow.json ein. Dokumente und Akte kommen aus dem Knoten "Projektakte".
// Ausgabe: JSON, HTML (Antrag + Beraterblatt), Word-Antrag (A–C gereinigt) + binary.
const KB = __KB__;
const PA = $('Projektakte').first().json; // Projektakte: alle Treffen bisher + dieses Treffen
const RE1 = (() => { try { return $('Recherche (Quellenprüfung)').first().json || null; } catch (e) { return null; } })();
const RE2 = (() => { try { return $('Nachrecherche (Quellenprüfung)').first().json || null; } catch (e) { return null; } })(); // Nachrecherche zu den Lücken aus dem Entwurf
const RE = RE2 || RE1; // echte Literatur-Kandidaten K
const dokumente = () => (RE && RE.dokumente) || PA.dokumente;
const QUELL_DOCS = ['R1', 'K']; // Quellenregister (freigegeben) und Recherche-Kandidaten (Freigabe ausstehend)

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
  }).flatMap(z => /^\d{1,3}(,\d{3})+$/.test(z.roh) ? [z, { roh: z.roh, wert: parseFloat(z.roh.replace(/,/g, '')) }] : [z]); // englisch "83,000" = 83.000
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
// Satzende nicht nach Abkürzungen ("4,1 Mio. EUR", "z. B.", "Hr. Brandt") oder Ordnungszahlen ("3. Mai") – sonst zerfällt ein Satz in Bruchstücke.
const ABKUERZUNG = /(?:^|[\s(„"])(?:Mio|Mrd|Tsd|ca|bzw|Nr|Dr|Hr|Fr|Prof|ggf|evtl|inkl|zzgl|vgl|usw|bspw|sog|gem|lt|rd|max|min|Abs|Art|Kap|Abb|Tab|Ziff|Std|Jh|[a-zA-ZäöüÄÖÜ])\.$/;
const ORDINAL = /(?:^|\s)\d{1,2}\.$/;
const NACH_ORDINAL = /^(?:Januar|Februar|März|April|Mai|Juni|Juli|August|September|Oktober|November|Dezember|Quartal|Halbjahr|Jahr|Projektjahr|Projektmonat|Monat|Meilenstein|Phase|Stufe|Arbeitspaket|Generation)\b/;
const splitSaetze = t => String(t || '').split(/(?<=[.!?])\s+/).reduce((acc, s) => {
  const vor = acc.length ? acc[acc.length - 1] : '';
  if (vor && ((ABKUERZUNG.test(vor) && /^[a-zäöüA-ZÄÖÜ0-9]/.test(s)) || (ORDINAL.test(vor) && NACH_ORDINAL.test(s)))) acc[acc.length - 1] += ' ' + s; else acc.push(s);
  return acc;
}, []).map(s => s.trim()).filter(Boolean);
// Absätze: Blöcke über 150 Wörter an Satzgrenzen in etwa gleich lange Absätze (~110 Wörter) teilen.
// Nicht vor Sätzen trennen, die an den vorigen anschließen ("Dabei …", "Diese …") oder mit einer Quellenangabe [n] beginnen.
const ANSCHLUSS = /^(?:Dabei|Dadurch|Damit|Daher|Deshalb|Deswegen|Hierfür|Hierbei|Hierzu|Dies|Diese|Dieser|Dieses|Diesen|Diesem|Darüber|Davon|Dazu|Er|Sie|Es|Somit|Zudem|Außerdem|Ebenso|Gleichzeitig|Zugleich|Allerdings|Jedoch|Dennoch|Trotzdem|Insbesondere|Konkret|Beispielsweise|So)\b|^\[/;
const AP_KOPF = /^(AP\s?\d+\s*(?:[–-][^:\n]{3,140}?)?:)/;
function absaetze(text) {
  return String(text || '').split(/\n{2,}/).map(block => {
    let b = block;
    const listen = b.match(/(?:^|\s)-\s+[A-ZÄÖÜ][^\n]{0,80}?:/g);
    if (listen && listen.length >= 2) b = b.replace(/\s+-\s+(?=[A-ZÄÖÜ][^\n]{0,80}?:)/g, '\n- ');
    // Letzter Listenpunkt läuft oft in Fließtext weiter: den Punkt nach dem ersten Satz beenden, der Rest wird normaler Absatz
    b = b.split('\n').flatMap(zeile => {
      if (!/^\s*[-•]\s/.test(zeile) || zeile.split(/\s+/).length <= 60) return [zeile];
      const s = splitSaetze(zeile);
      return s.length > 1 ? [s[0], s.slice(1).join(' ')] : [zeile];
    }).join('\n');
    // Jedes Arbeitspaket ("AP3 – Titel (Monat 4–9): …") beginnt einen eigenen Absatz
    b = b.split('\n').flatMap(zeile => {
      if (/^\s*[-•]\s/.test(zeile)) return [zeile];
      const gruppen = [];
      splitSaetze(zeile).forEach(s => { if (!gruppen.length || AP_KOPF.test(s)) gruppen.push([s]); else gruppen[gruppen.length - 1].push(s); });
      return gruppen.length > 1 ? gruppen.map(g => g.join(' ')) : [zeile];
    }).join('\n');
    return b.split('\n').map(zeile => {
      const w = zeile.trim().split(/\s+/).length;
      if (/^\s*[-•]\s/.test(zeile) || w <= 150) return zeile;
      const saetze = splitSaetze(zeile), n = Math.ceil(w / 110), ziel = w / n, out = [];
      let cur = [], cw = 0;
      saetze.forEach(s => {
        if (cur.length && cw >= ziel * 0.8 && out.length < n - 1 && !ANSCHLUSS.test(s)) { out.push(cur.join(' ')); cur = []; cw = 0; }
        cur.push(s); cw += s.split(/\s+/).length;
      });
      if (cur.length) out.push(cur.join(' '));
      return out.join('\n\n');
    }).join('\n\n');
  }).join('\n\n');
}
const FLOSKEL = /im vorliegenden wissen|für den antrag|muss (?:ergänzt|konkretisiert)|noch zu (?:ergänzen|konkretisieren)|typischerweise|diese punkte müssen|ist noch \[offen/i;
const istFachwissen = x => x.quelle_dok === 'Fachwissen' || x.art === 'fachliche Herleitung';
const istVersuchssatz = s => /(versuch|labor|vorarbeit|gemessen|messwert|zurückgewonnen|geprüft|fehlalarm|prototype|muster)/i.test(s);

const form = PA.form;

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
const leer = (x, d) => { try { return x(); } catch (e) { return d; } };
const fach = leer(() => inhalt('KI 2a · Fachexperte'), { abschnitte: [], kopf: {}, kalkulation: { personal: [], auftraege: [] }, fachdossier: [], suchplan: [], vergleich_stand_technik: [], fachfragen: [], fragen_an_berater: [], hinweis: '' });
const markt = leer(() => inhalt('KI 2b · Marktanalyst'), { abschnitte: [], rechnungen: [], recherche_bedarf: [], marktfragen: [] });
// "research" bleibt der Name für das Gate-B-Material (Suchplan/Vergleich vom Fachexperten, Marktrecherche vom Marktanalysten)
const research = { suchplan: fach.suchplan || [], vergleich_stand_technik: fach.vergleich_stand_technik || [], fragen_an_berater: fach.fragen_an_berater || [], hinweis: fach.hinweis || '',
  markt_bedarf: (markt.recherche_bedarf || []).map(r => ({ hinweis: r.frage, quelle_hinweis: r.quelle_vorschlag, status: 'ungeprüft', abschnitte: r.abschnitte || [] })) };
const strategy = leer(() => inhalt('KI 1b · Strategy'), { foerderstory: '', plan: [], spannungen_strategie: [], prioritaeten_berater: [], gate_a_checkliste: [] });
// Zusammengeführter Entwurf vor dem Editor: Teil A/C vom Fachexperten, Teil B vom Marktanalysten
const writer = { kopf: fach.kopf || {}, kalkulation: fach.kalkulation || { personal: [], auftraege: [] },
  abschnitte: (fach.abschnitte || []).filter(a => !/^B/.test(a.id)).concat((markt.abschnitte || []).filter(a => /^B/.test(a.id))) };
const gutachten = inhalt('KI 3 · Reviewer');
const editor = JSON.parse($input.first().json.choices[0].message.content);
// Schutz vor Kürzung: Kürzt der Überarbeiter einen Abschnitt auf < 60 % oder lässt ihn weg, gilt die Fassung des Experten
const wz = t => String(t || '').replace(/\[OFFEN[^\]]*\]/g, ' ').split(/\s+/).filter(Boolean).length;
const ueberarbeitungVerworfen = [];
const red = (() => {
  if (!(editor.abschnitte || []).length) return writer;
  const abs = (writer.abschnitte || []).map(w => { const e = editor.abschnitte.find(x => x.id === w.id);
    if (!e || wz(e.text) < 0.6 * wz(w.text)) { ueberarbeitungVerworfen.push(w.id + ' (' + (e ? wz(e.text) : 0) + ' statt ' + wz(w.text) + ' Wörter)'); return w; } return e; });
  editor.abschnitte.forEach(e => { if (!abs.some(a => a.id === e.id)) abs.push(e); });
  return { ...editor, abschnitte: abs };
})();
const pr = { einwaende: gutachten.einwaende || [], fragen: (analyse.fragen || []).concat(fach.fachfragen || [], markt.marktfragen || [], gutachten.fragen || []) };
const docs = dokumente(form);
const KURZNAME = d => d.kanal || /^(Treffen|Telefonat|E-Mail)/.test(d.titel || '') ? String(d.titel || '').replace(/ vom (\d{4})-(\d{2})-(\d{2})$/, ' vom $3.$2.$1') : /^B[0-9]/.test(d.id) ? 'Fassung des Beraters' + (d.runde ? ' (Treffen ' + d.runde + ')' : '') : d.id === 'M' ? 'Stammdaten' : d.id === 'P' ? 'Projektplanung' : d.id === 'R1' ? 'freigegebene Quellen' : d.id === 'K' ? 'recherchierte Quellen'
  : d.id === 'S' ? 'Projekt-Steckbrief' : (d.art === 'Kundenantworten' ? 'Antworten des Kunden' : d.art === 'Unterlagen' ? 'Unterlagen des Kunden' : 'Gesprächsnotizen') + (d.runde ? ' (Treffen ' + d.runde + ')' : '');
const dokName = id => { const ns = String(id || '').split(/[^A-Z0-9]+/).filter(Boolean).map(i => docs.find(d => d.id === i)).filter(Boolean).map(KURZNAME);
  return !ns.length ? 'den Unterlagen' : ns.length > 2 ? 'den Unterlagen des Kunden' : ns.join(' bzw. '); };
const G = KB.gliederung;
const spannungen = analyse.spannungen || [];
const luecken = analyse.luecken || [];
const antwortDocs = docs.filter(d => /^N/.test(d.id) && (d.art === 'Kundenantworten' || d.runde > 1)); // Antworten aus allen Folgetreffen
const hatN2 = antwortDocs.length > 0;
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
// Anreizeffekt nie ausdrücklich in den Antrag ("ohne Förderung würde …") – der Förderbedarf zeigt sich über Risiko, Aufwand und Zeit (Beratersicht)
const ANREIZ = /\bsowieso\b|\bohnehin\b|auch ohne förderung|eigentlich.{0,40}(kaufen|anschaffen|machen|starten|beginnen)|\bohne (?:die |eine |diese )?(?:ZIM-?|öffentliche |staatliche )?(?:Förderung|Zuwendung|Zuschuss|Fördermittel|Förderzusage|ZIM)\b.{0,120}?\b(?:würde|würden|könnte|könnten|müsste|müssten|wäre|wären|verschieb\w*|verzöger\w*|zurückgestellt|nicht (?:umgesetzt|durchgeführt|realisiert|möglich))|\b(?:bei|im Falle einer) (?:Ablehnung|Nichtförderung)\b/i;
const NOTIZSTIL = /^(?:(?:Fr|Hr)\.\s*\p{Lu}[\p{L}-]+|Frau\s+\p{Lu}[\p{L}-]+|Herr\s+\p{Lu}[\p{L}-]+)\s*:|^(?:Idee|Patente?|Problem|Markt|Verfahren)\s*:|weiß man nicht|haben selbst keine|\bgeht bei\b/u;

// Rechenwerte: nur aus belegten Kalkulationszeilen (Zitat wörtlich, Wert im Zitat)
const kalRoh = red.kalkulation || { personal: [], auftraege: [] };
const zeileOk = (z, feld) => { const d = docs.find(x => x.id === z.quelle_dok); return !!d && zitatPruefen(d.text, z.zitat).ok && z[feld] !== null && zahlen(z.zitat).some(q => q.wert === z[feld]); };
const pm0 = (kalRoh.personal || []).filter(z => zeileOk(z, 'personenmonate')).reduce((n, z) => n + z.personenmonate, 0);
const auf0 = (kalRoh.auftraege || []).filter(z => zeileOk(z, 'betrag_eur')).reduce((n, z) => n + z.betrag_eur, 0);
const lz0 = Number(form.laufzeit_monate) || 0;
const fte0 = lz0 ? Math.round(pm0 / lz0 * 10) / 10 : 0;
const RECHENWERTE = new Set([pm0, auf0, lz0, fte0, Number(form.geplante_kosten_eur) || 0].filter(Boolean));

// 1) Belege nach HERKUNFT (Stufe 1) + Antragsfließtext ohne Befund-Sätze
// Kundenangabe/Quelle: Zitat wörtlich, Zahl im Zitat. Quelle nur aus dem Register (R1). Ableitung: Basis belegt, Zahlen aus der Basis.
// Erklärung: keine fremden Zahlen, Unternehmen nicht Gegenstand, keine Quellenverweise. Zur Bestätigung: markiert, Kunde bestätigt.
const HERK = ['Kundenangabe', 'Quelle', 'Ableitung', 'Erklärung', 'Zur Bestätigung'];
// Dokument(e) zu einer Angabe wie "N1" oder "N1/R1": Texte der genannten Dokumente zusammen
const docsVon = id => { const ids = String(id || '').split(/[^A-Z0-9]+/).filter(Boolean); const ds = docs.filter(d => ids.includes(d.id)); return ds.length ? { id: ids.join('/'), text: ds.map(d => d.text).join(String.fromCharCode(10)) } : null; };
const herkunftVon = x => HERK.includes(x.herkunft) ? x.herkunft : (istFachwissen(x) ? 'Erklärung' : 'Kundenangabe');
const FIRMENKERN = String(form.firma || '').replace(/\([^)]*\)/g, ' ').replace(/\b(GmbH|AG|KG|UG|mbH|Co|OHG|GbR|SE|KGaA)\b\.?/gi, ' ').replace(/[&+,.]/g, ' ')
  .split(/\s+/).filter(w => w.length >= 4).map(w => w.toLowerCase());
const UNTERNEHMEN_RE = /\b(?:das|dem|des|die)\s+(?:Unternehmen|Firma|Antragsteller(?:in)?)\b|\b(?:die|der|dem)\s+Geschäftsführ|\bder Kunde\b/i;
const ueberFirma = s => UNTERNEHMEN_RE.test(s) || FIRMENKERN.some(w => String(s).toLowerCase().includes(w));
const QUELLVERWEIS = /et al\.|\bStudien?\b|\bdoi\b|https?:|www\.|\(\s*[A-ZÄÖÜ][a-zäöüß-]+,?\s+(?:19|20)\d{2}\s*\)|\blaut\s+(?:einer|der|dem|des)?\s*\S*\s*(?:Bericht|Statistik|Erhebung|Untersuchung|Marktanalyse)|\b(?:DIN|ISO|VDI|ASTM)\s*(?:EN\s*)?(?:ISO\s*)?\d/i;
const SLOP = /bahnbrechend|revolution(?:är|ier)|wegweisend|zukunftsweisend|ganzheitlich|Schlüsseltechnologie|Paradigmenwechsel|einzigartig|game.?changer|state of the art|in der heutigen (?:Zeit|schnelllebigen)|von (?:entscheidender|großer|zentraler) Bedeutung|enormes? Potenzial|völlig neue Maßstäbe|spielt eine (?:entscheidende|zentrale|wichtige|maßgebliche) Rolle|es ist (?:wichtig|entscheidend) zu (?:betonen|beachten)|zusammenfassend lässt sich|einen (?:wichtigen|wesentlichen|entscheidenden) Beitrag (?:leisten|zu leisten)|Mehrwert (?:schaffen|bieten|generieren)|maßgeschneidert|innovative Lösung|nicht zuletzt/i;
const ohneOffen = s => String(s || '').replace(/\[OFFEN[^\]]*\]/g, ' ');
// KI-Stil: Muster, an denen Gutachter maschinell geschriebene Texte erkennen (weicher Prüfhinweis, kein Sperren)
const KI_STIL = [
  [/\bnicht (?:nur |bloß |allein |primär |mehr nur |in erster Linie )?[^.;:]{0,90}?,\s*sondern\b/i, '„nicht …, sondern …“'],
  [/\b(?:genau |gerade )?(?:hier|an dieser Stelle|an dieser Lücke) setzt (?:das|dieses) (?:Vorhaben|Projekt|Konzept)\b|\bsetzt (?:das Vorhaben|das Projekt) genau an\b/i, '„Hier setzt das Vorhaben an“'],
  [/\b(?:im Kern|der Schlüssel liegt|entscheidend ist dabei|die eigentliche Herausforderung|mehr als nur|kurz gesagt|mit anderen Worten)\b/i, 'Effektformel'],
  [/\b(?:schließt|schlägt) (?:das Vorhaben |das Projekt |damit )?(?:eine|die) (?:Lücke|Brücke)\b/i, '„schließt eine Lücke“'],
  [/\b(?:nahtlos|robust und skalierbar|zukunftsfähig|neue Maßstäbe)\b/i, 'Werbeformel'],
  [/\bweniger (?:eine?|als)\b[^.;]{0,80}\bals (?:vielmehr )?\b/i, '„weniger … als …“'],
];
// Berichtsstil: Der Antrag kommt vom Unternehmen selbst – eigene Angaben nicht wie ein Interview wiedergeben ("die Geschäftsführung nennt …")
KI_STIL.push([/\b(?:die Geschäftsführung|das Unternehmen|der Kunde|die Firma|der Antragsteller|die Entwicklungsleitung|[A-ZÄÖÜ][\wäöüß-]+ GmbH)\s+(?:nennt|sieht|schätzt|beziffert|berichtet|gibt an|geht davon aus|bewertet|beschreibt|betont|erwartet|verweist)\b|\b(?:nennt|sieht|schätzt|beziffert|berichtet|erwartet|beschreibt) (?:die Geschäftsführung|das Unternehmen|der Kunde)\b|\b(?:nach|laut) (?:eigenen )?(?:Angaben|Einschätzung|Aussage) (?:des Unternehmens|der Geschäftsführung|des Kunden)\b/i, 'Berichtsstil']);
const kiStil = (satz, zitat) => { const t = KI_STIL.find(([re]) => re.test(satz) && !re.test(zitat || '')); return t ? 'KI-Stil ' + t[1] : ''; };


// Pass 1: Grundprüfung je Beleg
const rohAbschnitte = G.abschnitte.map(g => {
  const a0 = (red.abschnitte || []).find(x => x.id === g.id) || { text: '', aussagen: [], vorschlaege: [], annahmen: [] };
  const ohneEtikett = t => String(t || '').replace(/\s*\[(?:Kundenangabe|Erklärung|Ableitung|Quelle|Zur Bestätigung|Vorschlag)\]/g, '');
  const a = { ...a0, text: ohneEtikett(a0.text), aussagen: (a0.aussagen || []).map(x => ({ ...x, satz: ohneEtikett(x.satz) })) };
  const aussagen = (a.aussagen || []).map(x => {
    let herkunft = herkunftVon(x); const befunde = [];
    // Beschriftung selbst korrigieren, wenn das Zitat wörtlich in einem anderen Dokument steht (kein Inhalt geändert, nur Quelle/Herkunft)
    if (String(x.zitat || '').trim().length >= 8) {
      const angegeben = docsVon(x.quelle_dok);
      const passt = d => d && zitatPruefen(d.text, x.zitat).ok;
      if (!passt(angegeben) || (herkunft === 'Quelle' && !QUELL_DOCS.includes(x.quelle_dok)) || (herkunft !== 'Kundenangabe' && herkunft !== 'Quelle')) {
        const treffer = docs.filter(d => !QUELL_DOCS.includes(d.id)).find(passt) || QUELL_DOCS.map(id => docs.find(d => d.id === id)).find(passt) || null;
        const herkunftNeu = treffer ? (QUELL_DOCS.includes(treffer.id) ? 'Quelle' : 'Kundenangabe') : herkunft;
        if (treffer && (treffer.id !== x.quelle_dok || herkunftNeu !== herkunft) && (herkunft === 'Kundenangabe' || herkunft === 'Quelle' || zahlen(x.satz).length)) {
          x.korrigiert = 'Beschriftung korrigiert: ' + herkunft + ' ' + x.quelle_dok + ' → ' + herkunftNeu + ' ' + treffer.id;
          x.quelle_dok = treffer.id; herkunft = herkunftNeu;
        }
      }
    }
    const mitZitat = herkunft === 'Kundenangabe' || herkunft === 'Quelle';
    if (mitZitat) {
      const d = docsVon(x.quelle_dok);
      if (!d) befunde.push(herkunft === 'Quelle' ? 'Quelle weder vom Berater freigegeben noch vom Co-Piloten geprüft' : 'Kundenangabe ohne Dokument (' + x.quelle_dok + ')');
      else { const zp = zitatPruefen(d.text, x.zitat); if (!zp.ok) befunde.push('Zitat nicht wörtlich in ' + x.quelle_dok); else if (zp.tippfehler) x.hinweis_zitat = 'Tippfehler im Zitat toleriert – Wortlaut prüfen'; }
      if (herkunft === 'Quelle' && !String(x.quelle_dok).split(/[^A-Z0-9]+/).filter(Boolean).every(id => QUELL_DOCS.includes(id))) befunde.push('Quelle weder vom Berater freigegeben noch vom Co-Piloten geprüft');
      const zq = zahlen(x.zitat).map(z => z.wert), zz = new Set(zq);
      if (x.art === 'Rechnung') { zz.add(Math.round(zq.reduce((n, v) => n + v, 0) * 10) / 10); RECHENWERTE.forEach(v => zz.add(v)); }
      zahlen(ohneOffen(x.satz)).filter(z => !zz.has(z.wert)).forEach(z => befunde.push('Zahl ' + z.roh + (x.art === 'Rechnung' ? ' rechnerisch nicht nachvollziehbar' : ' nicht im Zitat')));
    }
    if (herkunft !== 'Quelle' && QUELLVERWEIS.test(x.satz) && !(mitZitat && QUELLVERWEIS.test(x.zitat))) befunde.push('Quellenverweis ohne Eintrag im Quellenregister');
    if (herkunft === 'Erklärung' && ueberFirma(x.satz)) befunde.push('Erklärung mit Aussage über das Unternehmen – braucht Kundenbeleg');
    if (SLOP.test(x.satz) && !SLOP.test(x.zitat || '')) befunde.push('Floskel/Werbesprache');
    if (kiStil(x.satz, x.zitat)) befunde.push(kiStil(x.satz, x.zitat));
    if (/\b(wir|uns|unser\w*|ich)\b/i.test(x.satz)) befunde.push('Notizsatz in Ich-/Wir-Form übernommen – umformulieren');
    if (FLOSKEL.test(x.satz)) befunde.push('Meta-Floskel – Antragssatz neu formulieren oder streichen');
    if (ANREIZ.test(x.satz)) befunde.push('Anreizeffekt-Aussage gehört nicht in den Antrag – Förderbedarf stattdessen über technisches und wirtschaftliches Risiko, Aufwand und Zeitbedarf darstellen');
    return { ...x, herkunft, basis: x.basis || [], befunde, verankert: norm(a.text).includes(norm(x.satz)) };
  });
  // Sätze im Text ohne Herkunftseintrag: gelten als Erklärung und werden so geprüft
  const gelistet = new Set(aussagen.map(x => norm(x.satz)));
  splitSaetze(a.text).filter(z => !gelistet.has(norm(z)) && ohneOffen(z).trim().length > 3).forEach(z => {
    const befunde = [];
    if (/(?<!\p{L})(wir|uns|unser\p{L}*|ich)(?!\p{L})/iu.test(z)) befunde.push('Notizsatz in Ich-/Wir-Form übernommen – umformulieren');
    if (ANREIZ.test(z)) befunde.push('Anreizeffekt-Aussage gehört nicht in den Antrag – Förderbedarf stattdessen über technisches und wirtschaftliches Risiko, Aufwand und Zeitbedarf darstellen');
    if (ueberFirma(z)) befunde.push('Satz ohne Herkunft mit Aussage über das Unternehmen – braucht Kundenbeleg');
    if (QUELLVERWEIS.test(z)) befunde.push('Quellenverweis ohne Eintrag im Quellenregister');
    if (SLOP.test(z)) befunde.push('Floskel/Werbesprache');
    if (kiStil(z)) befunde.push(kiStil(z));
    aussagen.push({ satz: z, herkunft: 'Erklärung', quelle_dok: '–', zitat: '', basis: [], art: 'ohne Herkunft', ohne_herkunft: true, befunde, verankert: true });
  });
  return { g, a, aussagen };
});

// Pass 2: Ableitung/Erklärung/Zur Bestätigung gegen ALLE belegten Sätze (abschnittsübergreifend)
const ZAHLEN_KUNDE = new Set(docs.filter(d => !QUELL_DOCS.includes(d.id)).flatMap(d => zahlen(d.text).map(z => z.wert)));
const belegtGlobal = rohAbschnitte.flatMap(r => r.aussagen.filter(x => (x.herkunft === 'Kundenangabe' || x.herkunft === 'Quelle') && !x.befunde.length));
const zahlenAus = xs => new Set(xs.flatMap(x => zahlen(x.satz).concat(zahlen(x.zitat)).map(z => z.wert)));
const basisTreffer = b => belegtGlobal.filter(x => { const nb = norm(b); return nb.length >= 12 && (norm(x.satz).includes(nb) || nb.includes(norm(x.satz)) || norm(x.zitat).includes(nb)); });
rohAbschnitte.forEach(r => {
  const zahlenAbschnitt = zahlenAus(r.aussagen.filter(x => (x.herkunft === 'Kundenangabe' || x.herkunft === 'Quelle') && !x.befunde.length));
  r.aussagen.forEach(x => {
    if (x.herkunft === 'Kundenangabe' || x.herkunft === 'Quelle') return;
    const treffer = x.basis.flatMap(basisTreffer);
    if (x.herkunft === 'Ableitung' && !treffer.length) x.befunde.push('Ableitung ohne belegte Basis');
    // Zahlen, die wörtlich in den Unterlagen des Unternehmens stehen, sind nicht erfunden (Kontext prüft der Gutachter); Recherche-Zahlen nur als Quelle
    const erlaubt = new Set([...(x.herkunft === 'Ableitung' ? [] : zahlenAbschnitt), ...zahlenAus(treffer), ...ZAHLEN_KUNDE]);
    if (x.herkunft === 'Ableitung' && x.art === 'Rechnung') { const v = [...erlaubt]; erlaubt.add(Math.round(v.reduce((n, w) => n + w, 0) * 10) / 10); RECHENWERTE.forEach(w => erlaubt.add(w)); }
    // Planungsverweise sind keine Fakten: "(Monat 4–8)", "AP3", "M12" – diese Nummern nicht als erfundene Zahlen werten
    const ohnePlanung = s => ohneOffen(s).replace(/\(?\b(?:Projektmonate?|Monate?)\s*\d{1,2}(?:\s*(?:[–-]|bis)\s*\d{1,2})?\)?/g, ' ').replace(/\b(?:AP|M)\s?\d{1,2}\b/g, ' ');
    const unbelegt = [...zahlenAus([{ satz: ohnePlanung(x.satz), zitat: '' }])].filter(w => !erlaubt.has(w));
    // Arbeitsplan (Teil C): Personenmonate und Aufwand sind zunächst ein Vorschlag der Beratung – nicht sperren, sondern zur Abstimmung mit dem Kunden markieren
    if (unbelegt.length && r.g.id === 'C' && /Personenmonat|\bPM\b|Aufwand|Arbeitstage|Personentage/i.test(x.satz)) {
      x.herkunft = 'Zur Bestätigung'; x.art = 'Vorschlag Unternehmensplan'; x.planungsvorschlag = true;
      x.befunde.push('Planungsvorschlag (Personenmonate/Aufwand) – mit dem Kunden abstimmen und in der Projektplanung festhalten');
      return;
    }
    unbelegt.forEach(w => x.befunde.push('Zahl ' + w + ' ohne Beleg (' + x.herkunft + ')'));
  });
});

// Projekttreue: Stellen, die der Reviewer als Abweichung vom Steckbrief meldet und die im Endtext noch stehen
const projekttreue = (gutachten.projekttreue || []).filter(p => norm(p.textstelle).length >= 12);
// Der Reviewer meldet auch Stellen, die der Kunde selbst so gesagt hat. Deshalb prüft der Code nach:
// Stehen die Fachbegriffe des Satzes überwiegend in den Kundenunterlagen, gehört der Satz zum Projekt (keine Abweichung).
const PT_STAEMME = new Set(docs.filter(d => /^(M|N|U|P|S|B)/.test(d.id)).flatMap(d => norm(d.text).split(/[^a-zäöüß0-9]+/).filter(w => w.length >= 5).map(w => w.slice(0, 6))));
const ptDeckung = satz => { const w = [...new Set(norm(satz).split(/[^a-zäöüß0-9]+/).filter(v => v.length >= 5).map(v => v.slice(0, 6)))]; return w.length ? w.filter(v => PT_STAEMME.has(v)).length / w.length : 0; };
rohAbschnitte.forEach(r => r.aussagen.forEach(x => {
  if ((x.herkunft === 'Kundenangabe' || x.herkunft === 'Quelle') && !x.befunde.length) return; // belegte Kundenaussage = Projekt des Kunden, nie Abweichung
  const p = projekttreue.find(p => (p.abschnitt_id === r.g.id || !p.abschnitt_id) && (norm(x.satz).includes(norm(p.textstelle)) || norm(p.textstelle).includes(norm(x.satz))));
  if (!p) return;
  if (ptDeckung(x.satz) >= 0.6) return; // steht inhaltlich in den Kundenunterlagen
  // Vorschlag der Beratung („Zur Bestätigung“) und neue Ziele ohne erfundene Zahl: Hinweis statt Streichung – erfundene Zahlen sperrt die Zahlenprüfung ohnehin
  const vorschlag = x.herkunft === 'Zur Bestätigung' || /neues Ziel/.test(p.art || '');
  x.befunde.push((vorschlag ? 'Steht so nicht im Projekt-Steckbrief' : 'Weicht vom Projekt-Steckbrief ab') + (p.art ? ' (' + p.art + ')' : '') + ': ' + p.abweichung
    + (vorschlag ? ' – mit dem Kunden abstimmen und den Steckbrief ergänzen' : ''));
  x.abweichung_projekt = true;
}));

// Arbeitsplan-Vorschlag gegen die Kundenangaben prüfen (kein KI-Schritt): Nennt der Kunde Personenmonate je Person und Arbeitspaket
// (z. B. „Tobias Brandt: AP1 1,5 / AP2 1 …“), gelten SEINE Werte – fehlende Einträge werden ergänzt, abweichende korrigiert.
const AP_VORSCHLAG = (() => {
  const plan = JSON.parse(JSON.stringify((fach.arbeitsplan_vorschlag || []).filter(x => x && x.id)));
  const abgleich = [];
  if (!plan.length) return { plan, abgleich, kunde: [] };
  const kunde = {}; // nachname → { name, dok, ap: { AP1: 1.5 } } – spätere Dokumente überschreiben frühere
  docs.filter(d => /^(N|U|P)/.test(d.id)).forEach(d => String(d.text || '').split(String.fromCharCode(10)).forEach(zeile => {
    const nm = /^[\s•*–-]*([A-ZÄÖÜ][a-zäöüß]+(?:[ -][A-ZÄÖÜ][a-zäöüß]+)+)/.exec(zeile);
    const paare = [...zeile.matchAll(/AP\s*([0-9]{1,2})\s*[:=]?\s*([0-9]+(?:,[0-9]+)?)(?![0-9]|\s*(?:%|Monat|EUR|€))/g)];
    if (!nm || paare.length < 2) return;
    const nach = nm[1].split(/[ -]/).pop().toLowerCase();
    kunde[nach] = { name: nm[1], dok: d.id, ap: Object.fromEntries(paare.map(m => ['AP' + Number(m[1]), Number(m[2].replace(',', '.'))])) };
  }));
  const trifft = (z, nach) => norm((z.name || '') + ' ' + (z.rolle || '')).split(/[^a-zäöüß]+/).includes(nach);
  Object.entries(kunde).forEach(([nach, k]) => {
    const muster = plan.flatMap(a => a.personal || []).find(z => trifft(z, nach)) || {};
    plan.forEach(a => {
      a.personal = a.personal || [];
      const z = a.personal.find(v => trifft(v, nach)), soll = k.ap[String(a.id).toUpperCase().replace(/\s+/g, '')];
      if (soll === undefined) {
        if (z) { a.personal = a.personal.filter(v => v !== z); abgleich.push({ ap: a.id, person: k.name, art: 'entfernt', alt: z.pm, neu: null, dok: k.dok }); }
      } else if (!z) {
        a.personal.push({ rolle: muster.rolle || k.name, name: k.name, qualifikation: muster.qualifikation || '', pm: soll }); abgleich.push({ ap: a.id, person: k.name, art: 'ergänzt', alt: null, neu: soll, dok: k.dok });
      } else if (Math.abs(Number(z.pm || 0) - soll) > 0.01) { abgleich.push({ ap: a.id, person: k.name, art: 'korrigiert', alt: z.pm, neu: soll, dok: k.dok }); z.pm = soll; }
    });
    Object.keys(k.ap).filter(id => !plan.some(a => String(a.id).toUpperCase().replace(/\s+/g, '') === id)).forEach(id => abgleich.push({ ap: id, person: k.name, art: 'Arbeitspaket fehlt im Vorschlag', alt: null, neu: k.ap[id], dok: k.dok }));
  });
  return { plan, abgleich, kunde: Object.values(kunde).flatMap(k => Object.entries(k.ap).map(([ap, pm]) => ({ ap, person: k.name, pm, dok: k.dok }))) };
})();

// HART (Satz wird gelöscht) nur bei echtem Erfindungs- oder Haftungsrisiko; alles andere WEICH: Satz bleibt, Hinweis für den Berater
const ALLE_ZAHLEN = new Set(docs.flatMap(d => zahlen(d.text).map(z => z.wert)).concat([...RECHENWERTE]));
const istHart = (b, x) => {
  const z = b.match(/^Zahl ([0-9.,]+)/);
  if (z) { if (x.herkunft === 'Zur Bestätigung') return false; const v = zahlen(z[1])[0]; return !v || !ALLE_ZAHLEN.has(v.wert); } // Vorschläge dürfen neue Zahlen enthalten – sie werden ohnehin abgestimmt // nur Zahlen, die in KEINEM Dokument stehen, gelten als erfunden
  if (/Quellenverweis ohne Eintrag|Quelle nicht im Quellenregister|Quelle weder vom Berater freigegeben|Anreizeffekt/.test(b)) return true;
  if (/Zitat nicht wörtlich/.test(b) && x.herkunft === 'Quelle') return true;
  if (/Weicht vom Projekt-Steckbrief ab \((neues Ziel|neues Verfahren)/.test(b)) return true;
  return false;
};
const WEICH_TEXT = b => b.replace(/^Erklärung mit Aussage über das Unternehmen – braucht Kundenbeleg|^Satz ohne Herkunft mit Aussage über das Unternehmen – braucht Kundenbeleg/, 'Aussage über das Unternehmen ohne Beleg – bitte prüfen oder als Vorschlag kennzeichnen')
  .replace(/^Zitat nicht wörtlich in (.*)$/, (m, ids) => { const n = dokName(ids); return 'Die angegebene Belegstelle wurde ' + (/^den /.test(n) ? 'in ' + n : 'in „' + n + '“') + ' nicht wörtlich gefunden – bitte prüfen, ob die Aussage stimmt'; })
  .replace(/^Kundenangabe ohne Dokument.*$/, 'Unklar, aus welcher Unterlage die Angabe stammt – bitte prüfen')
  .replace(/^Zahl ([0-9.,]+) (nicht im Zitat|ohne Beleg.*)$/, 'Die Zahl $1 steht nicht in der angegebenen Belegstelle – bitte prüfen')
  .replace(/^Ableitung ohne belegte Basis$/, 'Schlussfolgerung ohne erkennbare Grundlage im Text – bitte prüfen')
  .replace(/^Notizsatz in Ich-\/Wir-Form übernommen – umformulieren$/, 'Satz in Wir-Form – in die dritte Person umformulieren')
  .replace(/^Floskel\/Werbesprache$/, 'Werbesprache – sachlicher formulieren')
  .replace(/^KI-Stil Berichtsstil$/, 'Berichtsstil („die Geschäftsführung nennt …“) – der Antrag kommt vom Unternehmen selbst: als eigene Aussage formulieren')
  .replace(/^KI-Stil (.*)$/, 'Klingt nach KI-Text ($1) – direkt sagen, was das Vorhaben tut');
const abschnitte = rohAbschnitte.map(({ g, a, aussagen: roh }) => {
  const aussagen = roh.map(x => { const hart = x.befunde.filter(b => istHart(b, x)), weich = x.befunde.filter(b => !istHart(b, x)).map(WEICH_TEXT);
    return { ...x, quelle_name: x.quelle_dok && x.quelle_dok !== '–' ? dokName(x.quelle_dok) : '', befunde: hart, hinweise: weich, ok: hart.length === 0, gesperrt: hart.length > 0 }; });
  const gesperrtNorm = new Set(aussagen.filter(x => x.gesperrt).map(x => norm(x.satz)));
  const antragSaetze = splitSaetze(a.text).filter(s => {
    if (gesperrtNorm.has(norm(s))) return false;
    if (FLOSKEL.test(s) && /\[OFFEN/.test(s) && s.replace(/\[OFFEN[^\]]*\]/g, '').trim().length < 40) return false;
    return true;
  });
  let antragstext = antragSaetze.join(' ').trim();
  const offen = [...String(antragstext || a.text).matchAll(/\[OFFEN:?\s*([^\]]*)\]/g)].map(m => m[1].trim() || 'Angabe fehlt');
  const belegt = new Set(aussagen.filter(x => x.ok).flatMap(x => zahlen(x.satz).concat(zahlen(x.zitat)).map(z => z.wert)));
  const ohneBeleg = zahlen(ohneOffen(antragstext)).filter(z => !belegt.has(z.wert)).map(z => z.roh);
  const vorschlaege = (a.vorschlaege || []).map(v => ({ text: v.text || v }))
    .concat(aussagen.filter(x => x.gesperrt && x.befunde.some(b => /Erklärung mit Aussage|ohne Herkunft mit Aussage|Ableitung ohne|Meta-Floskel|Zahl .* (nicht im Zitat|ohne Beleg)/.test(b)))
      .map(x => ({ text: '[aus Antrag entfernt] ' + x.satz })));
  const notizstil = g.id === 'C' ? [] : splitSaetze(antragstext).filter(s => NOTIZSTIL.test(s));
  const wortgleich = aussagen.filter(x => !x.gesperrt && String(x.zitat).length > 50 && norm(x.satz) === norm(x.zitat)).length;
  const bestaetigen = aussagen.filter(x => x.ok && x.herkunft === 'Zur Bestätigung').map(x => x.satz);
  const annahmen = (a.annahmen || []).map(n => ({ abschnitt_id: g.id, annahme: n.annahme, rueckfrage: n.rueckfrage }));
  return { id: g.id, teil: g.teil, titel: g.titel, platzhalter: g.platzhalter, text: a.text, antragstext, aussagen, vorschlaege, zahlen_ohne_beleg: ohneBeleg, offen,
    notizstil, wortgleich, bestaetigen, annahmen, argumentation: g.argumentation || [], entfernt: aussagen.filter(x => x.gesperrt).map(x => x.satz) };
});
// Projekt-Steckbrief (Analyst) – Zitate geprüft; Messlatte für die Projekttreue, Berater bestätigt an Gate A
const steckbriefBestaetigt = !!((PA.akte || {}).steckbrief || {}).bestaetigt;
const steckbrief = (analyse.steckbrief || []).map(p => { const d = docs.find(k => k.id === p.quelle_dok); return { ...p, quelle_name: dokName(p.quelle_dok), ok: !!d && zitatPruefen(d.text, p.zitat).ok }; });
const annahmenAlle = abschnitte.flatMap(a => a.annahmen);

// 1b) Rechnungen des Marktanalysten – der Code rechnet; Ergebnis in den Text nur, wenn alle Werte belegt sind
// Eigener Formelrechner (kein eval): Zahlen, Variablen, + - * /, Klammern. Fehlende Variable → NaN.
function formelRechnen(formel, werte) {
  const t = formel.match(/[A-Za-z_][A-Za-z0-9_]*|\d+(?:[.,]\d+)?|[-+*\/()]/g) || [];
  if (t.join('') !== formel.replace(/\s+/g, '')) throw new Error('unerlaubte Zeichen');
  let i = 0;
  const faktor = () => {
    const x = t[i++];
    if (x === '(') { const v = summe(); if (t[i++] !== ')') throw new Error('Klammer fehlt'); return v; }
    if (x === '-') return -faktor();
    if (x !== undefined && /^\d/.test(x)) return parseFloat(x.replace(',', '.'));
    if (x !== undefined && /^[A-Za-z_]/.test(x)) { const v = werte[x]; return (v === null || v === undefined) ? NaN : Number(v); }
    throw new Error('unerwartet: ' + x);
  };
  const produkt = () => { let v = faktor(); while (t[i] === '*' || t[i] === '/') { const op = t[i++]; const w = faktor(); v = op === '*' ? v * w : v / w; } return v; };
  const summe = () => { let v = produkt(); while (t[i] === '+' || t[i] === '-') { const op = t[i++]; const w = produkt(); v = op === '+' ? v + w : v - w; } return v; };
  const v = summe(); if (i !== t.length) throw new Error('Rest nach Formel'); return v;
}
const rechnungen = (markt.rechnungen || []).concat(fach.rechnungen || []).map(r => {
  const variablen = (r.variablen || []).map(v => {
    let belegt = false;
    if (v.wert !== null && v.wert !== undefined && (v.herkunft === 'Kundenangabe' || v.herkunft === 'Quelle')) {
      v.quelle_dok = /^K[0-9]+$/i.test(String(v.quelle_dok || '')) ? 'K' : (/^Q[0-9]+$/i.test(String(v.quelle_dok || '')) ? 'R1' : v.quelle_dok); // Einzelnummer → Dokument
      const d = docs.find(k => k.id === v.quelle_dok);
      // Einheiten im Zitat zulassen: "3 Mio. EUR" = 3000000, "5 Tonnen" = 5000 kg – nur wenn das Wort im Zitat steht
      const zt = String(v.zitat || '');
      const faktoren = [1].concat(/mio\b|million/i.test(zt) ? [1e6] : [], /mrd\b|milliarde/i.test(zt) ? [1e9] : [], /tsd\b|tausend/i.test(zt) ? [1e3] : [],
        /tonne|\d\s*t\b/i.test(zt) ? [1e3] : []);
      const passt = z => faktoren.some(f => Math.abs(z.wert * f - Number(v.wert)) < 1e-9 * Math.max(1, Math.abs(Number(v.wert))));
      belegt = !!d && (v.herkunft !== 'Quelle' || QUELL_DOCS.includes(v.quelle_dok)) && zitatPruefen(d.text, v.zitat).ok && zahlen(v.zitat).some(passt);
    }
    // Annahme: erlaubt, wenn Wert und nachvollziehbare Begründung vorhanden – im Text als Annahme zu kennzeichnen
    const annahme = !belegt && v.herkunft === 'Annahme' && v.wert !== null && v.wert !== undefined && String(v.begruendung || '').trim().length >= 15;
    return { ...v, belegt, annahme };
  });
  let ergebnis = null, fehler = '';
  const werte = {}; variablen.forEach(v => { werte[v.name] = v.wert; });
  try { const x = formelRechnen(String(r.formel || ''), werte); if (Number.isFinite(x)) ergebnis = x; else fehler = 'Werte fehlen'; } catch (e) { fehler = 'Formel nicht auswertbar: ' + e.message; }
  const annahmen = variablen.filter(v => v.annahme);
  const fehlend = variablen.filter(v => !v.belegt && !v.annahme).map(v => v.name + (v.herkunft === 'Annahme' ? ' (Annahme ohne Wert oder Begründung)' : ' (nicht belegt)'));
  const imText = ergebnis !== null && !fehlend.length;
  const fmt = x => (Math.abs(x) >= 100 ? Math.round(x) : Math.round(x * 100) / 100).toLocaleString('de-DE');
  return { ...r, variablen, ergebnis, ergebnis_zahl: ergebnis === null ? null : fmt(ergebnis), ergebnis_text: ergebnis === null ? null : fmt(ergebnis) + (r.ergebnis_einheit ? ' ' + r.ergebnis_einheit : ''), im_text: imText, fehlend, fehler, annahmen };
});
const ANNAHME_WORT = /annahme|angenommen|unterstellt|geschätzt|schätzung|szenario|unter der voraussetzung|ausgegangen/i;
const rechnungEinsetzen = t => String(t || '').replace(/⟨\s*([MT]\d+)\s*⟩/g, (m, id, pos, ganz) => {
  const r = rechnungen.find(x => x.id === id);
  if (r) r.platziert = true;
  if (r && r.im_text && r.annahmen.length) { r.annahme_gekennzeichnet = r.annahme_gekennzeichnet || ANNAHME_WORT.test(ganz.slice(Math.max(0, pos - 350), pos + 120)); }
  if (!r) return '[OFFEN: Rechnung ' + id + ' fehlt]';
  return r.im_text ? r.ergebnis_zahl : '[OFFEN: Ergebnis ' + id + ' – ' + (r.beschreibung || '') + '; fehlt: ' + (r.fehlend.join(', ') || r.fehler) + ']';
});
abschnitte.forEach(a => { a.antragstext = rechnungEinsetzen(a.antragstext); a.bestaetigen = a.bestaetigen.map(rechnungEinsetzen); });

// 0) Fassung des Beraters (in der App bearbeitet und gespeichert): ersetzt den Abschnittstext. Der Berater verantwortet sie;
//    Belege, Vorschläge und Quellen bleiben, soweit der Satz unverändert vorkommt. Quellennummern [n] setzt der Code neu.
const BERATER = (() => { try { const b = form.berater_texte; return b ? (typeof b === 'string' ? JSON.parse(b) : b) : {}; } catch (e) { return {}; } })();
abschnitte.forEach(a => {
  const b = BERATER[a.id];
  if (!b || typeof b.text !== 'string') return;
  const t = b.text.replace(/[ 	]*\[\d+\]/g, '').trim();
  const kiSaetze = new Set(splitSaetze(a.antragstext).map(norm)); // Fassung der KI vor der Bearbeitung
  a.antragstext = t; a.vom_berater = { am: b.am || '', art: b.art || 'Berater' };
  a.aussagen = a.aussagen.filter(x => x.satz && t.includes(x.satz));
  // Satzgenau: was der Berater neu formuliert oder geändert hat, ist als „Berater“ gekennzeichnet (nicht bei KI-Anpassung an die Planung)
  if ((b.art || 'Berater') === 'Berater') splitSaetze(t).forEach(s => {
    if (kiSaetze.has(norm(s)) || a.aussagen.some(x => x.satz === s)) return;
    a.aussagen.push({ satz: s, herkunft: 'Berater', quelle_dok: '', zitat: '', basis: [], art: 'Berater', ok: true, gesperrt: false, befunde: [], hinweise: [], verankert: true, vom_berater: b.am || true });
  });
  a.bestaetigen = a.aussagen.filter(x => x.ok && x.herkunft === 'Zur Bestätigung').map(x => x.satz);
});

// 0b) Herkunft automatisch zuordnen: Sätze ohne Beleg, die eine Angabe des Kunden wiedergeben, bekommen das Zitat aus seinen Unterlagen.
//     Deckt das Zitat nur einen Teil des Satzes ab, hat die KI präzisiert → Vorschlag zur Bestätigung (mit dem Kunden abstimmen).
const KUNDEN_DOKS = docs.filter(d => /^(M|N|U|P|S|B)/.test(d.id));
const stammWorte = s => new Set(norm(s).split(/[^a-zäöüß0-9]+/).filter(w => w.length >= 4 && !/^\d+$/.test(w)).map(w => w.slice(0, 6)));
const zahlWerte = s => zahlen(ohneOffen(s)).map(z => z.wert).filter(v => !(v >= 1900 && v <= 2100));
const SEGMENTE = KUNDEN_DOKS.flatMap(d => String(d.text || '').split(/\n+/).flatMap(z => [z].concat(z.split(/;\s*/), splitSaetze(z.replace(/^\s*[-•*]\s*/, ''))))
  .map(z => z.replace(/^\s*[-•*]\s*/, '').trim()).filter(z => z.length >= 20)
  .map(z => ({ dok: d.id, text: z, worte: stammWorte(z), zahlen: zahlWerte(z) })));
let autoKunde = 0;
abschnitte.forEach(a => {
  splitSaetze(a.antragstext).forEach(s => {
    if (/\[OFFEN/.test(s) && ohneOffen(s).trim().length < 30) return;
    const x = a.aussagen.find(y => y.satz === s);
    if (x && x.herkunft !== 'Erklärung') return; // schon belegt, Vorschlag, Quelle, Berater …
    const sw = stammWorte(s), sz = zahlWerte(s);
    if (sw.size < 3) return;
    let best = null;
    SEGMENTE.forEach(g => {
      let geteilt = 0; g.worte.forEach(w => { if (sw.has(w)) geteilt++; });
      const zahlOk = !g.zahlen.length || g.zahlen.every(v => sz.includes(v));
      const zahlGeteilt = g.zahlen.some(v => sz.includes(v));
      if (!zahlOk || geteilt < 2) return;
      const segAnteil = geteilt / Math.max(1, g.worte.size);           // wie viel der Kundenangabe steckt im Satz
      if (segAnteil < (zahlGeteilt ? 0.4 : 0.6)) return;
      const satzAnteil = geteilt / Math.max(1, sw.size);               // wie viel des Satzes deckt die Kundenangabe
      if (!best || segAnteil + satzAnteil > best.p) best = { g, p: segAnteil + satzAnteil, satzAnteil };
    });
    if (!best) return;
    const neu = { satz: s, quelle_dok: best.g.dok, zitat: best.g.text, basis: [], ok: true, gesperrt: false, befunde: [], verankert: true, herkunft_automatisch: true };
    Object.assign(neu, { herkunft: 'Kundenangabe', art: 'Kundenangabe', hinweise: [] }); autoKunde++;
    neu.quelle_name = dokName(best.g.dok);
    if (x) Object.assign(x, neu); else a.aussagen.push(neu);
  });
  a.bestaetigen = a.aussagen.filter(x => x.ok && x.herkunft === 'Zur Bestätigung').map(x => x.satz);
});

// 0c) Präzisierungen der KI in belegten Kundensätzen: nur die Wörter, die weder im Zitat noch irgendwo in den Unterlagen des Kunden
//     vorkommen, werden als Teil zur Abstimmung markiert (der übrige Satz bleibt belegt).
const GENERISCH = new Set(['projek', 'vorhab', 'entwic', 'zielwe', 'verbes', 'untern', 'lösung', 'system', 'verfah', 'ergebn', 'beitra', 'grundl', 'deutli',
  'insbes', 'zentra', 'wesent', 'bereit', 'sowie', 'sollen', 'werden', 'wurden', 'zudem', 'damit', 'dieser', 'dieses', 'diese', 'jeweil', 'darübe', 'hinaus',
  'gegenü', 'bezieh', 'erreic', 'ermögl', 'konkre', 'mindes', 'höchst', 'zusätz', 'dadurc', 'hierbe', 'welche', 'sodass', 'sollte', 'können', 'müssen',
  'umsetz', 'einsat', 'betrie', 'anwend', 'nutzun', 'weiter', 'gleich', 'jedoch', 'allerd', 'wobei', 'beträg', 'liegen', 'dient', 'festge', 'gilt', 'führen',
  'ausgel', 'erfolg', 'stellt', 'besteh', 'kennzu', 'kenngr', 'zielgr', 'krite']);
const KUNDEN_STAEMME = new Set(KUNDEN_DOKS.flatMap(d => norm(d.text).split(/[^a-zäöüß0-9]+/).filter(w => w.length >= 4).map(w => w.slice(0, 6))));
function praezisierungen(satz, zitat) {
  const zst = new Set(norm(zitat).split(/[^a-zäöüß0-9]+/).filter(w => w.length >= 4).map(w => w.slice(0, 6)));
  const tok = [...String(satz).matchAll(/[\p{L}\p{N}][\p{L}\p{N}]*/gu)].map(m => {
    const w = m[0].toLowerCase(), st = w.slice(0, 6);
    const inhalt = w.length >= 5 && !/^\d/.test(w) && !GENERISCH.has(st);
    const neu = inhalt && !zst.has(st) && !KUNDEN_STAEMME.has(st);
    return { s: m.index, e: m.index + m[0].length, neu, nomen: neu && m.index > 0 && /^\p{Lu}/u.test(m[0]) }; // neue Fachbegriffe = großgeschriebene Substantive
  });
  const gruppen = []; let g = null, luecke = 0;
  tok.forEach((t, i) => {
    if (t.neu) { if (g && luecke <= 3) { g.ende = i; g.n++; g.nomen += t.nomen ? 1 : 0; } else { g = { anf: i, ende: i, n: 1, nomen: t.nomen ? 1 : 0 }; gruppen.push(g); } luecke = 0; }
    else if (g) luecke++;
  });
  return gruppen.filter(x => x.nomen >= 2).map(x => {
    let anf = x.anf; while (anf < x.ende && !tok[anf].nomen) anf++;              // vorn bis zum ersten neuen Fachbegriff kürzen
    let ende = x.ende; if (ende + 2 < tok.length && /^\p{Lu}/u.test(String(satz).slice(tok[ende + 1].s, tok[ende + 1].e))) ende++; // folgendes Substantiv mitnehmen
    return String(satz).slice(tok[anf].s, tok[ende].e);
  }).filter(x => x.length >= 12);
}
let praezGesamt = 0;
abschnitte.forEach(a => {
  a.aussagen.forEach(x => {
    if (x.herkunft !== 'Kundenangabe' || !x.zitat || x.gesperrt || !String(a.antragstext || '').includes(x.satz)) return;
    const p = praezisierungen(x.satz, x.zitat);
    const schon = new Set(a.aussagen.filter(y => y !== x && y.satz === x.satz).flatMap(y => y.praezisierungen || []));
    const p2 = p.filter(q => !schon.has(q));
    if (p2.length) { x.praezisierungen = p2; praezGesamt += p2.length; }
  });
  a.bestaetigen = a.aussagen.filter(x => x.ok && x.herkunft === 'Zur Bestätigung').map(x => x.satz)
    .concat(a.aussagen.flatMap(x => (x.praezisierungen || []).map(p => 'Präzisierung „' + p + '“ in: ' + x.satz)));
});
// 0d) Lesbarkeit: lange Blöcke in Absätze gliedern, eingebettete Listen ("- Größe: …") als Liste – Sätze bleiben unverändert
abschnitte.forEach(a => { a.antragstext = absaetze(a.antragstext); });

// 1a) Rechnung durch Code: Personalaufwand in C, falls nicht schon genannt
const abC = abschnitte.find(a => a.id === 'C');
if (abC && !abC.vom_berater && pm0 > 0 && !zahlen(abC.antragstext).some(z => z.wert === pm0)) {
  const satz = `Der Personalaufwand beträgt insgesamt ${pm0} Personenmonate` + (lz0 ? `, das entspricht ${fte0.toFixed(1).replace('.', ',')} Vollzeitäquivalenten über ${lz0} Monate.` : '.');
  abC.antragstext = (abC.antragstext ? abC.antragstext + ' ' : '') + satz;
  abC.aussagen.push({ satz, herkunft: 'Ableitung', basis: [], quelle_dok: 'Code', zitat: 'Summe der belegten Kalkulationszeilen', art: 'Rechnung', ok: true, gesperrt: false, befunde: [], verankert: true, vom_code: true });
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
    // Warnsignale werden NICHT in den Antrag gesetzt (Beratersicht): nur Hinweis für den Berater im Beraterbericht
  }
});

// 1c) Kein leerer Abschnitt: Lücken des Analysten (sonst Leitfragen) als [OFFEN] einsetzen
abschnitte.forEach(a => {
  const woerterOhneOffen = String(a.antragstext || '').replace(/\[OFFEN[^\]]*\]/g, ' ').split(/\s+/).filter(Boolean).length;
  if (a.vom_berater || woerterOhneOffen >= 5 || /\[OFFEN/.test(a.antragstext || '')) return;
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

// 2) Einwände und Fragen (Kunde max. 12, Recherche/Berater getrennt)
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
  .concat(spannungen.filter(s => s.hypothese_blatt).map(s => `Prüffrage zu Spannung ${s.abschnitt_id} („${s.aussage}“): ${s.hypothese_blatt}`))
  .concat(rechnungen.filter(r => r.im_text && r.annahmen.length).map(r => `Annahme in Rechnung ${r.id} (${r.abschnitt_id}) prüfen: ` + r.annahmen.map(v => v.name + ' = ' + v.wert + ' ' + (v.einheit || '') + ' – ' + v.begruendung).join('; ')
    + (r.annahme_gekennzeichnet || !r.platziert ? '' : ' ⚠ im Antragstext nicht als Annahme benannt')));

const wortSet = t => new Set(norm(t).replace(/[^a-zäöüß0-9]+/g, ' ').split(' ').filter(w => w.length > 4));
const aehnlich = (a, b) => { const A = wortSet(a), B = wortSet(b); if (!A.size || !B.size) return false; let n = 0; A.forEach(w => { if (B.has(w)) n++; }); return n / Math.min(A.size, B.size) >= 0.6; };
const kiFragen = [];
const pushFrage = (f, quelle) => {
  if (kiFragen.some(g => g.adressat === f.adressat && aehnlich(g.frage, f.frage))) return;
  kiFragen.push({ ...f, quelle });
};
(analyse.fragen || []).forEach(f => pushFrage(f, 'Analyst (KI)'));
(gutachten.fragen || []).forEach(f => pushFrage(f, 'Reviewer (KI)'));
// Abbildungen für Teil A: beim Kunden anfragen (Skizze, Foto, Messdiagramm) – höchstens 3, als eigene Frage mit Markierung „abbildung“
(fach.abbildungen || []).filter(b => b && b.was && /^A/.test(b.abschnitt_id || '')).slice(0, 3).forEach(b => pushFrage({
  frage: b.anfrage_an_kunde || ('Können Sie uns für den Antrag eine Abbildung schicken: ' + b.was + '?'), adressat: 'Kunde: Entwicklung/Technik', prioritaet: 2,
  abschnitte: [b.abschnitt_id], warum: 'Abbildung für ' + b.abschnitt_id + ': ' + (b.warum || b.was), abbildung: { abschnitt: b.abschnitt_id, was: b.was } }, 'Fachexperte (Abbildung)'));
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
const n2Zeilen = antwortDocs.length ? antwortDocs.map(d => d.text).join(String.fromCharCode(10)).split(/\n+/).map(z => z.trim()).filter(z => z.length > 20) : [];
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
// Abbildungs-Anfragen haben einen festen Platz (sonst fielen sie als Prio 2 hinter die inhaltlichen Fragen zurück)
const bildFragen = kiFragen.filter(f => istKunde(f) && f.abbildung && !f.erledigt_durch_n2);
// Rückfragen der Projektplanung (Gehälter, Namen, Bestätigung vorgeschlagener Sach- und Fremdkosten, übersehene Kosten) – ebenfalls fester Platz
// Gehalt oder Finanzierung schon in den Unterlagen des Kunden genannt? Dann ist es Aufgabe des Beraters (in die Planung eintragen), keine Frage an den Kunden.
const kundenZeilen = KUNDEN_DOKS.flatMap(d => String(d.text || '').split(String.fromCharCode(10)));
const schonGeliefert = f => {
  const g = String(f.frage).match(/Gehaltskosten[^?]*für (.+?)[?]/);
  if (g) { const namen = g[1].replace(/[()]/g, ' ').split(' ').filter(w => w.length >= 4); return kundenZeilen.some(z => /gehalt|brutto/i.test(z) && namen.some(n => z.includes(n))); }
  if (/Eigenanteil/.test(f.frage)) return kundenZeilen.some(z => /Eigenanteil/i.test(z) && /Eigenmittel|Darlehen|Kredit|Rücklage/i.test(z));
  return false;
};
const planFragenAlle = (planung && !planung.fehler ? planung.fragen || [] : []).filter(f => /^Kunde/.test(f.adressat || ''));
const planungAusUnterlagen = planFragenAlle.filter(schonGeliefert).map(f => f.frage);
const planFragen = planFragenAlle.filter(f => !schonGeliefert(f)).slice(0, 6)
  .map(f => ({ frage: f.frage, adressat: 'Kunde: Geschäftsführung', prioritaet: f.prioritaet || 2, warum: (f.warum || '') + (f.fundstelle ? ' (' + f.fundstelle + ')' : ''), abschnitte: ['C'], quelle: 'Projektplanung', planung: true }));
const kundenRoh = kiFragen.filter(f => istKunde(f) && !f.abbildung && !f.erledigt_durch_n2).sort((a, b) => (a.prioritaet - b.prioritaet) || ((a.quelle === 'Code-Regel' ? 0 : 1) - (b.quelle === 'Code-Regel' ? 0 : 1)))
  .slice(0, 12 - bildFragen.length - planFragen.length).concat(bildFragen, planFragen);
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
  ...kernBefunde.map(x => `Kundenaussage bewusst nicht im Antrag: „${x.notiz}“ (${x.label}) – fachlich richtig dargestellt? Ggf. mit dem Kunden klären.`),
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
  // Stufe 1 – Herkunftsmodell
  herkunft_kunde: alle.filter(x => x.ok && x.herkunft === 'Kundenangabe').length,
  herkunft_quelle: alle.filter(x => x.ok && x.herkunft === 'Quelle').length,
  herkunft_ableitung: alle.filter(x => x.ok && x.herkunft === 'Ableitung').length,
  herkunft_erklaerung: alle.filter(x => x.ok && x.herkunft === 'Erklärung').length,
  herkunft_berater: alle.filter(x => x.herkunft === 'Berater').length, herkunft_automatisch_kunde: autoKunde, praezisierungen_ki: praezGesamt,
  saetze_ohne_herkunft: alle.filter(x => x.ohne_herkunft).length,
  zur_bestaetigung: abschnitte.reduce((n, a) => n + a.bestaetigen.length, 0),
  annahmen_blatt: annahmenAlle.length,
  quellen_nicht_im_register: alle.filter(x => x.befunde.some(b => /Quellenregister|Quelle weder vom Berater freigegeben/.test(b))).length,
  abweichung_projekt: alle.filter(x => x.abweichung_projekt).length,
  floskeln: alle.filter(x => x.befunde.includes('Floskel/Werbesprache')).length,
  beschriftung_korrigiert: alle.filter(x => x.korrigiert).length,
  hinweise_zu_pruefen: alle.filter(x => !x.gesperrt && (x.hinweise || []).length).length,
  ueberarbeitung_verworfen: ueberarbeitungVerworfen.length,
  literatur_kandidaten: RE ? (RE.kandidaten || []).filter(k => k.status !== 'freigegeben').length : 0,
  saetze_mit_kandidat_quelle: alle.filter(x => x.ok && x.herkunft === 'Quelle' && x.quelle_dok === 'K').length,
  rechnungen: rechnungen.length, rechnungen_im_text: rechnungen.filter(r => r.im_text).length,
  rechnungen_mit_annahme: rechnungen.filter(r => r.im_text && r.annahmen.length).length, annahmen_nicht_benannt: rechnungen.filter(r => r.im_text && r.platziert && r.annahmen.length && !r.annahme_gekennzeichnet).length,
  fachdossier_literatur_noetig: (fach.fachdossier || []).filter(f => f.sicherheit === 'Literatur nötig').length,
  steckbrief_punkte: steckbrief.length + ' (' + steckbrief.filter(p => !p.ok).length + ' ohne gültiges Zitat)',
};
const einreichungsreif = steckbriefBestaetigt && checks.offen === 0 && checks.zur_bestaetigung === 0 && checks.saetze_mit_kandidat_quelle === 0 && checks.notizstil === 0 && checks.belege_mit_befund === 0 && checks.zahlen_ohne_beleg === 0
  && ff.einschaetzung === 'voraussichtlich förderfähig' && !kundenRoh.some(f => f.prioritaet === 1) && !bewertung.some(b => ['schwach', 'fehlt'].includes(b.note));
const status = einreichungsreif ? 'Entwurf vollständig – fachliche Freigabe durch den Berater erforderlich' : 'NICHT EINREICHUNGSREIF – offene Informationen, Befunde oder Schwächen (siehe Beraterbericht)';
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

// Welcher Literatur-Kandidat trägt ein Zitat? (Titel/Abstract enthalten den Zitatanfang)
const kandidatZu = z => (RE && RE.kandidaten || []).find(k => String(z || '').length > 10 && norm(k.titel + ' ' + (k.abstract || '') + ' ' + (k.zitat_geprueft || '') + ' ' + (k.auszug || '')).includes(norm(z).slice(0, 40))) || null;
// 6b) PROJEKTMANAGEMENT über beliebig viele Treffen: Fragen verfolgen, Frist, Bedarf an Kundeninformationen, Tagesordnung, Fortschritt
// Engpass sind die Informationen des Kunden – daher: wer muss was bis wann liefern.
const akteAlt = PA.akte, runde = PA.runde, heuteIso = new Date().toISOString().slice(0, 10);
const tageZwischen = (a, b) => Math.round((Date.parse(b) - Date.parse(a)) / 86400000);
const datumMinus = (iso, tage) => new Date(Date.parse(iso) - tage * 86400000).toISOString().slice(0, 10);
const PUFFER_TAGE = { 1: 21, 2: 14, 3: 10 }; // Antwort spätestens so viele Tage vor der Frist (Schreiben, Prüfung, Freigabe) – Planungsannahme
const frist = form.abgabefrist || akteAlt.abgabefrist || null;
const tageBisFrist = frist ? tageZwischen(PA.datum || heuteIso, frist) : null;
const fragenAkte = (akteAlt.fragen || []).map(q => ({ ...q }));
const ABGLEICH = (() => { try { const b = form.fragen_abgleich; const j = b ? (typeof b === 'string' ? JSON.parse(b) : b) : null; return Object.fromEntries(((j || {}).fragen || []).map(x => [x.id, x])); } catch (e) { return {}; } })();
let abglVoll = 0, abglTeil = 0;
let qNr = fragenAkte.reduce((m, q) => Math.max(m, Number(String(q.id).replace(/\D/g, '')) || 0), 0);
// a) Bisher offene Fragen: in diesem Treffen beantwortet? sonst gelten sie als beim Kunden angefragt
fragenAkte.forEach(q => {
  if (q.status === 'beantwortet' || q.status === 'entfallen') return;
  // Zuerst über die Fragennummer: die App speichert Antworten als "Q1 (Frage): Antwort" (eindeutig, kein Raten)
  const perId = antwortDocs.filter(d => d.runde === runde).map(d => d.text).join(String.fromCharCode(10)).split(/\n+/)
    .find(z => z.trim().startsWith(q.id + ' (') || z.trim().startsWith(q.id + ':'));
  // dann der KI-Abgleich mit den neuen Inputs (Fundstelle vom Läufer wörtlich geprüft), zuletzt der Wortvergleich
  const ab = !perId && ABGLEICH[q.id];
  if (ab && ab.status === 'teilweise') {
    if (!q.frage_ursprung) q.frage_ursprung = q.frage;
    q.teilantworten = (q.teilantworten || []).concat({ runde, text: ab.fundstelle, dok: ab.dok });
    if (ab.rest_frage) q.frage = ab.rest_frage;
    q.status = 'beim Kunden'; q.teilweise_runde = runde; q.angefragt_runde = q.angefragt_runde || q.erstellt_runde; abglTeil++;
    return;
  }
  const e = perId ? { antwort: perId.trim() } : (ab ? { antwort: ab.fundstelle, dok: ab.dok, abgleich: true } : erledigt.find(x => aehnlich(x.frage, q.frage)));
  if (e) { q.status = 'beantwortet'; q.beantwortet_runde = runde; q.antwort = e.antwort; if (e.dok) q.antwort_dok = e.dok; q.erkannt = perId ? 'Zuordnung' : (e.abgleich ? 'KI-Abgleich' : 'Wortvergleich'); if (ab) abglVoll++; }
  else if (q.status === 'offen' && q.erstellt_runde < runde) { q.status = 'beim Kunden'; q.angefragt_runde = q.erstellt_runde; }
});
// b) Fragen dieses Laufs (Kunde) übernehmen oder neu anlegen
const q_offen = q => q.status === 'offen' || q.status === 'beim Kunden';
const aktuelleKundenfragen = fragen.filter(f => String(f.adressat || '').startsWith('Kunde'));
const gesehen = new Set();
// Bündelung (vom Läufer per KI ermittelt, Ergebnis im Formular): gleichbedeutende Fragen zusammenführen, schon beantwortete nicht erneut stellen
const BUEND = (() => { try { const b = form.fragen_buendelung; return b ? (typeof b === 'string' ? JSON.parse(b) : b) : null; } catch (e) { return null; } })();
const fKey = t => norm(t).slice(0, 160);
const schonBeantwortet = new Set(((BUEND || {}).bereits_beantwortet || []).map(fKey));
const ersatz = {};
((BUEND || {}).gruppen || []).forEach(g => (g.mitglieder || []).forEach((m, i) => { ersatz[fKey(m)] = { haupt: fKey(g.mitglieder[0]), text: g.text || g.mitglieder[0], erster: i === 0 }; }));
let zusammengefuehrt = 0, alsBeantwortetErkannt = 0;
aktuelleKundenfragen.forEach(f0 => {
  let f = f0;
  const key = fKey(f.frage), e = ersatz[key];
  if (schonBeantwortet.has(key)) { alsBeantwortetErkannt++; return; }
  if (e && !e.erster) {
    const h = fragenAkte.find(q => fKey(q.frage) === e.haupt || fKey(q.frage) === fKey(e.text));
    const hauptKommt = aktuelleKundenfragen.some(x => fKey(x.frage) === e.haupt);
    if (h || hauptKommt) { if (h) { gesehen.add(h.id); if (q_offen(h)) h.frage = e.text; } zusammengefuehrt++; return; }
  }
  if (e && e.erster) f = { ...f, frage: e.text };
  // Planungsfragen sind formelhaft („Wer übernimmt die Rolle X?“) – nur bei exakt gleichem Text zusammenführen
  const q = fragenAkte.find(q => q.status !== 'beantwortet' && q.status !== 'entfallen' && (f.planung ? q.frage === f.frage : aehnlich(q.frage, f.frage)));
  if (q) { q.prioritaet = Math.min(q.prioritaet || 3, f.prioritaet || 3); q.warum = f.warum || q.warum; q.abschnitte = f.abschnitte || q.abschnitte; gesehen.add(q.id); }
  else if (fragenAkte.some(q => q.status === 'beantwortet' && q.beantwortet_runde === runde && aehnlich(q.frage, f.frage))) { /* gerade beantwortet – nicht neu anlegen */ }
  else { const neuQ = { id: 'Q' + (++qNr), frage: f.frage, adressat: f.adressat, prioritaet: f.prioritaet, warum: f.warum || '', abschnitte: f.abschnitte || [], status: 'offen', erstellt_runde: runde, ...(f.abbildung ? { abbildung: f.abbildung } : {}) }; fragenAkte.push(neuQ); gesehen.add(neuQ.id); }
});
((BUEND || {}).gruppen || []).forEach(g => { const h = fragenAkte.find(q => fKey(q.frage) === fKey((g.mitglieder || [])[0] || '')); if (h && q_offen(h) && g.text) { h.frage = g.text; gesehen.add(h.id); } });
checks.planung_aus_unterlagen = planungAusUnterlagen; checks.fragen_zusammengefuehrt = zusammengefuehrt; checks.fragen_schon_beantwortet = alsBeantwortetErkannt; checks.fragen_abgleich_beantwortet = abglVoll; checks.fragen_abgleich_teilweise = abglTeil;
// c) Offene Fragen, die die KI nicht mehr stellt: als "prüfen" markieren statt still zu löschen
fragenAkte.forEach(q => { if ((q.status === 'offen' || q.status === 'beim Kunden') && !gesehen.has(q.id) && q.teilweise_runde !== runde && q.erstellt_runde < runde) q.hinweis = 'in Treffen ' + runde + ' nicht mehr gestellt – prüfen, ob erledigt'; });
const offeneFragen = fragenAkte.filter(q => q.status === 'offen' || q.status === 'beim Kunden');
offeneFragen.forEach(q => { q.antwort_bis = frist ? datumMinus(frist, PUFFER_TAGE[q.prioritaet] || 10) : null; });
// d) Ampel bis zur Frist
const prio1Offen = offeneFragen.filter(q => q.prioritaet === 1).length;
const ampel = !frist ? { farbe: 'grau', text: 'Keine Abgabefrist eingetragen – Zieltermin festlegen' }
  : tageBisFrist < 0 ? { farbe: 'rot', text: 'Frist überschritten' }
  : (prio1Offen && tageBisFrist <= 21) ? { farbe: 'rot', text: prio1Offen + ' wichtige Informationen fehlen, nur noch ' + tageBisFrist + ' Tage' }
  : (offeneFragen.length && tageBisFrist <= 42) ? { farbe: 'gelb', text: offeneFragen.length + ' offene Punkte, ' + tageBisFrist + ' Tage bis zur Frist' }
  : { farbe: 'grün', text: tageBisFrist + ' Tage bis zur Frist' + (offeneFragen.length ? ', ' + offeneFragen.length + ' offene Punkte' : '') };
// e) Fortschritt und Änderungen seit dem letzten Treffen
const woerterAntrag = abschnitte.reduce((n, a) => n + String(a.antragstext || '').replace(/\[OFFEN[^\]]*\]/g, ' ').split(/\s+/).filter(Boolean).length, 0);
const kennzahlenRunde = { offene_stellen: checks.offen, woerter_antrag: woerterAntrag, zur_bestaetigung: checks.zur_bestaetigung, belege_ok: checks.belege - checks.belege_mit_befund,
  fragen_offen: offeneFragen.length, fragen_beantwortet: fragenAkte.filter(q => q.status === 'beantwortet').length, einreichungsreif };
const vorher = (akteAlt.runden || []).slice(-1)[0];
const aenderungen = vorher ? [
  ['Wörter im Antrag', vorher.kennzahlen.woerter_antrag, woerterAntrag], ['[OFFEN]-Stellen', vorher.kennzahlen.offene_stellen, checks.offen],
  ['Vorschläge zur Bestätigung', vorher.kennzahlen.zur_bestaetigung, checks.zur_bestaetigung], ['Offene Fragen an den Kunden', vorher.kennzahlen.fragen_offen, offeneFragen.length],
  ['Beantwortete Fragen (gesamt)', vorher.kennzahlen.fragen_beantwortet, kennzahlenRunde.fragen_beantwortet]].map(([was, a, b]) => ({ was, vorher: a, jetzt: b })) : [];
// f) Tagesordnung für das nächste Treffen
const nachAdressat = {}; offeneFragen.slice().sort((a, b) => a.prioritaet - b.prioritaet).forEach(q => { (nachAdressat[q.adressat] = nachAdressat[q.adressat] || []).push(q); });
const bestaetigenListe = abschnitte.flatMap(a => a.bestaetigen.map(t => ({ abschnitt: a.id, text: t })));
const tagesordnung = [
  'Stand des Antrags seit dem letzten Treffen: ' + (vorher ? aenderungen.map(x => x.was + ' ' + x.vorher + ' → ' + x.jetzt).join('; ') : 'erstes Treffen – Projekt und Ziele klären'),
  !steckbriefBestaetigt ? 'Projekt-Steckbrief mit dem Kunden durchgehen und bestätigen (Messlatte: genau dieses Projekt)' : null,
  bestaetigenListe.length ? 'Vorschläge im Antrag bestätigen oder korrigieren (' + bestaetigenListe.length + ', im Antrag türkis markiert)' : null,
  offeneFragen.length ? 'Offene Fragen klären: ' + Object.entries(nachAdressat).map(([a, qs]) => a + ' (' + qs.length + ')').join(', ') : null,
  leitfaden.fehlende_unterlagen.length ? 'Fehlende Unterlagen anfordern (' + leitfaden.fehlende_unterlagen.length + ')' : null,
  planung && !planung.fehler && (planung.zaehler.fehler || planung.zaehler.offen) ? 'Projektplanung und Kosten: ' + planung.zaehler.fehler + ' Fehler, ' + planung.zaehler.offen + ' offene Punkte besprechen' : null,
  checks.saetze_mit_kandidat_quelle ? 'Berater: im Antrag zitierte Literatur prüfen und freigeben (' + [...new Set(alle.filter(x => x.ok && x.quelle_dok === 'K').map(x => kandidatZu(x.zitat)).filter(Boolean).map(k => k.id))].join(', ') + ' – siehe Beraterblatt)' : null,
  'Nächste Schritte vereinbaren: wer liefert was bis wann' + (frist ? ' (Abgabefrist ' + frist + ')' : ' – Abgabefrist festlegen'),
].filter(Boolean);
// g) Aktualisierte Projektakte (Datei für das nächste Treffen)
const akteNeu = { ...akteAlt, fragen: fragenAkte, abgabefrist: frist, kandidaten: RE ? RE.kandidaten : (akteAlt.kandidaten || []),
  runden: (akteAlt.runden || []).concat([{ nr: runde, datum: PA.datum, neues_material: PA.neu_in_dieser_runde, kennzahlen: kennzahlenRunde, ampel: ampel.farbe }]),
  letzter_lauf: heuteIso };
const projektmanagement = { runde, datum: PA.datum, frist, tage_bis_frist: tageBisFrist, ampel, offene_fragen: offeneFragen, fragen_alle: fragenAkte, aenderungen, tagesordnung,
  verlauf: akteNeu.runden, neues_material: PA.neu_in_dieser_runde, akte_hinweis: PA.akte_fehler || '' };
const akteDateiname = 'Projektakte_' + String(akteNeu.projekt.firma || form.firma || 'Projekt').replace(/[^A-Za-z0-9ÄÖÜäöüß_-]+/g, '_') + '_Treffen' + runde + '.json';

// 7) Word: Antrag A–C (gereinigter Text) + Beraterblatt in D
const wRun = (t, opt = {}) => `<w:r>${opt.b || opt.i || opt.hl || opt.c ? '<w:rPr>' + (opt.b ? '<w:b/>' : '') + (opt.i ? '<w:i/>' : '') + (opt.c ? '<w:color w:val="' + opt.c + '"/>' : '') + (opt.hl ? '<w:highlight w:val="' + opt.hl + '"/>' : '') + '</w:rPr>' : ''}<w:t xml:space="preserve">${esc(t)}</w:t></w:r>`;
const wPara = (text, opt = {}) => `<w:p>${opt.style ? '<w:pPr><w:pStyle w:val="' + opt.style + '"/></w:pPr>' : ''}${String(text).split(/(\[OFFEN[^\]]*\])/).filter(Boolean).map(t => /^\[OFFEN/.test(t) ? wRun(t, { hl: 'yellow' }) : wRun(t, opt)).join('')}</w:p>`;
const wTabelle = rows => `<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/><w:tblBorders>${['top', 'left', 'bottom', 'right', 'insideH', 'insideV'].map(x => `<w:${x} w:val="single" w:sz="4" w:space="0" w:color="999999"/>`).join('')}</w:tblBorders></w:tblPr>` +
  rows.map((r, i) => `<w:tr>${i === 0 ? '<w:trPr><w:tblHeader/></w:trPr>' : ''}${r.map(c => `<w:tc><w:tcPr><w:tcW w:w="0" w:type="auto"/>${i === 0 ? '<w:shd w:val="clear" w:color="auto" w:fill="E6F4F1"/>' : ''}</w:tcPr>` + wPara(c, i === 0 ? { b: true } : {}).replace('<w:p>', '<w:p><w:pPr><w:spacing w:before="40" w:after="40" w:line="264" w:lineRule="auto"/><w:jc w:val="left"/></w:pPr>') + '</w:tc>').join('')}</w:tr>`).join('') + '</w:tbl>' + '<w:p><w:pPr><w:spacing w:after="0"/></w:pPr></w:p>';
// Listenzeilen ("- …" / "• …") als Aufzählung mit Spiegelstrich-Punkt (Absatzformat "Liste")
const LISTE_RE = /^\s*[-•]\s+/;
const LISTEN_KOPF = '<w:pPr><w:pStyle w:val="Liste"/></w:pPr><w:r><w:t xml:space="preserve">•</w:t></w:r><w:r><w:tab/></w:r>';
const fettKopf = (xml, x) => { const m = x.match(AP_KOPF); if (!m) return xml; const h = esc(m[1]), alt = '<w:r><w:t xml:space="preserve">' + h;
  const i = xml.indexOf(alt);  // Absatzanfang, ggf. nach einer Kommentarmarke
  return i >= 0 && !/<w:t[ >]/.test(xml.slice(0, i)) ? xml.replace(alt, '<w:r><w:rPr><w:b/><w:color w:val="134E4A"/></w:rPr><w:t xml:space="preserve">' + h + '</w:t></w:r><w:r><w:t xml:space="preserve">') : xml; };
const absatzXml = t => String(t || '').split(/\n+/).filter(x => x.trim()).map(x => LISTE_RE.test(x) ? wPara(x.replace(LISTE_RE, '')).replace('<w:p>', '<w:p>' + LISTEN_KOPF) : fettKopf(wPara(x), x)).join('') || wPara('[OFFEN: Inhalt fehlt – siehe Beraterblatt]');
// Quellenangaben im Text: [n] hinter jedem Satz mit externer Quelle + Quellenverzeichnis – vom Code aus den geprüften Quelldaten, nicht von der KI
const AKTE_KAND = ((PA.akte || {}).kandidaten || []);
const quelleMeta = z => kandidatZu(z) || AKTE_KAND.find(k => String(z || '').length > 10 && norm(k.titel + ' ' + (k.abstract || '') + ' ' + (k.zitat_geprueft || '') + ' ' + (k.auszug || '')).includes(norm(z).slice(0, 40))) || null;
// Umformulierte Quellensätze (z. B. durch den Lektor) behalten ihre Quelle: Original nicht mehr im Text → ähnlichsten Satz im Text als Quelle kennzeichnen
abschnitte.forEach(a => {
  const t = String(a.antragstext || '');
  // Nur erben, wenn jede Zahl des neuen Satzes auch im Beleg steht – sonst würde z. B. eine Kundenzahl mit einer Quelle belegt, die eine andere Zahl nennt.
  const zahlenGedeckt = (satz, zitat) => { const zz = new Set(zahlen(zitat).map(z => z.wert)); return zahlen(ohneOffen(satz)).every(z => zz.has(z.wert)); };
  const offenerNeuer = o => a.aussagen.find(y => y !== o && (y.herkunft === 'Erklärung' || y.herkunft === 'Ableitung') && !y.herkunft_automatisch && y.satz && t.includes(y.satz)
    && aehnlich(y.satz, o.satz) && zahlenGedeckt(y.satz, o.zitat));
  // Kundenangaben zuerst: ein umformulierter Kundensatz bleibt Kundenangabe (mit dem Zitat aus seinen Unterlagen)
  a.aussagen.filter(x => x.herkunft === 'Kundenangabe' && !x.gesperrt && x.satz && x.zitat && !t.includes(x.satz)).forEach(o => {
    const neu = offenerNeuer(o);
    if (neu) Object.assign(neu, { herkunft: 'Kundenangabe', art: 'Kundenangabe', zitat: o.zitat, quelle_dok: o.quelle_dok, quelle_name: o.quelle_name || dokName(o.quelle_dok),
      umformuliert_aus: o.satz, ok: true, hinweise: (neu.hinweise || []).filter(h => !/^Aussage über das Unternehmen ohne Beleg/.test(h)) });
  });
  a.aussagen.filter(x => x.herkunft === 'Quelle' && !x.gesperrt && x.satz && !t.includes(x.satz)).forEach(o => {
    const neu = offenerNeuer(o);
    if (neu) { neu.herkunft = 'Quelle'; neu.zitat = o.zitat; neu.quelle_dok = o.quelle_dok; neu.umformuliert_aus = o.satz; neu.ok = true;
      neu.hinweise = (neu.hinweise || []).concat('Umformulierter Quellensatz – bitte prüfen, ob er die Quelle noch richtig wiedergibt'); }
  });
});
const literatur = [];
abschnitte.forEach(a => a.aussagen.forEach(x => {
  if (x.herkunft !== 'Quelle' || x.gesperrt || !x.satz || !String(a.antragstext || '').includes(x.satz)) return;
  let k = quelleMeta(x.zitat);
  if (!k) { // vom Berater eingebrachte Quelle (Quellenregister, freier Text): Eintrag suchen, fehlende Literaturangabe sichtbar machen
    const r1 = (docs.find(d => d.id === 'R1') || {}).text || '';
    const LF = String.fromCharCode(10);
    const eintrag = r1.split(LF + LF).find(e => normQ(e).includes(normQ(x.zitat).slice(0, 40))) || '';
    if (!eintrag) return;
    const link = (eintrag.match(/https?:[^\s)]+/) || [''])[0];
    k = { quelle: 'Vom Berater eingebrachte Quelle', titel: eintrag.replace(/^\[Q\d+\]\s*/, '').split(LF)[0].slice(0, 140), link: link || 'R1:' + eintrag.slice(0, 40), jahr: '', status: 'freigegeben', ohne_angabe: !link };
    if (!link) x.hinweise = (x.hinweise || []).concat('Quelle ohne Literaturangabe – bitte Titel, Herausgeber, Jahr und Link im Quellenverzeichnis ergänzen');
  }
  let i = literatur.findIndex(l => l.link === k.link); if (i < 0) { literatur.push(k); i = literatur.length - 1; }
  x.quelle_nr = i + 1;
  const marke = ' [' + (i + 1) + ']';
  if (!a.antragstext.includes(x.satz + marke)) a.antragstext = a.antragstext.replace(x.satz, x.satz + marke);
}));
const quellenverzeichnis = literatur.map((k, i) => '[' + (i + 1) + '] ' + (k.ohne_angabe ? '[OFFEN: Literaturangabe – ' + k.titel + ']' : (k.quelle || '') + ' (' + (k.jahr || 'o. J.') + '): ' + k.titel + '. ' + k.link) + (k.status === 'freigegeben' ? '' : ' – Freigabe durch den Berater ausstehend') + (k.anfrage === 'Nachrecherche' ? ' – Nachrecherche zu: ' + String(k.zu_frage || '').slice(0, 140) : ''));
// Nachrecherche dieses Laufs: je Lücke, was gefunden und was davon im Antrag zitiert wurde (für Beraterbericht und App)
const nachrecherche = (() => {
  const luecken = (markt.recherche_bedarf || []).map(r => ({ luecke: r.frage, abschnitte: r.abschnitte || [] }))
    .concat((fach.fachdossier || []).filter(f => f.sicherheit === 'Literatur nötig').map(f => ({ luecke: f.thema + ': ' + f.erklaerung, abschnitte: f.abschnitte || [] })));
  const neu = (RE2 && RE2.nachrecherche_neu) || [];
  const zitiert = new Set(literatur.map(k => k.id));
  return { gelaufen: !!RE2, luecken: luecken.map(l => ({ ...l, gefunden: neu.filter(k => norm(k.zu_frage) && (norm(k.zu_frage) === norm(l.luecke) || aehnlich(k.zu_frage, l.luecke)))
    .map(k => ({ id: k.id, quelle: k.quelle, titel: k.titel, link: k.link, im_antrag: zitiert.has(k.id) })) })),
    neu: neu.map(k => ({ id: k.id, quelle: k.quelle, titel: k.titel, link: k.link, zu_frage: k.zu_frage, im_antrag: zitiert.has(k.id) })),
    verworfen: ((RE2 && RE2.web_ungeprueft) || []).filter(w => w.nachrecherche).map(w => ({ url: w.url, grund: w.grund, ...(w.abbildung ? { abbildung: true, titel: w.titel || '', institution: w.institution || '', gesucht: String(w.zu_frage || '').replace(/^abbildung[ :]*/i, '') } : {}) })) };
})();
checks.nachrecherche_neu = nachrecherche.neu.length; checks.nachrecherche_im_antrag = nachrecherche.neu.filter(k => k.im_antrag).length;
checks.nachrecherche_luecken_offen = nachrecherche.luecken.filter(l => !l.gefunden.length).length;
// Word-Kommentare am Rand: Beleg je Faktenaussage, Quelle mit Link, Vorschlag zur Bestätigung, Prüfhinweise
const kommentare = [];
const dokTitel = dokName;
const kommentarText = x => {
  const teile = [];
  if (x.herkunft === 'Kundenangabe' && x.zitat) teile.push('Beleg (' + dokTitel(x.quelle_dok) + (x.herkunft_automatisch ? ', vom Code zugeordnet' : '') + '): „' + String(x.zitat).slice(0, 220) + '“');
  if (x.herkunft === 'Quelle') { const k = kandidatZu(x.zitat);
    teile.push(k ? 'Quelle ' + k.id + ': ' + k.titel + (k.quelle ? ' – ' + k.quelle : '') + ' – ' + k.link + (k.anfrage === 'Nachrecherche' ? ' · gefunden in der Nachrecherche zu: „' + String(k.zu_frage || '').slice(0, 160) + '“' : '') + (k.status === 'freigegeben' ? '' : ' · Freigabe durch den Berater ausstehend') : 'Quelle (Quellenregister): „' + String(x.zitat).slice(0, 220) + '“'); }
  if (x.herkunft === 'Zur Bestätigung') teile.push('Vorschlag des Co-Piloten – bitte mit dem Kunden bestätigen oder korrigieren.');
  if (x.herkunft === 'Berater') teile.push('Vom Berater formuliert' + (typeof x.vom_berater === 'string' ? ' (' + x.vom_berater.replace('T', ' ') + ')' : '') + '.');
  if ((x.hinweise || []).length) teile.push('Bitte prüfen: ' + x.hinweise.join('; '));
  return teile.join(' ');
};
const wParaMark = (text, marks) => {
  const liste = LISTE_RE.test(text);
  let teile = [{ t: String(text).replace(LISTE_RE, ''), m: null }];
  (marks || []).forEach(mk0 => { const mk = { ...mk0, t: String(mk0.t).replace(LISTE_RE, '') }; teile = teile.flatMap(x => { if (x.m) return [x]; const i = x.t.indexOf(mk.t); return i < 0 ? [x] : [{ t: x.t.slice(0, i), m: null }, { t: mk.t, m: mk }, { t: x.t.slice(i + mk.t.length), m: null }].filter(y => y.t); }); });
  const normal = t => String(t).split(/(\[OFFEN[^\]]*\])/).filter(Boolean).map(u => /^\[OFFEN/.test(u) ? wRun(u, { hl: 'yellow' }) : wRun(u)).join('');
  return '<w:p>' + (liste ? LISTEN_KOPF : '') + teile.map(x => {
    if (!x.m) return normal(x.t);
    const lauf = x.m.hl ? wRun(x.t, { hl: x.m.hl }) : normal(x.t);
    if (!x.m.k) return lauf;
    const id = kommentare.length; kommentare.push({ id, text: x.m.k });
    return '<w:commentRangeStart w:id="' + id + '"/>' + lauf + '<w:commentRangeEnd w:id="' + id + '"/><w:r><w:commentReference w:id="' + id + '"/></w:r>';
  }).join('') + '</w:p>';
};
const absatzMarkiert = a => {
  const marks = a.aussagen.filter(x => !x.gesperrt).flatMap(x => (x.praezisierungen || []).length
    ? x.praezisierungen.map(p => ({ t: p, hl: 'cyan', k: 'Präzisierung der KI – mit dem Kunden abstimmen. ' + kommentarText(x) }))
    : [{ t: x.satz, hl: x.herkunft === 'Zur Bestätigung' ? 'cyan' : null, k: kommentarText(x) }]).filter(m => m.t && (m.k || m.hl));
  // Arbeitspaket-Titel am Absatzanfang fett (nur wenn der Absatz mit normalem Text beginnt – Markierungen bleiben unberührt)
  return String(a.antragstext || '').split(/\n+/).filter(x => x.trim()).map(x => fettKopf(wParaMark(x, marks), x)).join('') || wPara('[OFFEN: Inhalt fehlt – siehe Beraterbericht]');
};
const blocks = {};
// Abbildungen (vom Berater übernommen: Kundenbilder für Teil A, geprüfte Marktgrafiken für Teil B) – je Abschnitt nach dem Text, mit Unterschrift und Quelle
const ABBILDUNGEN = (() => { try { const b = form.abbildungen; return (b ? (typeof b === 'string' ? JSON.parse(b) : b) : []).filter(x => x && x.b64 && x.abschnitt); } catch (e) { return []; } })();
const bildDateien = [];
const bildXml = x => {
  const nr = bildDateien.length + 1, ext = /png/i.test(x.mime) ? 'png' : (/gif/i.test(x.mime) ? 'gif' : 'jpeg'), rid = 'rIdImg' + nr;
  bildDateien.push({ name: 'word/media/abbildung' + nr + '.' + ext, rid, b64: x.b64, ext });
  const bp = Number(x.breite_px) || 800, hp = Number(x.hoehe_px) || 600;
  let b = Math.min(5760000, bp * 9525), h = Math.round(b * hp / bp);           // höchstens 16 cm breit …
  if (h > 6480000) { b = Math.round(b * 6480000 / h); h = 6480000; }           // … und 18 cm hoch
  const id = 1000 + nr;
  return '<w:p><w:pPr><w:keepNext/><w:spacing w:before="160" w:after="60"/><w:jc w:val="center"/></w:pPr><w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0">'
    + '<wp:extent cx="' + b + '" cy="' + h + '"/><wp:docPr id="' + id + '" name="Abbildung ' + nr + '"/>'
    + '<a:graphic xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture">'
    + '<pic:pic xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:nvPicPr><pic:cNvPr id="' + id + '" name="abbildung' + nr + '.' + ext + '"/><pic:cNvPicPr/></pic:nvPicPr>'
    + '<pic:blipFill><a:blip r:embed="' + rid + '"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
    + '<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="' + b + '" cy="' + h + '"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic>'
    + '</a:graphicData></a:graphic></wp:inline></w:drawing></w:r></w:p>'
    + '<w:p><w:pPr><w:spacing w:after="240"/><w:jc w:val="center"/></w:pPr>' + wRun('Abbildung ' + nr + ': ' + (x.titel || '') + (x.quelle ? ' (Quelle: ' + x.quelle + ')' : ''), { i: true, c: '52606D' }) + '</w:p>';
};
abschnitte.forEach(a => { blocks[a.platzhalter] = absatzMarkiert(a) + (a.id === 'C' ? '' : ABBILDUNGEN.filter(x => x.abschnitt === a.id).map(bildXml).join('')); });
// Teil C: Text, dann Abbildungen (z. B. Arbeitsplan-Grafik aus der Projektplanung), dann die Tabellen
const cBilder = ABBILDUNGEN.filter(x => x.abschnitt === 'C' && x.id !== 'personal').map(bildXml).join('');
const personalBild = ABBILDUNGEN.filter(x => x.id === 'personal').map(bildXml).join('');  // gehört in den Unterabschnitt Personalplanung
const planungOk = planung && !planung.fehler;
blocks.arbeitsplan = planungOk
  ? absatzXml((abschnitte.find(a => a.id === 'C') || {}).antragstext) + cBilder + Planung.wordAntrag(planung, { personalBild })
  : absatzXml((abschnitte.find(a => a.id === 'C') || {}).antragstext) + cBilder +
  wPara('Personalaufwand (Personenmonate aus den Unterlagen abgelesen, Summe vom Code gerechnet)', { b: true }) +
  wTabelle([['Person / Rolle', 'Personenmonate', 'Quelle'], ...personal.map(z => [z.rolle, z.personenmonate === null ? '[OFFEN]' : String(z.personenmonate).replace('.', ',') + ' PM', z.quelle_dok + (z.ok ? '' : ' ⚠')]),
    ['Summe', pm.toLocaleString('de-DE') + ' PM' + (lz ? ' ≈ ' + kalkulation.vollzeitaequivalent.toLocaleString('de-DE') + ' Vollzeitkräfte über ' + lz + ' Monate' : ''), 'Code']]) +
  (auftraege.length ? wPara('Aufträge an Dritte', { b: true }) + wTabelle([['Auftragnehmer', 'Betrag', 'Quelle'], ...auftraege.map(z => [z.auftragnehmer, z.betrag_eur === null ? '[OFFEN]' : eur(z.betrag_eur), z.quelle_dok + (z.ok ? '' : ' ⚠')]),
    ['Summe', eur(auftragSumme) + (hatKosten && kalkulation.anteil_auftraege !== null ? ' (' + kalkulation.anteil_auftraege + ' % der geplanten Kosten von ' + eur(k) + ')' : ''), 'Code']]) : '') +
  wPara(hatKosten ? ('Geplante Gesamtkosten (Angabe): ' + eur(k)) : '[OFFEN: Gesamtkosten – aus PM × Personalkosten + Aufträge ableiten; Orientierung zuwendungsfähig bis 690.000 €.]') +
  (kostenSchaetzung ? wPara('Kostenschätzung (nur Beraterblatt, Ø-Satz × PM + Aufträge): ' + eur(kostenSchaetzung) + (foerdersummeSchaetzung ? ' · Fördersumme-Orientierung ca. ' + eur(foerdersummeSchaetzung) : ''), { i: true, c: '555555' }) : wPara(kalkulation.vorschlag_hinweis, { i: true, c: '555555' })) +
  wPara('[OFFEN: Personenmonate je Arbeitspaket – nicht belegt; Vorschlag nur auf dem Beraterblatt.]');

if (quellenverzeichnis.length) blocks.arbeitsplan += wPara('Quellenverzeichnis', { style: 'Heading2' }) + quellenverzeichnis.map(t => wPara(t.replace(/ – Nachrecherche zu: .*$/, '').replace(/ – Freigabe durch den Berater ausstehend$/, ''))).join('');
// Beraterbericht (eigene Word-Datei): oben das Wichtige fürs nächste Treffen, Details im Anhang
const beraterXml =
  wPara('Beraterbericht – intern, nicht mit einreichen', { style: 'Heading1' }) +
  wPara('Status: ' + status, { b: true, c: einreichungsreif ? '0F766E' : 'B42318' }) +
  wPara('Projektstand – Treffen ' + runde + ' (' + PA.datum + ')', { style: 'Heading2' }) +
  wPara((ampel.farbe === 'rot' ? '🔴 ' : ampel.farbe === 'gelb' ? '🟡 ' : ampel.farbe === 'grün' ? '🟢 ' : '⚪ ') + ampel.text + (frist ? ' · Abgabefrist ' + frist : ''), { b: true }) +
  (PA.akte_fehler ? wPara('⚠ ' + PA.akte_fehler, { c: 'B42318' }) : '') +
  wPara('Neu in diesem Treffen: ' + (PA.neu_in_dieser_runde.join(', ') || 'kein neues Material')) +
  (abschnitte.some(a => a.vom_berater) ? wPara('Selbst bearbeitet (vom Berater verantwortet, nicht automatisch belegprüfbar): ' + abschnitte.filter(a => a.vom_berater).map(a => a.id + ' (' + (a.vom_berater.art || 'Berater') + (a.vom_berater.am ? ', ' + String(a.vom_berater.am).replace('T', ' ') : '') + ')').join('; '), { i: true }) : '') +
  (aenderungen.length ? wTabelle([['Seit dem letzten Treffen', 'vorher', 'jetzt']].concat(aenderungen.map(x => [x.was, String(x.vorher), String(x.jetzt)]))) : '') +
  wPara('Was wir noch vom Kunden brauchen (Engpass)', { style: 'Heading3' }) +
  (offeneFragen.length ? wTabelle([['Nr.', 'Frage', 'An', 'Prio', 'Status', 'Antwort bis']].concat(offeneFragen.slice().sort((a, b) => a.prioritaet - b.prioritaet).map(q =>
    [q.id, q.frage + (q.hinweis ? ' (' + q.hinweis + ')' : ''), String(q.adressat).replace('Kunde: ', ''), String(q.prioritaet), q.status + (q.angefragt_runde ? ' seit Treffen ' + q.angefragt_runde : ''), q.antwort_bis || '–']))) : wPara('Keine offenen Fragen.')) +
  wPara('Tagesordnung für das nächste Treffen', { style: 'Heading3' }) +
  tagesordnung.map((t, i) => wPara((i + 1) + '. ' + t)).join('') +
  (akteNeu.runden.length > 1 ? wPara('Verlauf', { style: 'Heading3' }) + wTabelle([['Treffen', 'Datum', 'Wörter', '[OFFEN]', 'zur Bestätigung', 'offene Fragen', 'Ampel']].concat(akteNeu.runden.map(r =>
    [String(r.nr), r.datum, String(r.kennzahlen.woerter_antrag), String(r.kennzahlen.offene_stellen), String(r.kennzahlen.zur_bestaetigung), String(r.kennzahlen.fragen_offen), r.ampel]))) : '') +
  wPara('Projektakte für das nächste Treffen: ' + akteDateiname + ' (im Ergebnis zum Herunterladen; beim nächsten Lauf hochladen)', { i: true, c: '555555' }) +
  wPara('Bitte prüfen – Hinweise zu Sätzen im Antrag (Satz steht im Antrag, als Kommentar markiert)', { style: 'Heading2' }) +
  (abschnitte.flatMap(a => a.aussagen.filter(x => !x.gesperrt && (x.hinweise || []).length).map(x => wPara('☐ ' + a.id + ': „' + String(x.satz).split(/\s+/).slice(0, 10).join(' ') + ' …“ – ' + [...new Set(x.hinweise.map(h => h.split(' – ')[0]))].join('; '), { sz: 19 }))).join('') || wPara('Keine.')) +
  wPara('Vom Kunden zu bestätigen (im Antrag türkis markiert)', { style: 'Heading2' }) +
  (abschnitte.flatMap(a => a.bestaetigen.map(t => wPara('☐ ' + a.id + ': ' + t))).join('') || wPara('Keine.')) +
  wPara('Quellen zur Freigabe – im Antrag zitiert', { style: 'Heading2' }) +
  ((() => { const zit = [...new Set(alle.filter(x => x.ok && x.herkunft === 'Quelle' && x.quelle_dok === 'K').map(x => kandidatZu(x.zitat)).filter(Boolean))];
    return zit.length ? wPara('Freigeben im nächsten Lauf: Nummern ins Feld „Literatur-Kandidaten freigeben“ eintragen (z. B. ' + zit.map(k => k.id).join(', ') + ').', { i: true, c: '555555' }) + zit.map(k => wPara('☐ ' + k.id + ' ' + k.titel + (k.quelle ? ' – ' + k.quelle : '') + ' – ' + k.link, { sz: 19 })).join('')
      : wPara('Keine abgerufenen Quellen im Antrag zitiert. ' + ((RE && RE.kandidaten || []).length) + ' Kandidaten stehen im Anhang.'); })()) +
  (ueberarbeitungVerworfen.length ? wPara('Hinweis: In ' + ueberarbeitungVerworfen.join(', ') + ' hat der Überarbeiter zu stark gekürzt – die Fassung des Experten wurde verwendet.', { i: true, c: '8A5A00' }) : '') +
  wPara('Einschätzung: Förderfähigkeit und Gutachter-Sicht', { style: 'Heading2' }) +
    wPara('Gesamteinschätzung: ' + ff.einschaetzung + ' – ' + ff.begruendung, { b: true }) +
  wTabelle([['Kriterium', 'Status', 'Begründung', 'Fundstelle'], ...(ff.kriterien || []).map(x => [x.kriterium, x.status, x.begruendung, x.fundstelle])]) +
  wPara('Reviewer-Bewertung', { style: 'Heading2' }) +
  wTabelle([['Kriterium', 'Bewertung', 'Begründung'], ...bewertung.map(x => [x.kriterium, x.note, x.begruendung])]) +
  wPara('Einwände', { style: 'Heading2' }) +
  (einwaende.slice(0, 5).map(e => wPara(`${e.abschnitt_id} · ${e.kategorie}: ${e.einwand}`) + wPara('→ ' + (e.verbesserung || '–'), { c: '0F766E' })).join('') || wPara('Keine.')) +
  wPara('Fehlende Unterlagen', { style: 'Heading2' }) +
  (leitfaden.fehlende_unterlagen.map(u => wPara('☐ ' + u)).join('') || wPara('Alle Pflichtunterlagen liegen vor.')) +
  (planung ? Planung.wordBerater(planung, { pm_notizen: pm > 0 ? pm : null }) : '') +
  wPara('Fachliche Freigabe', { style: 'Heading2' }) +
  wPara('Geprüft und freigegeben durch (Berater): ______________________   Datum: __________') +
  wPara('Entwurf mit KI-Unterstützung. Antragsteller haftet für alle Angaben (§ 264 StGB). Recherchequellen: knowledge/program/research_sources.md. Datenschutz: privacy_trust.md.', { i: true, c: '555555' }) +
  wPara('Anhang – Details für die Projektarbeit', { style: 'Heading1' }) +
  wPara('Recherche – gefundene und geprüfte Quellen (Websuche)', { style: 'Heading2' }) +
  (RE && (RE.kandidaten || []).length ? wPara('Existiert nachweislich (Titel, Jahr, Link aus der Datenbank). Freigabe im nächsten Lauf: Nummern ins Feld „Literatur-Kandidaten freigeben“ (z. B. K1, K4). Genutzte, nicht freigegebene Kandidaten verhindern die Einreichungsreife.', { i: true, c: '555555' }) +
    wTabelle([['Nr.', 'Titel / Herausgeber', 'Art', 'Link', 'Status', 'im Antrag zitiert']].concat(RE.kandidaten.map(k => [k.id, k.titel + (k.quelle ? ' – ' + k.quelle : '') + (k.jahr ? ' (' + k.jahr + ')' : ''), (k.kategorie || (k.typ === 'Web' ? 'Webquelle' : 'Fachartikel')) + ', Zitat geprüft', k.link, k.status,
      alle.some(x => x.ok && x.herkunft === 'Quelle' && (x.quelle_dok === 'K' || x.quelle_dok === 'R1') && String(x.zitat).length > 10 && norm((k.abstract || '') + ' ' + (k.zitat_geprueft || '') + ' ' + k.titel).includes(norm(x.zitat).slice(0, 40))) ? 'ja' : '–']))) +
    ((RE.fehler || []).length ? wPara('Abruf-Fehler: ' + RE.fehler.join('; '), { c: 'B42318' }) : '') +
    ((RE.web_ungeprueft || []).length ? wPara('Webfundstellen, die der Code nicht bestätigen konnte – NICHT im Antrag, bitte selbst prüfen:', { b: true }) + RE.web_ungeprueft.map(w => wPara('☐ ' + (w.titel || w.url) + ' – ' + w.url + ' (' + w.grund + ')') + wPara('„' + w.zitat + '“', { i: true, c: '555555' })).join('') : '')
    : wPara('Keine Literatur abgerufen.')) +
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
  wPara('Projekt-Steckbrief – ' + (steckbriefBestaetigt ? 'vom Berater bestätigt' : 'noch NICHT bestätigt (in der App bestätigen)'), { style: 'Heading2' }) +
  (steckbrief.length ? wTabelle([['Art', 'Inhalt', 'Beleg']].concat(steckbrief.map(p => [p.art, p.inhalt, dokName(p.quelle_dok) + ': „' + p.zitat + '“' + (p.ok ? '' : ' ⚠ Zitat nicht gefunden')]))) : wPara('Kein Steckbrief.')) +
  wPara('☐ Steckbrief entspricht dem Vorhaben des Kunden (Berater)') +
  wPara('Strategy – Argumentplan', { style: 'Heading2' }) +
  ((strategy.plan || []).map(p => wPara(`${p.abschnitt_id} [${p.beleg_status}] ${p.behauptung} (${p.kriterium}) – fehlt: ${p.wenn_fehlt}`)).join('') || wPara('Kein Plan.')) +
  wPara('Spannungen / Warnsignale', { style: 'Heading2' }) +
  (spannungen.map(s => wPara(`${s.abschnitt_id}: ${s.aussage}`) + wPara('Warum: ' + s.warum_foerderung, { i: true, c: '555555' }) + (s.hypothese_blatt ? wPara('Hypothese (nur Blatt): ' + s.hypothese_blatt, { c: '1d4ed8' }) : '')).join('')
    || kernBefunde.map(x => wPara('⚠ ' + x.label + ' – „' + x.notiz + '“')).join('')
    || wPara('Keine markierten Spannungen.')) +
  (nachrecherche.gelaufen ? wPara('Nachrecherche in diesem Lauf (Lücken aus dem Entwurf, gezielt im Internet gesucht, Zitate vom Code auf der Seite geprüft)', { style: 'Heading2' }) +
    (nachrecherche.luecken.length ? nachrecherche.luecken.map(l => wPara('• ' + l.luecke + ' (' + l.abschnitte.join(', ') + ')', { b: true }) +
      (l.gefunden.length ? l.gefunden.map(g => wPara('   ✓ ' + g.id + ' ' + (g.quelle || '') + ': ' + g.titel + ' – ' + g.link + (g.im_antrag ? ' · im Antrag zitiert' : ' · nicht verwendet'))).join('')
        : wPara('   – nichts Belastbares gefunden, Lücke bleibt offen', { i: true, c: '555555' }))).join('') : wPara('Keine Lücken gemeldet.')) +
    (nachrecherche.verworfen.length ? wPara('Verworfen (' + nachrecherche.verworfen.length + '): ' + nachrecherche.verworfen.map(v => v.url + ' – ' + v.grund).join('; '), { i: true, c: '555555' }) : '') : '') +
  wPara('Entscheidung Berater', { style: 'Heading2' }) +
  (menschlichPruefen.map(m => wPara('☐ ' + m)).join('') || wPara('Keine.')) +
  wPara('Rechnungen (Code rechnet; im Antrag nur mit belegten Werten oder begründeten, im Text benannten Annahmen)', { style: 'Heading2' }) +
  (rechnungen.length ? wTabelle([['Nr.', 'Was', 'Formel und Werte', 'Ergebnis']].concat(rechnungen.map(r => [r.id + ' (' + r.abschnitt_id + ')', r.beschreibung,
    r.formel + ' | ' + r.variablen.map(v => v.name + ' = ' + (v.wert === null || v.wert === undefined ? '?' : v.wert) + ' ' + (v.einheit || '') + ' [' + v.herkunft + (v.belegt ? ' ✓' : '') + (v.annahme ? ': ' + v.begruendung : '') + ']').join('; ') + (r.annahmen && r.annahmen.length && r.im_text && r.platziert && !r.annahme_gekennzeichnet ? ' ⚠ Annahme im Antragstext nicht als solche benannt' : ''),
    (r.ergebnis_text || '–') + (r.im_text ? ' (im Antrag)' : ' (nur Blatt' + (r.fehlend.length ? ' – fehlt: ' + r.fehlend.join(', ') : '') + ')')]))) : wPara('Keine Rechnungen.')) +
  wPara('Offene Annahmen – nicht im Antrag, gebündelt zur Klärung', { style: 'Heading2' }) +
  (annahmenAlle.map(n => wPara(n.abschnitt_id + ': ' + n.annahme) + wPara('→ Rückfrage: ' + n.rueckfrage, { i: true, c: '555555' })).join('') || wPara('Keine.')) +
  wPara('Fachdossier – Themen, für die Fachliteratur nötig ist (Gate B / Recherche)', { style: 'Heading2' }) +
  ((fach.fachdossier || []).filter(f => f.sicherheit !== 'gesichertes Grundlagenwissen').map(f => wPara('☐ ' + f.thema + ' [' + f.sicherheit + '] – ' + f.erklaerung) + wPara('Suchbegriffe: ' + f.suchbegriffe + ' · ' + (f.abschnitte || []).join(', '), { i: true, c: '555555' })).join('') || wPara('Keine.')) +
  wPara('Suchplan', { style: 'Heading2' }) +
  ((research.suchplan || []).map(r => wPara(`${r.quelle_vorschlag}: ${r.anfrage} → ${(r.abschnitte || []).join(', ')}`)).join('') || wPara('Kein Suchplan.')) +
  wPara('Research – Stand der Technik (ungeprüft)', { style: 'Heading2' }) +
  ((research.vergleich_stand_technik || []).map(r => wPara(`${r.abschnitt}: ${r.name_oder_ansatz} | ${r.parameter}: ${r.grenze_oder_wert} | ${r.quelle_url_oder_hinweis} [${r.status}]`)).join('') || wPara('Keine Zeilen.')) +
  wPara('Research – Markt/Bedarf (ungeprüft)', { style: 'Heading2' }) +
  ((research.markt_bedarf || []).map(r => wPara(`${(r.abschnitte || []).join(',')}: ${r.hinweis} ← ${r.quelle_hinweis} [${r.status}]`)).join('') || wPara('Keine Zeilen.')) +
  wPara('Recherche (öffentlich, ungeprüft – nicht den Kunden fragen)', { style: 'Heading2' }) +
  (leitfaden.recherche.map(f => wPara(`${f.id || 'R'}: ${f.frage} · ${(f.abschnitte || []).join(', ')}`)).join('')
    || leitfaden.luecken_recherche.map(l => wPara(`${l.abschnitt_id}: ${l.was_fehlt}`)).join('')
    || wPara('Keine Recherchelücken markiert. Quellenkatalog: research_sources.md')) +
  wPara('Aus dem Antrag entfernte / gesperrte Sätze', { style: 'Heading2' }) +
  (abschnitte.flatMap(a => a.entfernt.map(s => wPara(`${a.id}: ${s}`, { c: 'B42318' }))).join('') || wPara('Keine.')) +
  wPara('Vorschläge der KI (nicht im Antrag)', { style: 'Heading2' }) +
  (abschnitte.flatMap(a => a.vorschlaege.map(v => wPara(`${a.id}: ${v.text}`))).join('') || wPara('Keine.')) +
  wPara('Editor-Änderungen', { style: 'Heading2' }) +
  ((editor.aenderungen || []).map(c => wPara(`${c.abschnitt_id}: ${c.was}`)).join('') || wPara('Keine.')) +
  wPara('Code-Prüfung', { style: 'Heading2' }) +
  hinweise.map(h => wPara(h)).join('') +
  wPara(`Belege: ${checks.belege - checks.belege_mit_befund}/${checks.belege} ok · gesperrt: ${checks.saetze_gesperrt} · Zahlen ohne Beleg: ${checks.zahlen_ohne_beleg}`) +
  abschnitte.flatMap(a => a.aussagen.filter(x => !x.ok).map(x => wPara(`⚠ ${a.id}: ${x.befunde.join(' · ')} – „${x.satz}“`, { c: 'B42318' }))).join('');
blocks.offene_fragen = wPara('Der Beraterbericht (Projektstand, Fragen an den Kunden, Prüfhinweise, Quellen zur Freigabe) liegt als eigene Datei bei. Belege und Hinweise stehen als Kommentare am Rand dieses Antrags.', { i: true, c: '555555' });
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
    const nb = utf8(name), data = typeof content === 'string' ? utf8(content) : content, crc = crc32(data);  // Bilder kommen als Byte-Array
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
const akteB64 = base64(utf8(JSON.stringify(akteNeu, null, 1)));
const CT_BASIS = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/word/settings.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.settings+xml"/><Override PartName="/word/footer1.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml"/></Types>';
const RELS_BASIS = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>';
const DOCRELS_BASIS = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/><Relationship Id="rIdSet" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" Target="settings.xml"/><Relationship Id="rIdFtr" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer" Target="footer1.xml"/></Relationships>';
// Silbentrennung (Blocksatz) und Fußzeile mit Seitenzahl
const SETTINGS_XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:settings xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:autoHyphenation/><w:consecutiveHyphenLimit w:val="2"/><w:hyphenationZone w:val="357"/><w:defaultTabStop w:val="709"/><w:characterSpacingControl w:val="doNotCompress"/></w:settings>';
const feld = f => '<w:r><w:fldChar w:fldCharType="begin"/></w:r><w:r><w:instrText xml:space="preserve"> ' + f + ' </w:instrText></w:r><w:r><w:fldChar w:fldCharType="separate"/></w:r><w:r><w:t>1</w:t></w:r><w:r><w:fldChar w:fldCharType="end"/></w:r>';
const footerXml = titel => '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:ftr xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><w:p><w:pPr><w:pStyle w:val="Fusszeile"/></w:pPr><w:r><w:t xml:space="preserve">' + esc(titel) + ' · Seite </w:t></w:r>' + feld('PAGE') + '<w:r><w:t xml:space="preserve"> von </w:t></w:r>' + feld('NUMPAGES') + '</w:p></w:ftr>';
const mitFusszeile = xml => xml.replace(/<w:sectPr([^>]*)>/, '<w:sectPr$1><w:footerReference w:type="default" r:id="rIdFtr"/>').replace(/w:footer="\d+"/, 'w:footer="567"');
const kommentareXml = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:comments xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">'
  + kommentare.map(k => '<w:comment w:id="' + k.id + '" w:author="ZIM-Co-Pilot" w:initials="CP" w:date="' + new Date().toISOString().slice(0, 19) + 'Z"><w:p><w:r><w:t xml:space="preserve">' + esc(k.text) + '</w:t></w:r></w:p></w:comment>').join('') + '</w:comments>';
const docxB64 = base64(zip([
  ['[Content_Types].xml', CT_BASIS.replace('</Types>', '<Default Extension="png" ContentType="image/png"/><Default Extension="jpeg" ContentType="image/jpeg"/><Default Extension="gif" ContentType="image/gif"/>'
    + '<Override PartName="/word/comments.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.comments+xml"/></Types>')],
  ['_rels/.rels', RELS_BASIS],
  ['word/_rels/document.xml.rels', DOCRELS_BASIS.replace('</Relationships>', '<Relationship Id="rIdKom" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="comments.xml"/>'
    + bildDateien.map(b => '<Relationship Id="' + b.rid + '" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="' + b.name.replace('word/', '') + '"/>').join('') + '</Relationships>')],
  ['word/document.xml', mitFusszeile(docXml)],
  ['word/styles.xml', KB.docx.styles],
  ['word/settings.xml', SETTINGS_XML],
  ['word/footer1.xml', footerXml(String(form.firma || '') + ' – ZIM-Antrag (Entwurf)')],
  ['word/comments.xml', kommentareXml],
  ...bildDateien.map(b => [b.name, Array.from(Buffer.from(b.b64, 'base64'))]),
]));
const DOCX_RUMPF = (() => { const d = KB.docx.document; const b = d.indexOf('<w:body>') + 8; const sp = d.lastIndexOf('<w:sectPr'); return { kopf: d.slice(0, b), ende: d.slice(sp) }; })();
const berichtXml = DOCX_RUMPF.kopf + wPara(String(form.firma || '') + ' – ZIM-Antrag – Treffen ' + runde + ' (' + PA.datum + ')', { style: 'Title' }) + beraterXml + DOCX_RUMPF.ende;
const berichtB64 = base64(zip([
  ['[Content_Types].xml', CT_BASIS],
  ['_rels/.rels', RELS_BASIS],
  ['word/_rels/document.xml.rels', DOCRELS_BASIS],
  ['word/document.xml', mitFusszeile(berichtXml.replace('<w:pStyle w:val="Heading1"/>', '<w:pStyle w:val="Heading1"/><w:pageBreakBefore w:val="0"/>'))],
  ['word/styles.xml', KB.docx.styles],
  ['word/settings.xml', SETTINGS_XML],
  ['word/footer1.xml', footerXml(String(form.firma || '') + ' – Beraterbericht (intern)')],
]));
const berichtDateiname = 'Beraterbericht_' + String(form.firma || 'Projekt').replace(/[^A-Za-z0-9ÄÖÜäöüß_-]+/g, '_') + '_Treffen' + runde + '.docx';
const dateiname = 'ZIM_Antragsentwurf_' + String(kopf.akronym !== '[OFFEN]' ? kopf.akronym : form.firma || 'Entwurf').replace(/[^A-Za-z0-9ÄÖÜäöüß_-]+/g, '_') + '.docx';
const MIME = 'application/vnd.openxmlformats-officedocument.wordprocessingml.document';

// 8) HTML: Antrag + Beraterblatt getrennt
function markiert(a) {
  let t = a.antragstext || a.text || ''; const m = [];
  const setze = (s, html) => { if (!s) return; const i = t.indexOf(s); if (i < 0) return; m.push(html); t = t.slice(0, i) + '\u0001' + (m.length - 1) + '\u0002' + t.slice(i + s.length); };
  a.aussagen.filter(x => !x.gesperrt).forEach(x => setze(x.satz, `<span style="border-bottom:2px solid ${x.ok ? '#8fd0c6' : '#e5484d'}${x.herkunft === 'Zur Bestätigung' ? ';background:#d7f5f5' : ''}" title="${esc(x.herkunft)}${x.zitat ? ' – ' + esc(dokName(x.quelle_dok)) + ': „' + esc(x.zitat) + '“' : ''}">${esc(x.satz)}</span>`));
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
<p><a download="${esc(dateiname)}" href="data:${MIME};base64,${docxB64}" style="display:inline-block;background:#0f766e;color:#fff;padding:9px 16px;border-radius:8px;text-decoration:none;font-weight:600">⬇ Word herunterladen (${esc(dateiname)})</a> <a download="${esc(berichtDateiname)}" href="data:${MIME};base64,${berichtB64}" style="display:inline-block;background:#1d4ed8;color:#fff;padding:9px 16px;border-radius:8px;text-decoration:none;font-weight:600">⬇ Beraterbericht (${esc(berichtDateiname)})</a></p>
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
<div style="border:2px solid ${ampel.farbe === 'rot' ? '#b42318' : ampel.farbe === 'gelb' ? '#b45309' : ampel.farbe === 'grün' ? '#0f766e' : '#999'};border-radius:8px;padding:10px 14px;margin:8px 0;background:#fff">
<b>Projektstand – Treffen ${runde} (${esc(PA.datum)})</b> · ${esc(ampel.text)}${frist ? ' · Abgabefrist ' + esc(frist) : ''}${PA.akte_fehler ? '<br><span style="color:#b42318">⚠ ' + esc(PA.akte_fehler) + '</span>' : ''}
<br>Neu: ${esc(PA.neu_in_dieser_runde.join(', ') || '–')}${aenderungen.length ? '<br>' + aenderungen.map(x => esc(x.was) + ': ' + x.vorher + ' → <b>' + x.jetzt + '</b>').join(' · ') : ''}
<div style="margin-top:6px"><b>Was wir noch brauchen:</b>${offeneFragen.slice().sort((a, b) => a.prioritaet - b.prioritaet).map(q => `<div style="margin-left:10px">☐ ${esc(q.id)} [${esc(String(q.adressat).replace('Kunde: ', ''))}, Prio ${q.prioritaet}${q.antwort_bis ? ', bis ' + esc(q.antwort_bis) : ''}] ${esc(q.frage)} <span style="color:#777">${esc(q.status)}</span></div>`).join('') || ' keine'}</div>
<div style="margin-top:6px"><b>Tagesordnung nächstes Treffen:</b><ol style="margin:2px 0">${tagesordnung.map(t => `<li>${esc(t)}</li>`).join('')}</ol></div>
<a download="${esc(akteDateiname)}" href="data:application/json;base64,${akteB64}" style="display:inline-block;background:#1d4ed8;color:#fff;padding:7px 14px;border-radius:8px;text-decoration:none;font-weight:600">⬇ Projektakte für das nächste Treffen</a></div>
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
<h3>Kundenfragen (max. 12)</h3>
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
${planung ? Planung.kurzHtml(planung) : ''}<h3>Projekt-Steckbrief (Gate A)</h3>${steckbrief.map(p => `<div>${p.ok ? '✓' : '⚠'} <b>${esc(p.art)}:</b> ${esc(p.inhalt)} <span style="color:#777">(${esc(p.quelle_dok)})</span></div>`).join('') || '<p>–</p>'}<h3>Vom Kunden zu bestätigen</h3>${abschnitte.flatMap(a => a.bestaetigen.map(t => `<div>☐ ${esc(a.id)}: ${esc(t)}</div>`)).join('') || '<p>Keine.</p>'}<h3>Marktanalyse – Rechnungen</h3>${rechnungen.map(r => `<div>${esc(r.id)} (${esc(r.abschnitt_id)}): ${esc(r.beschreibung)} = <b>${esc(r.ergebnis_text || '–')}</b> ${r.im_text ? '✓ im Antrag' : '· nur Blatt' + (r.fehlend.length ? ' – fehlt: ' + esc(r.fehlend.join(', ')) : '')}<br><span style="color:#555;font-size:13px">${esc(r.formel)}</span></div>`).join('') || '<p>Keine.</p>'}<h3>Recherche – abgerufene Quellen (Freigabe: K-Nummern im nächsten Lauf)</h3>${RE && (RE.kandidaten || []).length ? RE.kandidaten.map(k => `<div style="font-size:13.5px">${esc(k.id)} · ${k.typ === 'Web' ? '🌐 ' : '📄 '}${esc(k.titel)} ${esc(k.quelle ? '– ' + k.quelle : '')} (${esc(k.jahr || '–')}) · <a href="${esc(k.link)}" style="color:#1d4ed8">${esc(k.link)}</a> <i>[${esc(k.status)}]</i></div>`).join('') : '<p>Keine.</p>'}${RE && (RE.web_ungeprueft || []).length ? '<h3>Webfundstellen – nicht bestätigt, bitte selbst prüfen</h3>' + RE.web_ungeprueft.map(w => `<div style="font-size:13.5px">☐ <a href="${esc(w.url)}">${esc(w.titel || w.url)}</a> – ${esc(w.grund)}</div>`).join('') : ''}<h3>Fachdossier – Literatur nötig</h3>${(fach.fachdossier || []).filter(f => f.sicherheit !== 'gesichertes Grundlagenwissen').map(f => `<div>☐ ${esc(f.thema)} [${esc(f.sicherheit)}] – ${esc(f.erklaerung)}<br><span style="color:#555;font-size:13px">Suchbegriffe: ${esc(f.suchbegriffe)}</span></div>`).join('') || '<p>Keine.</p>'}<h3>Offene Annahmen</h3>${annahmenAlle.map(n => `<div>${esc(n.abschnitt_id)}: ${esc(n.annahme)}<br><span style="color:#555">→ ${esc(n.rueckfrage)}</span></div>`).join('') || '<p>Keine.</p>'}<p style="font-size:12px;color:#666;margin-top:16px">KI schreibt Klasse-1-Sätze, Code sperrt Befunde und rechnet, der Berater entscheidet. Datenschutz: privacy_trust.md. Keine automatische Nachricht an den Kunden, keine Einreichung.</p></div>`;

return [{
  json: { status, einreichungsreif, quellenverzeichnis, nachrecherche, steckbrief, steckbrief_bestaetigt: steckbriefBestaetigt, foerderfaehigkeit: ff, bewertung, menschlich_pruefen: menschlichPruefen, editor_aenderungen: editor.aenderungen || [],
          spannungen, luecken, research, strategy, expert_gates: expertGates, kopf, checks, hinweise, checkliste, kalkulation, kostenvorschlaege: (fach.kostenvorschlaege || []).filter(x => x && x.bezeichnung), arbeitsplan_vorschlag: AP_VORSCHLAG.plan, arbeitsplan_abgleich: AP_VORSCHLAG.abgleich, arbeitsplan_kunde: AP_VORSCHLAG.kunde, planung, projektmanagement, projektakte: akteNeu, leitfaden, abschnitte, einwaende, fragen, dokumente: docs, rest_platzhalter: restPlatzhalter, dateiname, html },
  binary: { antrag: { data: docxB64, mimeType: MIME, fileName: dateiname, fileExtension: 'docx' }, projektakte: { data: akteB64, mimeType: 'application/json', fileName: akteDateiname, fileExtension: 'json' }, beraterbericht: { data: berichtB64, mimeType: MIME, fileName: berichtDateiname, fileExtension: 'docx' } },
}];
