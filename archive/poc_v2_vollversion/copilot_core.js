// ZIM-Antrags-Co-Pilot – gemeinsamer Kern (KEINE KI in diesem File).
// Baut die Anfragen der vier KI-Rollen und prüft deren Ausgaben deterministisch.
// Läuft identisch in den n8n-Code-Knoten (eingebettet durch build_workflow.py)
// und im Python-Runner (über copilot_cli.js). KB = Wissensbasis + Prompts + Modell.

function makeCopilot(KB) {
  const SECTION_IDS = KB.gliederung.abschnitte.map(a => a.id);

  // ---------- Hilfsfunktionen ----------
  function norm(s) {
    return String(s || '').toLowerCase()
      .replace(/[„“”"«»‚‘’']/g, '').replace(/[–—]/g, '-').replace(/\s+/g, ' ').trim();
  }
  function zahlen(text) {
    const out = [];
    const re = /(?<![\p{L}\d.,])\d+(?:[.,]\d+)*/gu;
    // Datumsangaben vereinheitlichen (2027-04-01 und 01.04.2027 -> 20270401), damit sie vergleichbar sind
    const t0 = String(text || '')
      .replace(/\b(\d{4})-(\d{2})-(\d{2})\b/g, '$1$2$3')
      .replace(/\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b/g, (m, d, mo, y) => y + mo.padStart(2, '0') + d.padStart(2, '0'));
    for (const m of t0.matchAll(re)) {
      let t = m[0];
      if (/^\d{1,3}(\.\d{3})+$/.test(t)) t = t.replace(/\./g, '');
      t = t.replace(',', '.');
      const n = parseFloat(t);
      if (!Number.isNaN(n)) out.push({ roh: m[0], wert: n });
    }
    return out;
  }
  const ohneOffen = t => String(t || '').replace(/\[OFFEN[^\]]*\]/gi, ' ');

  // ---------- Projektwissen: Eingabe -> Dokumente mit IDs ----------
  function dokumente(input) {
    const docs = [];
    const s = input.stammdaten || {};
    docs.push({ id: 'M', titel: 'Stammdaten', text: Object.entries(s).map(([k, v]) => k + ': ' + v).join('\n') });
    if (input.notizen) docs.push({ id: 'N1', titel: 'Gesprächsnotizen Erstgespräch', text: String(input.notizen) });
    (input.unterlagen || []).forEach((u, i) => { if (u && u.text) docs.push({ id: 'U' + (i + 1), titel: u.titel || ('Unterlage ' + (i + 1)), text: String(u.text) }); });
    (input.antworten || []).forEach((a, i) => { if (a && a.text) docs.push({ id: 'A' + (i + 1), titel: 'Bestätigte Antwort' + (a.frage ? ': ' + a.frage : ''), text: String(a.text) }); });
    return docs;
  }
  const dokText = docs => docs.map(d => `### Dokument ${d.id} – ${d.titel}\n${d.text}`).join('\n\n');

  // ---------- Förderwissen als Prompt-Text ----------
  const gliederungText = KB.gliederung.abschnitte.map(a =>
    `${a.id}. ${a.titel}\n   Leitfragen: ${a.leitfragen.join(' | ')}${a.hinweis ? '\n   Hinweis: ' + a.hinweis : ''}`).join('\n');
  const regelnText = KB.regeln.regeln.map(r => `[${r.id}] Nr. ${r.nr} (${r.typ}, ${r.thema}): "${r.text}"${r.pruefhinweis ? ' – Prüfhinweis: ' + r.pruefhinweis : ''}`).join('\n');
  const REGEL_IDS = KB.regeln.regeln.map(r => r.id).concat(['keine']);

  function sys(name) {
    return KB.prompts[name].replace('{{GLIEDERUNG}}', gliederungText).replace(/\{\{REGELN\}\}/g, regelnText);
  }
  function request(name, user, schemaName, schema) {
    return {
      model: KB.model, reasoning_effort: KB.reasoning,
      messages: [{ role: 'system', content: sys(name) }, { role: 'user', content: user }],
      response_format: { type: 'json_schema', json_schema: { name: schemaName, strict: true, schema } },
    };
  }

  // ---------- JSON-Schemas ----------
  const S = (props, req) => ({ type: 'object', additionalProperties: false, required: req || Object.keys(props), properties: props });
  const str = { type: 'string' };
  const AUSSAGE = S({
    satz: str, quelle_dok: str, zitat: str,
    art: { type: 'string', enum: ['Stammdaten', 'Kundenangabe', 'eigene Vorarbeit', 'Einschätzung des Kunden', 'bestätigte Antwort'] },
    rechnung: S({ ausdruck: str, ergebnis: str }),
  });
  const SCHEMA_RED = S({ abschnitte: { type: 'array', items: S({
    id: { type: 'string', enum: SECTION_IDS }, text: str,
    aussagen: { type: 'array', items: AUSSAGE },
    offene_punkte: { type: 'array', items: str },
    vorschlaege: { type: 'array', items: S({ text: str, begruendung: str }) },
  }) } });
  const SCHEMA_PRUEF = S({ einwaende: { type: 'array', items: S({
    abschnitt_id: { type: 'string', enum: SECTION_IDS }, textstelle: str,
    kategorie: { type: 'string', enum: ['Beleg trägt Aussage nicht', 'unbelegter Schluss', 'Förderanforderung nicht erfüllt', 'Widerspruch', 'Warnsignal Förderfähigkeit', 'fehlende Information'] },
    einwand: str, was_fehlt: str, regel_id: { type: 'string', enum: REGEL_IDS },
    schwere: { type: 'string', enum: ['hoch', 'mittel', 'niedrig'] },
  }) } });
  const SCHEMA_FRAGEN = S({ fragen: { type: 'array', items: S({
    id: str, frage: str,
    adressat: { type: 'string', enum: ['Kunde: Entwicklung/Technik', 'Kunde: Geschäftsführung', 'Recherche', 'Entscheidung Berater'] },
    prioritaet: { type: 'integer', enum: [1, 2, 3] },
    betrifft_abschnitte: { type: 'array', items: { type: 'string', enum: SECTION_IDS } },
    einwand_nr: { type: 'array', items: { type: 'integer' } },
    warum: str,
  }) } });
  const SCHEMA_UEB = S({
    aenderungen: { type: 'array', items: S({
      abschnitt_id: { type: 'string', enum: SECTION_IDS }, vorher: str, nachher: str, begruendung: str,
      aussagen: { type: 'array', items: AUSSAGE },
    }) },
    weiterhin_offen: { type: 'array', items: str },
    beantwortet: { type: 'array', items: str },
  });

  // ---------- deterministische Prüfung von Aussagen ----------
  function pruefeAussage(a, docs, kontextText) {
    const doc = docs.find(d => d.id === a.quelle_dok);
    const befunde = [];
    if (!doc) befunde.push('Quelle ' + a.quelle_dok + ' existiert nicht');
    else if (!norm(doc.text).includes(norm(a.zitat).replace(/^\.+|\.+$/g, ''))) befunde.push('Zitat steht nicht wörtlich in ' + a.quelle_dok);
    if (kontextText !== undefined && !norm(kontextText).includes(norm(a.satz))) befunde.push('Satz steht nicht im Text');
    const zitatZ = new Set(zahlen(a.zitat).map(z => z.wert));
    const r = a.rechnung || {};
    // Ein Rechenweg liegt nur vor, wenn mindestens ein Rechenzeichen zwischen zwei Zahlen steht; sonst ignorieren.
    if (r.ausdruck && /\d\s*[+\-*/]\s*[\d(]/.test(r.ausdruck)) {
      if (!/^[\d\s.,+\-*/()]+$/.test(r.ausdruck)) befunde.push('Rechenweg enthält unzulässige Zeichen');
      else {
        let ist = null;
        try { ist = Function('return (' + r.ausdruck.replace(/(\d),(\d)/g, '$1.$2') + ')')(); } catch (e) { befunde.push('Rechenweg nicht auswertbar'); }
        const soll = parseFloat(String(r.ergebnis).replace(/\./g, '').replace(',', '.'));
        if (ist !== null && Math.abs(ist - soll) > 1e-6 * Math.max(1, Math.abs(soll))) befunde.push(`Rechnung falsch: ${r.ausdruck} = ${ist}, nicht ${r.ergebnis}`);
        const alleDocZ = new Set(zahlen(docs.map(d => d.text).join(' ')).map(z => z.wert));
        for (const z of zahlen(r.ausdruck)) if (!alleDocZ.has(z.wert)) befunde.push('Rechen-Eingabe ' + z.roh + ' ist nicht belegt');
        zitatZ.add(ist);
      }
    }
    for (const z of zahlen(a.satz)) if (!zitatZ.has(z.wert)) befunde.push('Zahl ' + z.roh + ' steht nicht im Zitat');
    return { ...a, ok: befunde.length === 0, befunde };
  }

  function pruefeAbschnittText(text, aussagen) {
    // Jede Zahl im Text (außerhalb [OFFEN]) muss in einer geprüften Aussage mit tragendem Zitat vorkommen.
    const belegt = new Set();
    for (const a of aussagen) if (a.ok) zahlen(a.satz).forEach(z => belegt.add(z.wert));
    return zahlen(ohneOffen(text)).filter(z => !belegt.has(z.wert)).map(z => z.roh);
  }

  // ---------- harte Prüfhinweise aus Stammdaten (Code, keine KI) ----------
  function pruefhinweise(s) {
    const h = [];
    const k = Number(s.geplante_kosten_eur);
    if (s.geplante_kosten_eur === undefined || s.geplante_kosten_eur === '') h.push({ id: 'K1', stufe: 'offen', text: 'Geplante Kosten fehlen.', regel: 'RL-5.4.1' });
    else if (k > 690000) h.push({ id: 'K1', stufe: 'hinweis', text: `Geplante Kosten ${k.toLocaleString('de-DE')} € liegen über der Obergrenze der zuwendungsfähigen Kosten (690.000 €, Nr. 5.4.1). Das macht das Projekt NICHT unzulässig – gefördert werden höchstens 690.000 €. Klären: Welcher Anteil ist zuwendungsfähig, wie wird der Rest finanziert?`, regel: 'RL-5.4.1' });
    else h.push({ id: 'K1', stufe: 'ok', text: `Geplante Kosten ${k.toLocaleString('de-DE')} € innerhalb der zuwendungsfähigen Obergrenze von 690.000 € (Nr. 5.4.1).`, regel: 'RL-5.4.1' });
    const b = Number(s.beschaeftigte);
    if (s.beschaeftigte === undefined || s.beschaeftigte === '') h.push({ id: 'K2', stufe: 'offen', text: 'Beschäftigtenzahl fehlt.', regel: 'RL-3.1.1' });
    else if (b >= 500) h.push({ id: 'K2', stufe: 'warnung', text: `${b} Beschäftigte: Für ein Einzelprojekt (Nr. 2.1.1) sind nur Unternehmen mit weniger als 500 Beschäftigten inkl. verbundener/Partnerunternehmen antragsberechtigt (Nr. 3.1.1 a/b). Mit dem Berater klären.`, regel: 'RL-3.1.1' });
    else h.push({ id: 'K2', stufe: 'ok', text: `${b} Beschäftigte – unter 500 (Nr. 3.1.1); verbundene/Partnerunternehmen mitzählen.`, regel: 'RL-3.1.1' });
    if (s.projektstart && s.antragsdatum) {
      if (String(s.projektstart) <= String(s.antragsdatum)) h.push({ id: 'K3', stufe: 'warnung', text: `Projektstart ${s.projektstart} liegt nicht nach dem Antragsdatum ${s.antragsdatum}. Vorzeitiger Beginn schließt die Förderung aus (Nr. 4.5.2 b).`, regel: 'RL-4.5.2b' });
      else h.push({ id: 'K3', stufe: 'ok', text: `Projektstart ${s.projektstart} nach geplantem Antragsdatum ${s.antragsdatum} (Nr. 4.5.2 b).`, regel: 'RL-4.5.2b' });
    } else h.push({ id: 'K3', stufe: 'offen', text: 'Antragsdatum oder Projektstart fehlt.', regel: 'RL-4.5.2b' });
    return h;
  }

  // ================= RUNDE 1 =================
  // Schritt 1: Eingabe -> Auftrag an den Redakteur
  function schritt1(input) {
    const docs = dokumente(input);
    const user = 'PROJEKTWISSEN (einzige Quelle für Tatsachen):\n\n' + dokText(docs);
    return { state: { input, docs }, request: request('redakteur', user, 'redakteur_entwurf', SCHEMA_RED) };
  }

  // Schritt 2: Antwort Redakteur -> Belegprüfung -> Auftrag an den Prüfer
  function schritt2(state, resp) {
    const roh = JSON.parse(resp.choices[0].message.content);
    const proId = {}; for (const a of roh.abschnitte || []) if (!proId[a.id]) proId[a.id] = a;
    const abschnitte = KB.gliederung.abschnitte.map(g => {
      const a = proId[g.id] || { id: g.id, text: '[OFFEN: Abschnitt wurde nicht erstellt]', aussagen: [], offene_punkte: ['Abschnitt fehlt im Entwurf'], vorschlaege: [] };
      const aussagen = (a.aussagen || []).map(x => pruefeAussage(x, state.docs, a.text));
      return { id: g.id, titel: g.titel, text: a.text, aussagen, offene_punkte: a.offene_punkte || [], vorschlaege: a.vorschlaege || [],
               zahlen_ohne_beleg: pruefeAbschnittText(a.text, aussagen), manuell_bearbeitet: false };
    });
    const entwurfText = abschnitte.map(a => `## ${a.id}. ${a.titel}\n${a.text}\n\nBELEGE:\n` +
      (a.aussagen.length ? a.aussagen.map(x => `- "${x.satz}" ← ${x.quelle_dok}: "${x.zitat}" (${x.art})`).join('\n') : '- keine')).join('\n\n');
    const user = 'PROJEKTWISSEN:\n\n' + dokText(state.docs) + '\n\n=====\nENTWURF DES REDAKTEURS:\n\n' + entwurfText;
    const usage = { redakteur: resp.usage || null };
    return { state: { ...state, abschnitte, usage }, request: request('pruefer', user, 'pruefer_einwaende', SCHEMA_PRUEF) };
  }

  // Schritt 3: Antwort Prüfer -> Fundstellen prüfen -> Auftrag Rückfragen-Agent
  function schritt3(state, resp) {
    const roh = JSON.parse(resp.choices[0].message.content);
    const einwaende = (roh.einwaende || []).map((e, i) => {
      const ab = state.abschnitte.find(a => a.id === e.abschnitt_id);
      return { nr: i + 1, ...e, fundstelle_ok: !!ab && norm(ab.text).includes(norm(e.textstelle)) };
    });
    const offen = state.abschnitte.flatMap(a => a.offene_punkte.map(p => `Abschnitt ${a.id} (${a.titel}): ${p}`));
    const user = 'EINWÄNDE DES FACHLICHEN PRÜFERS:\n' + einwaende.map(e => `#${e.nr} [Abschnitt ${e.abschnitt_id}, ${e.kategorie}, ${e.schwere}] Textstelle: "${e.textstelle}" – Einwand: ${e.einwand} – Was fehlt: ${e.was_fehlt}`).join('\n') +
      '\n\nOFFENE PUNKTE DES REDAKTEURS:\n' + offen.map(o => '- ' + o).join('\n') +
      '\n\nENTWURF (zur Orientierung – qualitativ beschriebene Vorarbeiten erkennen):\n' + state.abschnitte.map(a => `## ${a.id}. ${a.titel}\n${a.text}`).join('\n\n');
    return { state: { ...state, einwaende, usage: { ...state.usage, pruefer: resp.usage || null } }, request: request('rueckfragen', user, 'rueckfragen', SCHEMA_FRAGEN) };
  }

  // Schritt 4: Antwort Rückfragen-Agent -> fertiger Antragsentwurf
  function schritt4(state, resp) {
    const roh = JSON.parse(resp.choices[0].message.content);
    const fragen = (roh.fragen || []).slice().sort((a, b) => a.prioritaet - b.prioritaet).map((f, i) => ({ ...f, id: 'F' + (i + 1) }));
    const alle = state.abschnitte.flatMap(a => a.aussagen);
    const checks = {
      abschnitte_vollstaendig: state.abschnitte.filter(a => !/Abschnitt wurde nicht erstellt/.test(a.text)).length + '/' + state.abschnitte.length,
      aussagen_gesamt: alle.length,
      aussagen_mit_befund: alle.filter(a => !a.ok).length,
      zahlen_ohne_beleg: state.abschnitte.reduce((n, a) => n + a.zahlen_ohne_beleg.length, 0),
      einwaende: state.einwaende.length,
      einwaende_fundstelle_nicht_gefunden: state.einwaende.filter(e => !e.fundstelle_ok).length,
      offene_platzhalter: state.abschnitte.reduce((n, a) => n + (a.text.match(/\[OFFEN/gi) || []).length, 0),
    };
    return {
      version: 'zim-copilot-poc-v2', erstellt: new Date().toISOString(),
      gliederung: { id: KB.gliederung.id, version: KB.gliederung.version, status: KB.gliederung.status },
      quellen: KB.quellen.quellen.map(q => ({ id: q.id, titel: q.titel, version: q.version, status: q.status })),
      regeln: KB.regeln.regeln.map(r => ({ id: r.id, nr: r.nr, typ: r.typ, thema: r.thema, text: r.text })),
      dokumente: state.docs, stammdaten: state.input.stammdaten || {},
      pruefhinweise: pruefhinweise(state.input.stammdaten || {}),
      abschnitte: state.abschnitte, einwaende: state.einwaende, fragen, checks,
      usage: { ...state.usage, rueckfragen: resp.usage || null },
    };
  }

  // ================= RUNDE 2: Überarbeiter =================
  // input: { entwurf: <Ergebnis Runde 1 mit evtl. manuell geänderten Texten>, antwort: {frage_id, frage, text} }
  function ueberarbeiten1(input) {
    const e = input.entwurf;
    const vorhandeneA = e.dokumente.filter(d => /^A\d+$/.test(d.id)).length;
    const neu = { id: 'A' + (vorhandeneA + 1), titel: 'Bestätigte Antwort' + (input.antwort.frage ? ': ' + input.antwort.frage : ''), text: String(input.antwort.text) };
    const docs = e.dokumente.concat([neu]);
    const user = 'PROJEKTWISSEN (inkl. NEUER bestätigter Antwort ' + neu.id + '):\n\n' + dokText(docs) +
      '\n\n=====\nBEANTWORTETE FRAGE: ' + (input.antwort.frage_id || '') + ' ' + (input.antwort.frage || '') +
      '\n\nOFFENE FRAGEN:\n' + (e.fragen || []).map(f => `${f.id}: ${f.frage}`).join('\n') +
      '\n\n=====\nAKTUELLER ENTWURF:\n\n' + e.abschnitte.map(a => `## ${a.id}. ${a.titel} (manuell_bearbeitet = ${!!a.manuell_bearbeitet})\n${a.text}`).join('\n\n');
    return { state: { entwurf: e, docs, neu, antwort: input.antwort }, request: request('ueberarbeiter', user, 'ueberarbeitung', SCHEMA_UEB) };
  }

  function ueberarbeiten2(state, resp) {
    const roh = JSON.parse(resp.choices[0].message.content);
    const aenderungen = (roh.aenderungen || []).map((c, i) => {
      const ab = state.entwurf.abschnitte.find(a => a.id === c.abschnitt_id);
      const vorherOk = !!ab && (c.vorher === '' || ab.text.includes(c.vorher));
      const aussagen = (c.aussagen || []).map(x => pruefeAussage(x, state.docs, c.nachher));
      // Zahlen im neuen Text: belegt durch geprüfte Aussagen oder bereits im alten Text vorhanden
      const belegt = new Set(); aussagen.filter(a => a.ok).forEach(a => zahlen(a.satz).forEach(z => belegt.add(z.wert)));
      zahlen(ohneOffen(c.vorher)).forEach(z => belegt.add(z.wert));
      const zahlenOhneBeleg = zahlen(ohneOffen(c.nachher)).filter(z => !belegt.has(z.wert)).map(z => z.roh);
      return { nr: i + 1, ...c, abschnitt_titel: ab ? ab.titel : '?', manuell_bearbeitet: !!(ab && ab.manuell_bearbeitet),
               vorher_gefunden: vorherOk, aussagen, zahlen_ohne_beleg: zahlenOhneBeleg,
               pruefung_ok: vorherOk && zahlenOhneBeleg.length === 0 && aussagen.every(a => a.ok) };
    });
    return { neues_dokument: state.neu, beantwortete_frage: state.antwort.frage_id || null, aenderungen,
             weiterhin_offen: roh.weiterhin_offen || [], beantwortet: roh.beantwortet || [], usage: resp.usage || null };
  }

  return { schritt1, schritt2, schritt3, schritt4, ueberarbeiten1, ueberarbeiten2, pruefhinweise, zahlen, norm, dokumente };
}

if (typeof module !== 'undefined' && module.exports) module.exports = { makeCopilot };
