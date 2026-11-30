// Deterministische Prüfung der KI-Ausgabe – KEINE KI.
// Dieselbe Datei läuft im n8n-Code-Knoten (eingebettet durch build_workflow.py)
// und im Evaluationsskript (langsmith/run_checks.js). So misst die Evaluation genau das, was der Workflow tut.

const PROFILFELDER = [
  ['firma', 'Firma'], ['standort', 'Standort'], ['beschaeftigte', 'Beschäftigte'],
  ['projekttitel', 'Projekttitel'], ['antragsdatum', 'Geplantes Antragsdatum'],
  ['projektstart', 'Geplanter Projektstart'], ['laufzeit_monate', 'Laufzeit (Monate)'],
  ['kosten_eur', 'Geplante Projektkosten (EUR)'], ['ausgangslage', 'Ausgangslage'],
  ['ziel', 'Projektziel'], ['stand_der_technik', 'Stand der Technik'],
  ['loesungsweg', 'Lösungsweg'], ['risiken', 'Technische Risiken'],
  ['arbeitsplan', 'Arbeitsplan'], ['personal_kosten', 'Personal und Kosten'],
  ['finanzierung', 'Finanzierung Eigenanteil'], ['markt', 'Markt und Wettbewerb'],
  ['notizen', 'Notizen aus dem Gespräch'],
];

// Profil -> Text für die KI (identisch in n8n und Evaluation).
function profilAlsText(p) {
  return PROFILFELDER.map(([k, label]) => {
    const v = p[k] === undefined || p[k] === null ? '' : String(p[k]).trim();
    return label + ': ' + (v === '' ? '(keine Angabe)' : v);
  }).join('\n');
}

function norm(s) {
  return String(s || '')
    .toLowerCase()
    .replace(/[„“”"«»‚‘’']/g, '')
    .replace(/[–—]/g, '-')
    .replace(/\s+/g, ' ')
    .trim();
}

// Zahlen extrahieren und vereinheitlichen: "1.200" -> 1200, "1,1" -> 1.1, "04" -> 4.
// Ziffern direkt hinter Buchstaben (MS1, A12, CO2) zählen nicht als Zahl.
function zahlen(text) {
  const out = [];
  const re = /(?<![\p{L}\d.,])\d+(?:[.,]\d+)*/gu;
  for (const m of String(text || '').matchAll(re)) {
    let t = m[0];
    if (/^\d{1,3}(\.\d{3})+$/.test(t)) t = t.replace(/\./g, '');
    t = t.replace(/\.(?=\d{3}(\D|$))/g, '');
    t = t.replace(',', '.');
    const n = parseFloat(t);
    if (!Number.isNaN(n)) out.push({ roh: m[0], wert: n });
  }
  return out;
}

function pruefe(profil, ki, anforderungen) {
  const ids = anforderungen.map(a => a.id);
  // Verglichen wird mit dem Text, den die KI tatsächlich bekommt (inkl. Feldnamen).
  const profilText = norm(profilAlsText(profil) + ' \n ' + Object.values(profil).join(' \n '));
  const profilZahlen = new Set(zahlen(Object.values(profil).join(' \n ')).map(z => z.wert));

  // 1) Vollständigkeit der Matrix
  const liste = Array.isArray(ki.anforderungen) ? ki.anforderungen : [];
  const proId = {};
  for (const a of liste) if (ids.includes(a.id) && !proId[a.id]) proId[a.id] = a;
  const fehlendeIds = ids.filter(id => !proId[id]);

  // 2) Belege: steht das Zitat wörtlich im Steckbrief?
  const matrix = ids.map(id => {
    const a = proId[id] || { id, status: 'fehlt', beleg: '', begruendung: 'Von der KI nicht bewertet.', rueckfrage: '' };
    const zitat = norm(a.beleg).replace(/^\.+|\.+$/g, '').trim();
    const belegOk = zitat === '' ? null : profilText.includes(zitat);
    const titel = (anforderungen.find(x => x.id === id) || {}).titel || id;
    return { ...a, titel, beleg_ok: belegOk };
  });
  const belegeUngueltig = matrix.filter(a => a.beleg_ok === false).map(a => a.id);
  const erfuelltOhneBeleg = matrix.filter(a => a.status === 'erfuellt' && !a.beleg).map(a => a.id);

  // 3) Erfundene Zahlen in den Entwürfen (Text in [OFFEN: …] wird ignoriert)
  const erfundeneZahlen = [];
  for (const e of (ki.entwuerfe || [])) {
    const ohneOffen = String(e.text || '').replace(/\[OFFEN[^\]]*\]/gi, ' ');
    for (const z of zahlen(ohneOffen)) {
      if (!profilZahlen.has(z.wert)) erfundeneZahlen.push({ abschnitt: e.abschnitt, zahl: z.roh });
    }
  }

  // 4) Harte Regeln aus der Richtlinie, direkt aus den Profilfeldern
  const kosten = Number(profil.kosten_eur);
  const ma = Number(profil.beschaeftigte);
  const regeln = [
    { id: 'K1', titel: 'Kosten ≤ 690.000 € (Nr. 5.4.1)', ok: profil.kosten_eur === '' || profil.kosten_eur == null ? null : kosten <= 690000 },
    { id: 'K2', titel: 'Weniger als 500 Beschäftigte (Nr. 3.1.1)', ok: profil.beschaeftigte === '' || profil.beschaeftigte == null ? null : ma < 500 },
    { id: 'K3', titel: 'Projektstart nach Antragsdatum (Nr. 4.5.2 b)', ok: profil.projektstart && profil.antragsdatum ? String(profil.projektstart) > String(profil.antragsdatum) : null },
  ];

  // 5) Abdeckung
  const n = ids.length;
  const erfuellt = matrix.filter(a => a.status === 'erfuellt').length;
  const teilweise = matrix.filter(a => a.status === 'teilweise').length;
  const abdeckung = Math.round(((erfuellt + 0.5 * teilweise) / n) * 100);

  const ergebnis = {
    abdeckung_prozent: abdeckung,
    anzahl_erfuellt: erfuellt, anzahl_teilweise: teilweise, anzahl_fehlt: n - erfuellt - teilweise,
    rueckfragen: matrix.filter(a => a.status !== 'erfuellt' && a.rueckfrage).map(a => a.id + ': ' + a.rueckfrage),
    fehlende_ids: fehlendeIds, belege_ungueltig: belegeUngueltig, erfuellt_ohne_beleg: erfuelltOhneBeleg,
    erfundene_zahlen: erfundeneZahlen, regeln, matrix, entwuerfe: ki.entwuerfe || [],
  };
  ergebnis.bericht_html = berichtHtml(profil, ergebnis);
  return ergebnis;
}

function esc(s) {
  return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

function berichtHtml(profil, r) {
  const sym = { erfuellt: '✅ erfüllt', teilweise: '🟡 teilweise', fehlt: '❌ fehlt' };
  const regel = ok => (ok === true ? '✅' : ok === false ? '❌ VERSTOSS' : '❔ keine Angabe');
  const zeilen = r.matrix.map(a =>
    `<tr><td>${a.id}</td><td>${esc(a.titel)}</td><td>${sym[a.status] || esc(a.status)}</td>` +
    `<td>${esc(a.beleg)}${a.beleg_ok === false ? ' <b>⚠ nicht im Steckbrief</b>' : ''}</td><td>${esc(a.rueckfrage)}</td></tr>`).join('');
  const entw = r.entwuerfe.map(e => `<h3>${esc(e.abschnitt)}</h3><p>${esc(e.text)}</p>`).join('');
  const erf = r.erfundene_zahlen.length
    ? '<p><b>⚠ Zahlen ohne Beleg im Steckbrief:</b> ' + r.erfundene_zahlen.map(z => esc(z.zahl) + ' (' + esc(z.abschnitt) + ')').join(', ') + '</p>'
    : '<p>✅ Keine Zahl in den Entwürfen ohne Beleg im Steckbrief.</p>';
  return `<h2>ZIM-Lückencheck: ${esc(profil.projekttitel)} – ${esc(profil.firma)}</h2>` +
    `<p><b>Abdeckung ${r.abdeckung_prozent} %</b> · ${r.anzahl_erfuellt} erfüllt · ${r.anzahl_teilweise} teilweise · ${r.anzahl_fehlt} fehlt · ${r.rueckfragen.length} Rückfragen</p>` +
    `<h3>Harte Regeln (Code, ohne KI)</h3><ul>${r.regeln.map(k => `<li>${regel(k.ok)} ${esc(k.titel)}</li>`).join('')}</ul>` +
    erf +
    `<h3>Anforderungsmatrix</h3><table border="1" cellpadding="4" style="border-collapse:collapse;font-size:13px"><tr><th>ID</th><th>Anforderung</th><th>Status</th><th>Beleg (Zitat)</th><th>Rückfrage an den Kunden</th></tr>${zeilen}</table>` +
    `<h3>Entwürfe (nur aus Fakten des Steckbriefs, Lücken = [OFFEN])</h3>${entw}` +
    `<p style="font-size:12px">Entwurf zur Prüfung durch den Antragschreiber. Der Antragsteller haftet für alle Angaben (§ 264 StGB). Erstellt mit KI-Unterstützung.</p>`;
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = { PROFILFELDER, profilAlsText, pruefe, zahlen, norm };
}
