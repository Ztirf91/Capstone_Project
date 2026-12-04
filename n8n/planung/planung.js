// ZIM-Planungsmodul: Arbeitspakete, Personal, Kosten, Förderung, Prüfungen – DETERMINISTISCH, keine KI.
// Regeln kommen ausschließlich aus knowledge/program/zim_foerderregeln.json (versioniert, mit Fundstellen).
// Läuft lokal (node, require) und eingebettet im n8n-Code-Knoten (build_workflow.py fügt die Datei ein).
// Grundsätze: nichts erfinden, nichts erhöhen. Fehlende Werte bleiben offen; Spielraum ist Information, kein Budgetziel.
// Hinweis für den Build: keine doppelten Backslashes in dieser Datei verwenden.
const Planung = (function () {
  const STATUS_OK = ['bestätigt', 'Schätzung Kunde'];
  const r0 = x => Math.round(x);
  const r2 = x => Math.round(x * 100) / 100;
  const eur = n => (n == null || isNaN(n)) ? '–' : Math.round(n).toLocaleString('de-DE') + ' €';
  const pct = x => (x == null || isNaN(x)) ? '–' : Math.round(x * 1000) / 10 + ' %';
  const esc = s => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const num = v => (v === null || v === undefined || v === '' || isNaN(Number(v))) ? null : Number(v);
  const normBez = s => String(s || '').toLowerCase().replace(/[^a-z0-9äöüß]+/g, ' ').trim();
  const datum = s => { if (!s) return null; const m = String(s).match(/^(\d{4})-(\d{2})-(\d{2})/); return m ? { y: +m[1], m: +m[2], d: +m[3], iso: m[0] } : null; };
  const vergleich = (a, b) => (a.y - b.y) || (a.m - b.m) || (a.d - b.d);
  const MON = ['Jan', 'Feb', 'Mär', 'Apr', 'Mai', 'Jun', 'Jul', 'Aug', 'Sep', 'Okt', 'Nov', 'Dez'];

  function regelwerkWaehlen(regeln, antragsdatum) {
    const d = datum(antragsdatum);
    if (!d) return { rw: regeln.regelwerke.find(r => r.id === 'RL2025'), sicher: false };
    const rw = regeln.regelwerke.find(r => {
      const ab = datum(r.anwendbar.antrag_ab), bis = datum(r.anwendbar.antrag_bis);
      return (!ab || vergleich(d, ab) >= 0) && (!bis || vergleich(d, bis) <= 0);
    });
    return { rw: rw || null, sicher: !!rw };
  }

  // Größenklasse und Fördersatz – nie allein nach Beschäftigten "bestätigt"
  function einstufen(u, rw, antragsdatum, kontext) {
    const g = rw.groessenklassen, fs = rw.foerdersaetze_einzelprojekt;
    // Prüfstichtag: Antragsdatum (Zeitpunkt der Antragstellung, vgl. A3.1.1 b). Ohne Antragsdatum: Vorprüfung mit heutigem Datum.
    // Die RL nennt für "junge Unternehmen" (Fn. 69) keinen ausdrücklichen Stichtag – hier wird der Zeitpunkt der Antragstellung angesetzt.
    const heute = (kontext && kontext.heute) || new Date().toISOString().slice(0, 10);
    const stichtag = datum(antragsdatum) ? { iso: datum(antragsdatum).iso, art: 'Antragsdatum' } : { iso: heute, art: 'Vorprüfung (heutiges Datum, kein Antragsdatum)' };
    const pct = x => Math.round(x * 100) + ' %';
    const e = { klasse: null, foerdersatz: null, foerdersatz_moeglich_bis: null, bedingt: false, anzeige: '', grund: '', status: 'vorläufig', gruende: [], offen: [], konflikte: [],
      fundstelle: fs.fundstelle, stichtag: stichtag.iso, stichtag_art: stichtag.art, standort: u.standort || null };
    const bEigen = num(u.beschaeftigte), bVerbund = num(u.beschaeftigte_inkl_verbund);
    const b = bVerbund != null ? bVerbund : bEigen;
    const umsatz = num(u.umsatz_eur), bilanz = num(u.bilanzsumme_eur);
    const angabe = ['klein', 'mittel', 'nach_3_1_1_b'].includes(u.groesse_angabe) ? u.groesse_angabe : null; // vom Berater gewählt, falls Rohdaten fehlen
    if (kontext && num(kontext.beschaeftigte) != null && bEigen != null && num(kontext.beschaeftigte) !== bEigen)
      e.konflikte.push(`Beschäftigte widersprüchlich: Stammdaten ${kontext.beschaeftigte}, Planung ${bEigen}`);
    if (b == null) {
      if (!angabe) {
        e.offen.push('Unternehmensgröße (Beschäftigte inkl. verbundener/Partnerunternehmen, Umsatz, Bilanzsumme)'); e.status = 'unklar';
        e.anzeige = 'offen – Unternehmensgröße noch nicht bekannt'; e.grund = 'Unternehmensgröße fehlt'; return e;
      }
      e.klasse = angabe; e.gruende.push('Größenklasse laut Angabe des Beraters – nicht aus Rohdaten nach EU-KMU-Definition abgeleitet');
      e.offen.push('Beschäftigte, Umsatz, Bilanzsumme inkl. verbundener/Partnerunternehmen (KMU-Erklärung)');
    } else {
      if (bVerbund == null) e.offen.push('Beschäftigte, Umsatz, Bilanzsumme inkl. verbundener/Partnerunternehmen (KMU-Erklärung)');
      const finFehlt = umsatz == null && bilanz == null;
      if (finFehlt) e.offen.push('Jahresumsatz und Jahresbilanzsumme');
      const passt = k => b < g[k].beschaeftigte_unter && (finFehlt || (umsatz != null && umsatz <= g[k].umsatz_max_eur) || (bilanz != null && bilanz <= g[k].bilanzsumme_max_eur));
      if (passt('klein')) e.klasse = 'klein';
      else if (passt('mittel')) e.klasse = 'mittel';
      else if (b < rw.antragsberechtigt.b_beschaeftigte_unter) e.klasse = 'nach_3_1_1_b';
      else {
        e.klasse = 'nicht_antragsberechtigt'; e.status = 'ausgeschlossen'; e.anzeige = 'nicht antragsberechtigt';
        e.grund = `≥ ${rw.antragsberechtigt.b_beschaeftigte_unter} Beschäftigte inkl. verbundener/Partnerunternehmen`;
        e.gruende.push(`≥ ${rw.antragsberechtigt.b_beschaeftigte_unter} Beschäftigte: für Einzelprojekte nicht antragsberechtigt (${rw.antragsberechtigt.fundstelle})`); return e;
      }
      if (e.klasse !== 'klein' && b < g.klein.beschaeftigte_unter) e.gruende.push('Weniger als 50 Beschäftigte, aber Umsatz UND Bilanzsumme über 10 Mio. € → nicht "klein"');
      if (e.klasse === 'nach_3_1_1_b' && b < g.mittel.beschaeftigte_unter) e.gruende.push('Finanzschwellen für "mittel" überschritten → Unternehmen nach Nr. 3.1.1 b');
      e.gruende.push(`${b} Beschäftigte${bVerbund != null ? ' inkl. Verbund' : ' (eigene; Verbund ungeprüft)'}` + (finFehlt ? ', Finanzdaten fehlen' : `, Umsatz ${eur(umsatz)}, Bilanzsumme ${eur(bilanz)}`));
    }
    if (e.klasse === 'klein') {
      const gr = datum(u.gruendungsdatum), st = datum(stichtag.iso);
      // "nicht länger als zehn Jahre zurückliegt": Gründung + 10 Jahre ≥ Stichtag (genau zehn Jahre zählen noch)
      const jung = gr ? vergleich({ y: gr.y + rw.jung.max_jahre_seit_gruendung, m: gr.m, d: gr.d }, st) >= 0 : null;
      if (gr) e.gruende.push(`Gründung ${gr.iso}: ${jung ? 'jung (≤ 10 Jahre)' : 'nicht jung (> 10 Jahre)'} zum Stichtag ${stichtag.iso} (${stichtag.art}; ${rw.jung.fundstelle})`);
      else e.offen.push('Gründungsdatum (für Satz "kleine junge Unternehmen")');
      const grw = u.grw_region === true ? true : u.grw_region === false ? false : null;
      const sto = u.standort || {};
      const kreisTxt = sto.kreis_name ? `${sto.kreis_name} (${sto.kreis})` : (u.landkreis || '');
      if (grw === true) e.gruende.push(`Standort ${kreisTxt}: strukturschwache Region (${sto.fundstelle || 'GRW-Fördergebiet'})`);
      else if (grw === false) e.gruende.push(`Standort ${kreisTxt}: nicht im GRW-Fördergebiet`);
      else if (jung !== true) e.offen.push(`ZIM-Regionalstatus des Standorts${kreisTxt ? ' (' + kreisTxt + ')' : ''} – amtliche Gemeinde bestätigen`);
      if (jung === true || grw === true) {
        e.foerdersatz = fs.klein_jung;
        e.grund = jung === true && grw === true ? 'kleines junges Unternehmen; zugleich strukturschwache Region'
          : jung === true ? 'kleines junges Unternehmen (Gründung ≤ 10 Jahre)' : 'kleines Unternehmen in strukturschwacher Region';
      } else {
        e.foerdersatz = fs.klein;
        if (grw === null || jung === null) {
          e.foerdersatz_moeglich_bis = fs.klein_grw;
          const was = jung === false && grw === null ? 'Standortprüfung' : jung === null && grw === false ? 'Prüfung des Gründungsdatums' : 'Prüfung von Gründungsdatum und Standort';
          e.anzeige = `${pct(fs.klein)} Grundsatz, bis zu ${pct(fs.klein_grw)} nach ${was}`;
          e.grund = 'kleines Unternehmen – erhöhter Satz noch offen (jung oder strukturschwache Region, jeder Grund genügt)';
        } else e.grund = 'kleines Unternehmen, älter als zehn Jahre, Standort außerhalb der strukturschwachen Regionen';
      }
    } else if (e.klasse === 'mittel') { e.foerdersatz = fs.mittel; e.grund = 'mittleres Unternehmen (Standort und Gründungsdatum ohne Einfluss)'; }
    else {
      e.foerdersatz = fs.nach_3_1_1_b; e.grund = 'weiteres mittelständisches Unternehmen nach A3.1.1 b';
      if (bVerbund == null) { e.bedingt = true; e.anzeige = `${pct(fs.nach_3_1_1_b)} – bedingt: nur antragsberechtigt, wenn inkl. verbundener/Partnerunternehmen weniger als ${rw.antragsberechtigt.b_beschaeftigte_unter} Beschäftigte (A3.1.1 b)`; }
    }
    if (angabe && !e.bedingt) { e.bedingt = true; e.anzeige = (e.anzeige || pct(e.foerdersatz)) + ' – bedingt: Größenklasse noch nicht nachgewiesen'; }
    if (!e.anzeige) e.anzeige = pct(e.foerdersatz);
    if (!e.offen.length && !e.konflikte.length && u.kmu_erklaerung_geprueft === true) e.status = 'bestätigt';
    else if (!e.offen.length && !e.konflikte.length) e.offen.push('KMU-Erklärung/Einstufungserklärung durch Berater geprüft (Nr. 6.1.1 a)');
    return e;
  }

  function berechne(P, regeln, kontext) {
    kontext = kontext || {};
    const pr = P.projekt || {};
    const antragsdatum = pr.antragsdatum || kontext.antragsdatum, projektstart = pr.projektstart || kontext.projektstart;
    const L = num(pr.laufzeit_monate) || num(kontext.laufzeit_monate);
    const { rw, sicher } = regelwerkWaehlen(regeln, antragsdatum);
    const R = { regelwerk_version: regeln.version, regelwerk: rw ? rw.id : null, pruefungen: [], fragen: [], uebersehen: [], fehlende_unterlagen: [], annahmen: regeln.annahmen, hinweis_daten: P.hinweis || '' };
    const chk = (schwere, text, fundstelle, bezug) => R.pruefungen.push({ schwere, text, fundstelle: fundstelle || '', bezug: bezug || '' });
    const frage = (adressat, text, warum, prio, fundstelle) => { if (!R.fragen.some(f => f.frage === text)) R.fragen.push({ id: 'PF' + (R.fragen.length + 1), adressat, frage: text, warum, prioritaet: prio, fundstelle: fundstelle || '' }); };
    if (!rw) { chk('fehler', `Kein Regelwerk für Antragsdatum ${antragsdatum} (RL 2025 gilt für Anträge ab 01.01.2025 bis 30.06.2027)`, 'Nr. 7, Nr. 8'); R.status = { einreichung: 'nicht einreichungsreif', foerderfaehigkeit: 'nicht bestimmbar' }; return R; }
    if (!sicher) chk('offen', 'Antragsdatum fehlt – RL 2025 angenommen', 'Nr. 7');
    if (rw.id !== 'RL2025') chk('info', `Altantrag: Regelwerk ${rw.id} (Anlage 2) mit eigenen Grenzen angewendet`, rw.anwendbar.fundstelle);
    const maxK = rw.max_zuwendungsfaehige_kosten_eur.wert, cap = rw.personal.gehalt_max_pro_person_jahr_eur;
    const quoteA = rw.auftraege.max_anteil_personaleinzelkosten, quoteU = rw.uebrige_kosten.max_anteil_personalkosten;

    // ---------- Einstufung ----------
    const u = P.unternehmen || {};
    const E = einstufen(u, rw, antragsdatum, kontext);
    R.einstufung = E;
    if (E.klasse === 'nicht_antragsberechtigt') chk('fehler', E.gruende.join('; '), rw.antragsberechtigt.fundstelle);
    E.konflikte.forEach(k => chk('warnung', k, 'Nr. 3.1.1', 'Unternehmen'));
    if (E.status !== 'bestätigt' && E.klasse !== 'nicht_antragsberechtigt') chk('warnung', `Fördersatz-Einstufung vorläufig (${E.klasse || 'unklar'}${E.foerdersatz ? ', ' + pct(E.foerdersatz) : ''}${E.foerdersatz_moeglich_bis ? ', bis ' + pct(E.foerdersatz_moeglich_bis) + ' möglich' : ''}) – offen: ${E.offen.join('; ') || '–'}`, E.fundstelle, 'Unternehmen');
    E.offen.forEach(o => frage(/GRW|KMU-Erklärung/.test(o) ? 'Berater' : 'Kunde', `Bitte angeben/bestätigen: ${o}.`, 'Bestimmt den Fördersatz', 1, E.fundstelle));
    const bew = num(u.zim_bewilligungen_letzte_12_monate);
    if (bew != null && bew >= rw.max_bewilligungen_12_monate.wert) chk('fehler', `Bereits ${bew} ZIM-Bewilligungen in 12 Monaten – Grenze ${rw.max_bewilligungen_12_monate.wert}`, rw.max_bewilligungen_12_monate.fundstelle);
    if (bew == null) frage('Kunde', 'Wie viele ZIM-FuE-Projekte wurden in den letzten 12 Monaten bewilligt?', 'Höchstens zwei Bewilligungen in zwölf Monaten', 2, rw.max_bewilligungen_12_monate.fundstelle);

    // ---------- Zeitrahmen ----------
    const ad = datum(antragsdatum), ps = datum(projektstart);
    if (!ps) chk('offen', 'Projektstart fehlt', '', 'Projekt');
    if (ad && ps && vergleich(ps, ad) <= 0) chk('fehler', `Projektstart ${ps.iso} liegt nicht nach dem Antragsdatum ${ad.iso} – Beginn vor bestätigtem Antragseingang schließt die Förderung aus`, 'Nr. 4.5.2 b', 'Projekt');
    else if (ad && ps) chk('info', 'Projekt erst nach dem BESTÄTIGTEN Antragseingang beginnen; vorher keine bindenden Aufträge/Verträge (außer mit Förderung als aufschiebender Bedingung)', 'Nr. 4.5.2 b', 'Projekt');
    if (!L) chk('offen', 'Laufzeit in Monaten fehlt', '', 'Projekt');
    const kalender = m => { if (!ps) return { jahr: null, label: 'M' + m }; const t = (ps.y * 12 + ps.m - 1) + (m - 1); return { jahr: Math.floor(t / 12), monat: t % 12 + 1, label: MON[t % 12] + ' ' + String(Math.floor(t / 12)).slice(2) }; };

    // ---------- Personal ----------
    // Namen der Mitarbeitenden (vom Kunden) gehören zur Rolle: "Leitung Entwicklung (Tobias Brandt)"
    P.personal = (P.personal || []).map(p => ({ ...p, rolle: p.name && !String(p.rolle || '').includes(p.name) ? `${p.rolle || 'Mitarbeiter/in'} (${p.name})` : p.rolle }));
    (P.personal || []).filter(p => !p.name && !/\(.+\)/.test(p.rolle || '')).forEach(p =>
      frage('Kunde', `Wer übernimmt im Projekt die Rolle „${p.rolle || p.id}“ – Name und Qualifikation?`, 'Personal wird im Antrag mit Qualifikation benannt; Grundlage für Gehalt und Verfügbarkeit', 2, rw.personal.fundstelle));
    // Qualifikation je Person: steht im Antrag (Teil C) und kann geprüft werden – immer beim Kunden erfragen
    R.personen_info = (P.personal || []).map(p => ({ id: p.id, rolle: p.rolle || p.id, qualifikation: p.qualifikation || '' }));
    (P.personal || []).filter(p => !String(p.qualifikation || '').trim()).forEach(p =>
      frage('Kunde', `Kurz zur Qualifikation von ${p.rolle || p.id}: Abschluss, Berufserfahrung und Aufgabe im Projekt?`, 'Die Qualifikation des Personals steht im Antrag (Teil C) und kann später geprüft werden', 2, rw.personal.fundstelle));
    const personen = (P.personal || []).map(p => {
      const ids = (P.personal || []).filter(q => q.id === p.id).length;
      if (ids > 1) chk('fehler', `Person ${p.id} mehrfach in der Personalliste`, '', p.id);
      const gehaltNutzbar = p.status !== 'Benchmark' && p.status !== 'offen' && num(p.jahresgehalt_eur) != null;
      const jk = gehaltNutzbar ? num(p.jahresgehalt_eur) + (num(p.ag_beitraege_eur) || 0) : null;
      const zf = jk == null ? null : Math.min(jk, cap);
      const gf = p.ist_geschaeftsfuehrung === true || /geschäftsführ|inhaber|\bGF\b/i.test(p.rolle || '');
      const ohneLohn = p.feste_entlohnung === false;
      if (!gehaltNutzbar) frage('Kunde', `Jährliche Gehaltskosten (Brutto + AG-Anteile) für ${p.rolle || p.id}?`, 'Ohne Gehalt keine Personalkosten – nichts wird geschätzt', 1, rw.personal.fundstelle);
      if (p.status === 'Benchmark') chk('warnung', `${p.rolle}: nur Benchmark-Gehalt vorhanden – nicht in der Berechnung (Kundenwert erforderlich)`, 'AN8', p.id);
      if (jk != null && jk > cap) chk('info', `${p.rolle}: Gehaltskosten ${eur(jk)} über Deckel ${eur(cap)} – Mehrbetrag nicht zuwendungsfähig`, rw.personal.fundstelle, p.id);
      if (gehaltNutzbar && num(p.ag_beitraege_eur) == null) R.uebersehen.push({ bezug: p.id, text: `Arbeitgeberbeiträge zur Sozialversicherung für ${p.rolle} nicht erfasst – können Teil der Personalkosten sein`, fundstelle: 'Nr. 5.3.1 a, Fn. 38', aktion: 'Kunde bestätigt Betrag (Lohnjournal)' });
      if (gf) chk('info', `${p.rolle}: Geschäftsführung/Inhaber – nur Kosten vergleichbarer leitender Mitarbeiter, Einkünfte nachweisen`, rw.personal.fundstelle, p.id);
      if (ohneLohn) chk('warnung', `${p.rolle}: ohne feste Entlohnung (PreisLS Nr. 24) – Sonderfall, manuelle Prüfung; nicht in der Berechnung`, rw.personal.fundstelle, p.id);
      if (p.benchmark_jahresgehalt_eur && jk != null && Math.abs(jk - p.benchmark_jahresgehalt_eur) / p.benchmark_jahresgehalt_eur > 0.3)
        chk('info', `${p.rolle}: Gehaltskosten ${eur(jk)} weichen > 30 % vom Benchmark ${eur(p.benchmark_jahresgehalt_eur)} ab – plausibilisieren (Benchmark ersetzt keinen Kundenwert)`, 'AN8', p.id);
      return { id: p.id, rolle: p.rolle, status: p.status || 'offen', gf, ohne_lohn: ohneLohn, jahreskosten_eur: jk, zf_jahreskosten_eur: zf,
               kosten_pro_pm_eur: zf == null || ohneLohn ? null : zf / 12, geplant_pro_pm_eur: jk == null ? null : jk / 12,
               verfuegbarkeit: num(p.verfuegbarkeit_pm_pro_monat) == null ? 1 : num(p.verfuegbarkeit_pm_pro_monat), stunden_jahr: num(p.produktive_jahresstunden),
               last: {}, pm: 0, pm_bestaetigt: 0 };
    });
    const person = id => personen.find(p => p.id === id);

    // ---------- Arbeitspakete ----------
    const posten = []; // alle Kostenpositionen außer Personal
    const aps = (P.arbeitspakete || []).map(a => {
      const s = num(a.start_monat), en = num(a.ende_monat);
      if (s == null || en == null) chk('offen', `${a.id}: Start/Ende fehlt`, '', a.id);
      else {
        if (s > en) chk('fehler', `${a.id}: Start (M${s}) nach Ende (M${en})`, '', a.id);
        if (s < 1 || (L && en > L)) chk('fehler', `${a.id}: M${s}–M${en} außerhalb der Laufzeit (1–${L || '?'})`, '', a.id);
      }
      const freigabe = a.freigabe || 'offen';
      if (!/bestätigt|freigegeben/i.test(freigabe)) chk('offen', `${a.id}: Freigabe durch Kunde/Berater fehlt (Status: ${freigabe})`, '', a.id);
      if (!(a.taetigkeiten || []).length) { chk('offen', `${a.id}: Entwicklungstätigkeiten nicht beschrieben – beschreibt der Kunde, nicht die KI`, '', a.id); frage('Kunde', `Welche konkreten Entwicklungstätigkeiten umfasst ${a.id} „${a.titel}“?`, 'Arbeitsplan muss vom Kunden stammen', 1, 'Nr. 6.1.1 b'); }
      if (!a.ziel) frage('Kunde', `Welches technische Ziel (Größe, Zielwert, Prüfmethode) hat ${a.id}?`, 'Kontrollfähige Zielkriterien', 2, 'Nr. 4.5.1');
      (a.meilensteine || []).forEach(m => { if (s != null && (m.monat < s || m.monat > en)) chk('warnung', `${a.id}: Meilenstein „${m.text}“ (M${m.monat}) außerhalb des AP-Zeitraums`, '', a.id); });
      const monate = (s != null && en != null && en >= s) ? Array.from({ length: en - s + 1 }, (_, i) => s + i) : [];
      let pmAp = 0;
      const pers = (a.personal || []).map(z => {
        const p = person(z.person); const pm = num(z.pm);
        if (!p) { chk('fehler', `${a.id}: Person ${z.person} nicht in der Personalliste`, '', a.id); return null; }
        if (pm == null) { chk('offen', `${a.id}: Personenmonate für ${p.rolle} fehlen`, '', a.id); return null; }
        const st = z.status || a.pm_status || 'Schätzung Kunde';
        const vert = z.verteilung ? Object.entries(z.verteilung).map(([m, v]) => [+m, num(v)]) : monate.map(m => [m, pm / monate.length]);
        if (z.verteilung && Math.abs(vert.reduce((n, [, v]) => n + v, 0) - pm) > 0.01) chk('warnung', `${a.id}/${p.rolle}: Monatsverteilung ergibt nicht ${pm} PM`, '', a.id);
        if (!z.verteilung) p.gleichmaessig = true;
        vert.forEach(([m, v]) => { p.last[m] = (p.last[m] || 0) + v; });
        p.pm += pm; if (st === 'bestätigt') p.pm_bestaetigt += pm; pmAp += pm;
        return { person: p.id, rolle: p.rolle, pm, status: st, vert };
      }).filter(Boolean);
      (a.kosten || []).forEach((k, i) => {
        let betrag = num(k.betrag_eur), herleitung = '';
        if (k.kategorie === 'geraet' && k.geraet) {
          const g = k.geraet, an = num(g.anschaffung_eur), nd = num(g.nutzungsdauer_monate), nm = num(g.nutzungsmonate), nu = num(g.nutzungsanteil);
          if ([an, nd, nm, nu].every(v => v != null) && nd > 0) { betrag = an / nd * nm * nu; herleitung = `AfA ${eur(an)} ÷ ${nd} Mon. × ${nm} Mon. × ${pct(nu)} (vorläufig, AN7)`; }
          else chk('offen', `${a.id}: Gerät „${k.bezeichnung}“ – Anschaffung, Nutzungsdauer, Nutzungsmonate, Anteil unvollständig`, 'AN7', a.id);
        }
        let art = k.kategorie === 'auftrag' ? (k.auftrag_art || null) : null;
        if (k.kategorie === 'auftrag' && !art) {
          art = 'allgemein';
          if (/institut|hochschul|universit|fraunhofer|forschung|labor/i.test((k.auftragnehmer || '') + ' ' + k.bezeichnung)) {
            frage('Berater', `Ist „${k.bezeichnung}“ ein FuE-Auftrag an wissenschaftlich qualifizierte Dritte (Sonderregel 30/70 % der PM) oder ein allgemeiner Auftrag an Dritte (35-%-Grenze)?`, 'Kategorie bestimmt Grenze und Zuwendungsfähigkeit', 1, 'Nr. 5.3.1 b');
            chk('warnung', `${a.id}: Auftrag „${k.bezeichnung}“ nicht klassifiziert – vorläufig als allgemeiner Auftrag (35 %) gerechnet`, 'AN9', a.id);
          } else chk('info', `${a.id}: Auftrag „${k.bezeichnung}“ ohne Klassifizierung – als allgemeiner Auftrag gerechnet`, 'AN9', a.id);
        }
        const p = { id: k.id || `${a.id}-K${i + 1}`, ap: a.id, kategorie: k.kategorie, art, bezeichnung: k.bezeichnung, betrag_eur: betrag, herleitung,
                    status: k.status || 'offen', begruendung: k.begruendung || '', angebot: k.angebot_vorhanden === true, bereits_gefoerdert: k.bereits_gefoerdert || null,
                    monate: k.monat ? [num(k.monat)] : monate };
        if (betrag == null) chk('offen', `${a.id}: Betrag für „${k.bezeichnung}“ fehlt`, '', a.id);
        if (!p.begruendung) chk('warnung', `${a.id}: „${k.bezeichnung}“ ohne projektspezifische Begründung`, 'Nr. 6.1.1 d', a.id);
        if (k.kategorie === 'auftrag' && art !== 'beratung' && !p.angebot) chk('warnung', `${a.id}: Für Auftrag „${k.bezeichnung}“ liegt kein Angebot vor – Angemessenheit belegen`, 'Nr. 6.1.1 d', a.id);
        if (p.status === 'Benchmark') chk('warnung', `${a.id}: „${k.bezeichnung}“ nur als Benchmark – nicht in der Berechnung`, 'AN8', a.id);
        // Vorgeschlagene oder offene Posten (z. B. Vorschlag des Co-Piloten) immer mit dem Kunden abklären
        if (p.status === 'Benchmark' || p.status === 'offen')
          frage('Kunde', `Bitte bestätigen: ${a.id} „${k.bezeichnung}“${betrag != null ? ' – angesetzt ' + eur(betrag) : ''}${herleitung ? ' (' + herleitung + ')' : (p.begruendung ? ' (' + p.begruendung.replace(/ – Vorschlag Co-Pilot.*$/, '') + ')' : '')}. Fällt das so an? Gibt es ein Angebot oder einen Richtpreis?`,
            'Sach- und Fremdkosten nur mit Bestätigung des Kunden ansetzen (Projektbezug und Angemessenheit belegen)', 2, 'Nr. 6.1.1 d');
        posten.push(p);
      });
      return { id: a.id, titel: a.titel, ziel: a.ziel || '', taetigkeiten: a.taetigkeiten || [], start: s, ende: en, monate, meilensteine: a.meilensteine || [], ergebnisse: a.ergebnisse || [],
               freigabe, personal: pers, pm: r2(pmAp) };
    });

    // Kapazität / Überschneidungen
    personen.forEach(p => {
      const ueber = Object.entries(p.last).filter(([, v]) => v > p.verfuegbarkeit + 1e-9).map(([m, v]) => `M${m}: ${r2(v)} PM`);
      if (ueber.length) chk('fehler', `${p.rolle}: überbucht (Verfügbarkeit ${p.verfuegbarkeit} PM/Monat) – ${ueber.slice(0, 6).join(', ')}${ueber.length > 6 ? ' …' : ''}${p.gleichmaessig ? ' (bei gleichmäßiger Verteilung je AP, AN3 – Monatsverteilung angeben oder AP-Zeiträume prüfen)' : ''}`, 'AN4', p.id);
      const hoch = Object.values(p.last).filter(v => v > 0.9 * p.verfuegbarkeit && v <= p.verfuegbarkeit + 1e-9).length;
      if (hoch >= 6) frage('Kunde', `Ist ${p.rolle} in ${hoch} Monaten mit über 90 % der Verfügbarkeit realistisch einsetzbar (Tagesgeschäft, Urlaub, Krankheit)?`, 'Realistische Kapazität', 2, 'AN4');
      if (p.stunden_jahr) p.stunden_je_pm = r2(p.stunden_jahr / 12);
    });

    // Dubletten
    const seen = {};
    posten.forEach(p => { const key = normBez(p.bezeichnung) + '|' + (p.betrag_eur == null ? '' : r0(p.betrag_eur)); (seen[key] = seen[key] || []).push(p); });
    Object.values(seen).filter(v => v.length > 1).forEach(v => chk('warnung', `Mögliche Doppelerfassung: „${v[0].bezeichnung}“ (${eur(v[0].betrag_eur)}) in ${v.map(x => x.ap).join(', ')}`, '', v.map(x => x.id).join(',')));
    const nachName = {};
    posten.forEach(p => { const n = normBez(p.bezeichnung); (nachName[n] = nachName[n] || []).push(p); });
    Object.values(nachName).filter(v => v.length > 1 && new Set(v.map(x => r0(x.betrag_eur || 0))).size > 1).forEach(v => chk('info', `Gleiche Bezeichnung mit unterschiedlichen Beträgen: „${v[0].bezeichnung}“ in ${v.map(x => x.ap).join(', ')} – Abgrenzung prüfen`, '', ''));

    // Andere Förderungen / Kumulierung
    (P.andere_foerderungen || []).forEach(f => {
      const kredit = /kredit|darlehen|beteiligung|bürgschaft/i.test((f.typ || '') + ' ' + (f.programm || ''));
      if (kredit) chk('info', `${f.programm}: Kredit-/Beteiligungsprogramm – Kumulierung möglich bis zur AGVO-Beihilfeintensität`, 'Nr. 4.5.2 a', 'Förderung');
      else if (f.bezug_projekt === 'gleich') chk('fehler', `${f.programm} (${f.status || '?'}) fördert dieselben FuE-Arbeiten – Ausschluss`, 'Nr. 4.5.2 a', 'Förderung');
      else if (f.bezug_projekt === 'nein') chk('info', `${f.programm}: laut Angabe anderer Gegenstand – Abgrenzung im Antrag dokumentieren`, 'Nr. 4.5.2 a', 'Förderung');
      else { chk('warnung', `${f.programm} (${f.status || '?'}, Gegenstand: ${f.gegenstand || '?'}) – Überschneidung mit dem ZIM-Projekt ungeklärt`, 'Nr. 4.5.2 a', 'Förderung');
        frage('Kunde', `Welche Arbeiten/Kosten deckt „${f.programm}“ (${f.gegenstand || 'Gegenstand?'}) ab, und wie sind sie vom ZIM-Projekt abgegrenzt?`, 'Doppelförderung schließt die Förderung aus', 1, 'Nr. 4.5.2 a'); }
    });
    posten.filter(p => p.bereits_gefoerdert).forEach(p => chk('fehler', `„${p.bezeichnung}“ ist bereits anderweitig gefördert (${p.bereits_gefoerdert}) – nicht im ZIM-Projekt ansetzen`, 'Nr. 4.5.2 a', p.id));

    // ---------- Kostenberechnung ----------
    const basis = mitStatus => {
      const okP = p => mitStatus === 'bestätigt' ? p.status === 'bestätigt' : STATUS_OK.includes(p.status);
      let pk = 0, pmGez = 0;
      aps.forEach(a => a.personal.forEach(z => { const p = person(z.person); if (p.kosten_pro_pm_eur == null || !okP(p)) return; if (mitStatus === 'bestätigt' && z.status !== 'bestätigt') return; pk += z.pm * p.kosten_pro_pm_eur; pmGez += z.pm; }));
      const zaehlt = p => p.betrag_eur != null && okP(p) && !p.bereits_gefoerdert;
      const A = posten.filter(p => p.kategorie === 'auftrag' && p.art === 'allgemein' && zaehlt(p)).reduce((n, p) => n + p.betrag_eur, 0);
      const U = posten.filter(p => p.kategorie !== 'auftrag' && zaehlt(p)).reduce((n, p) => n + p.betrag_eur, 0);
      const aZf = Math.min(A, quoteA * pk), uZf = Math.min(U, quoteU * pk);
      const summe = pk + aZf + uZf, ged = Math.min(summe, maxK);
      return { personalkosten: r0(pk), pm: r2(pmGez), auftraege: r0(A), auftraege_zf: r0(aZf), uebrige: r0(U), uebrige_zf: r0(uZf), summe_zf: r0(summe), zf_gedeckelt: r0(ged) };
    };
    const pot = basis('potenziell'), best = basis('bestätigt');
    // Geplante Gesamtkosten: alles, was geplant ist (inkl. nicht zuwendungsfähiger Teile), ohne Benchmark/offen
    const pkGeplant = aps.reduce((n, a) => n + a.personal.reduce((m, z) => { const p = person(z.person); return m + (p.geplant_pro_pm_eur != null && STATUS_OK.includes(p.status) ? z.pm * p.geplant_pro_pm_eur : 0); }, 0), 0);
    const sonstGeplant = posten.filter(p => p.betrag_eur != null && STATUS_OK.includes(p.status)).reduce((n, p) => n + p.betrag_eur, 0);
    const geplant = pkGeplant + sonstGeplant;
    const satz = E.foerdersatz, satzMax = E.foerdersatz_moeglich_bis || E.foerdersatz;
    const nichtZf = [];
    const ueberDeckel = pkGeplant - pot.personalkosten - aps.reduce((n, a) => n + a.personal.reduce((m, z) => { const p = person(z.person); return m + (p.ohne_lohn && p.geplant_pro_pm_eur != null ? z.pm * p.geplant_pro_pm_eur : 0); }, 0), 0);
    if (ueberDeckel > 0.5) nichtZf.push({ posten: 'Gehaltskosten über Deckel', betrag_eur: r0(ueberDeckel), fundstelle: rw.personal.fundstelle });
    if (pot.auftraege > pot.auftraege_zf) { nichtZf.push({ posten: `Aufträge über ${pct(quoteA)} der Personalkosten`, betrag_eur: pot.auftraege - pot.auftraege_zf, fundstelle: rw.auftraege.fundstelle });
      chk('warnung', `Aufträge an Dritte ${eur(pot.auftraege)} = ${pct(pot.auftraege / pot.personalkosten)} der Personalkosten – über der Grenze ${pct(quoteA)}; ${eur(pot.auftraege - pot.auftraege_zf)} nicht zuwendungsfähig`, rw.auftraege.fundstelle, ''); }
    else if (pot.auftraege > 0 && pot.personalkosten > 0) chk('info', `Aufträge an Dritte ${eur(pot.auftraege)} = ${pct(pot.auftraege / pot.personalkosten)} der Personalkosten (Grenze ${pct(quoteA)}) ✓`, rw.auftraege.fundstelle, '');
    if (pot.uebrige > pot.uebrige_zf) { nichtZf.push({ posten: `Übrige Kosten über ${pct(quoteU)} der Personalkosten`, betrag_eur: pot.uebrige - pot.uebrige_zf, fundstelle: rw.uebrige_kosten.fundstelle });
      chk('warnung', `Übrige Kosten ${eur(pot.uebrige)} über der Grenze von ${pct(quoteU)} der Personalkosten – gekappt`, rw.uebrige_kosten.fundstelle, ''); }
    if (pot.uebrige > 0) chk('info', `Übrige Kosten als Einzelpositionen ${eur(pot.uebrige)} – Ermittlung nach AGVO Art. 25 Abs. 3 VORLÄUFIG (Berechnungshinweise nicht verifiziert)`, rw.uebrige_kosten.fundstelle, '');
    posten.filter(p => p.art === 'beratung').forEach(p => { nichtZf.push({ posten: p.bezeichnung, betrag_eur: r0(p.betrag_eur || 0), fundstelle: rw.nicht_foerderfaehig[0].fundstelle });
      chk('warnung', `„${p.bezeichnung}“: Beratung für Antragstellung/Administration ist nicht förderfähig`, rw.nicht_foerderfaehig[0].fundstelle, p.id); });
    posten.filter(p => p.bereits_gefoerdert && p.betrag_eur != null).forEach(p => nichtZf.push({ posten: p.bezeichnung + ' (anderweitig gefördert)', betrag_eur: r0(p.betrag_eur), fundstelle: 'Nr. 4.5.2 a' }));
    if (pot.summe_zf > maxK) { nichtZf.push({ posten: `Kosten über Höchstbetrag ${eur(maxK)}`, betrag_eur: pot.summe_zf - maxK, fundstelle: rw.max_zuwendungsfaehige_kosten_eur.fundstelle });
      chk('info', `Zuwendungsfähige Kosten ${eur(pot.summe_zf)} über ${eur(maxK)} – kein Ausschluss, gefördert werden höchstens ${eur(maxK)}`, rw.max_zuwendungsfaehige_kosten_eur.fundstelle, ''); }
    const manuell = posten.filter(p => p.art === 'fue_auftrag' || p.art === 'personalaufnahme');
    if (manuell.length) {
      const pmProj = personen.reduce((n, p) => n + p.pm, 0);
      chk('warnung', `Sonderkategorie ${manuell.map(p => '„' + p.bezeichnung + '“').join(', ')} (FuE-Auftrag/zeitweilige Personalaufnahme) – nicht automatisch berechnet, manuelle Prüfung (je ≥ 30 %, zusammen ≤ 70 % der Projekt-PM; Projekt-PM eigenes Personal: ${r2(pmProj)})`, rw.fue_auftraege_und_personalaufnahme.fundstelle, '');
    }
    R.kosten = {
      geplant_gesamt_eur: r0(geplant), personal_geplant_eur: r0(pkGeplant), sonstige_geplant_eur: r0(sonstGeplant),
      potenziell: pot, bestaetigt: best,
      foerdersatz: satz, foerdersatz_moeglich_bis: satzMax !== satz ? satzMax : null,
      zuwendung_eur: satz == null ? null : r0(pot.zf_gedeckelt * satz),
      zuwendung_bis_eur: satz == null || satzMax === satz ? null : r0(pot.zf_gedeckelt * satzMax),
      zuwendung_bestaetigt_eur: satz == null ? null : r0(best.zf_gedeckelt * satz),
      eigenanteil_eur: satz == null ? null : r0(geplant - pot.zf_gedeckelt * satz),
      nicht_zuwendungsfaehig: nichtZf, nicht_zuwendungsfaehig_summe_eur: r0(nichtZf.reduce((n, x) => n + x.betrag_eur, 0)),
      manuelle_pruefung: manuell.map(p => ({ posten: p.bezeichnung, betrag_eur: p.betrag_eur, art: p.art, ap: p.ap })),
      spielraum_informativ: { hinweis: 'Information, kein Budgetziel – Kosten nur mit betrieblicher Begründung und Kundenfreigabe ändern',
        bis_hoechstbetrag_eur: Math.max(0, maxK - pot.summe_zf), auftraege_bis_grenze_eur: Math.max(0, r0(quoteA * pot.personalkosten - pot.auftraege)), uebrige_bis_grenze_eur: Math.max(0, r0(quoteU * pot.personalkosten - pot.uebrige)) },
      grenzen: { max_kosten_eur: maxK, gehalt_deckel_eur: cap, auftraege_quote: quoteA, uebrige_quote: quoteU }
    };

    // ---------- Jahresplan, Matrix, AP-Kosten ----------
    const fA = pot.auftraege > 0 ? pot.auftraege_zf / pot.auftraege : 1, fU = pot.uebrige > 0 ? pot.uebrige_zf / pot.uebrige : 1, fC = pot.summe_zf > 0 ? pot.zf_gedeckelt / pot.summe_zf : 1;
    const jahre = {}; const J = y => (jahre[y] = jahre[y] || { jahr: y, personal_geplant: 0, personal_zf: 0, auftraege: 0, auftraege_zf: 0, uebrige: 0, uebrige_zf: 0, nicht_berechnet: 0 });
    const matrix = {}; // person -> jahr -> pm
    const apKosten = aps.map(a => {
      const z = { ap: a.id, titel: a.titel, pm: a.pm, personal_geplant: 0, personal_zf: 0, auftraege: 0, uebrige: 0, manuell: 0 };
      a.personal.forEach(x => { const p = person(x.person); x.vert.forEach(([m, v]) => { const y = kalender(m).jahr;
        matrix[p.id] = matrix[p.id] || {}; matrix[p.id][y] = (matrix[p.id][y] || 0) + v;
        if (!STATUS_OK.includes(p.status)) return;
        if (p.geplant_pro_pm_eur != null) { J(y).personal_geplant += v * p.geplant_pro_pm_eur; z.personal_geplant += v * p.geplant_pro_pm_eur; }
        if (p.kosten_pro_pm_eur != null) { J(y).personal_zf += v * p.kosten_pro_pm_eur; z.personal_zf += v * p.kosten_pro_pm_eur; } }); });
      posten.filter(p => p.ap === a.id && p.betrag_eur != null && STATUS_OK.includes(p.status)).forEach(p => {
        const n = p.monate.length || 1; const zf = !p.bereits_gefoerdert && p.art !== 'beratung' && p.art !== 'fue_auftrag' && p.art !== 'personalaufnahme';
        (p.monate.length ? p.monate : [a.start || 1]).forEach(m => { const y = kalender(m).jahr, v = p.betrag_eur / n;
          if (p.kategorie === 'auftrag') { J(y).auftraege += v; if (zf && p.art === 'allgemein') J(y).auftraege_zf += v * fA; else J(y).nicht_berechnet += v; }
          else { J(y).uebrige += v; if (zf) J(y).uebrige_zf += v * fU; else J(y).nicht_berechnet += v; } });
        if (p.kategorie === 'auftrag') { if (p.art === 'fue_auftrag' || p.art === 'personalaufnahme') z.manuell += p.betrag_eur; else z.auftraege += p.betrag_eur; } else z.uebrige += p.betrag_eur;
      });
      ['personal_geplant', 'personal_zf', 'auftraege', 'uebrige', 'manuell'].forEach(k => (z[k] = r0(z[k])));
      z.summe_geplant = z.personal_geplant + z.auftraege + z.uebrige + z.manuell;
      return z;
    });
    R.jahresplan = Object.values(jahre).sort((a, b) => a.jahr - b.jahr).map(j => {
      const gepl = j.personal_geplant + j.auftraege + j.uebrige, zf = (j.personal_zf + j.auftraege_zf + j.uebrige_zf) * fC;
      return { jahr: j.jahr, personal_eur: r0(j.personal_geplant), auftraege_eur: r0(j.auftraege), uebrige_eur: r0(j.uebrige), geplant_eur: r0(gepl), zuwendungsfaehig_eur: r0(zf),
               zuwendung_eur: satz == null ? null : r0(zf * satz), eigenanteil_eur: satz == null ? null : r0(gepl - zf * satz) };
    });
    R.personalmatrix = personen.map(p => ({ id: p.id, rolle: p.rolle, je_jahr: Object.fromEntries(Object.entries(matrix[p.id] || {}).map(([y, v]) => [y, r2(v)])), pm_gesamt: r2(p.pm),
      stunden_gesamt: p.stunden_jahr ? r0(p.pm * p.stunden_jahr / 12) : null, kosten_pro_pm_eur: p.kosten_pro_pm_eur == null ? null : r0(p.kosten_pro_pm_eur), status: p.status,
      max_last_pm_monat: r2(Math.max(0, ...Object.values(p.last))), verfuegbarkeit: p.verfuegbarkeit }));
    R.ap_kosten = apKosten;
    R.arbeitspakete = aps.map(a => ({ ...a, personal: a.personal.map(({ vert, ...x }) => x) }));
    R.posten = posten.map(({ monate, ...p }) => ({ ...p, betrag_eur: p.betrag_eur == null ? null : r0(p.betrag_eur) }));
    R.gantt = { laufzeit: L, start: ps ? ps.iso : null, monate: Array.from({ length: L || 0 }, (_, i) => kalender(i + 1)),
                balken: aps.map(a => ({ id: a.id, titel: a.titel, start: a.start, ende: a.ende, pm: a.pm, meilensteine: a.meilensteine })) };

    // ---------- Optimierungsassistent (nur Fragen, nie Erhöhung) ----------
    aps.forEach(a => { if (a.personal.length && !posten.some(p => p.ap === a.id && p.kategorie !== 'auftrag'))
      R.uebersehen.push({ bezug: a.id, text: `${a.id} „${a.titel}“: keine Material-, Verbrauchs- oder Gerätekosten erfasst – fallen projektbezogene Kosten an?`, fundstelle: rw.uebrige_kosten.fundstelle, aktion: 'Nur ansetzen, wenn der Kunde Bedarf und Betrag bestätigt' }); });
    if (!posten.some(p => p.kategorie === 'geraet')) R.uebersehen.push({ bezug: 'Projekt', text: 'Keine vorhandenen Labor-/Technikumsgeräte erfasst – werden eigene Geräte im Projekt genutzt? (projektanteilige Abschreibung, vorläufig)', fundstelle: 'Nr. 5.3.1 c / AN7', aktion: 'Kunde nennt Gerät, Anschaffungswert, Nutzungsdauer, Nutzungsanteil' });
    if (!posten.some(p => p.kategorie === 'reise')) R.uebersehen.push({ bezug: 'Projekt', text: 'Keine projektbezogenen Reisekosten erfasst (z. B. zu Prüfinstitut, Anwendertests) – fallen welche an?', fundstelle: 'Nr. 5.3.1 c', aktion: 'Nur mit konkretem Anlass' });
    R.uebersehen.forEach(x => frage('Kunde', 'Bitte prüfen: ' + x.text + (/[?]$/.test(x.text) ? '' : '?'), 'Möglicherweise übersehene zuwendungsfähige Kosten – Bestätigung nötig', 3, x.fundstelle));

    // ---------- Finanzierung ----------
    const fin = P.finanzierung || {};
    const mittel = ['eigenmittel_eur', 'gesellschafterdarlehen_eur', 'bankdarlehen_eur', 'sonstige_eur'].map(k => num(fin[k])).filter(v => v != null);
    if (!mittel.length) { chk('offen', 'Finanzierung des Eigenanteils nicht beziffert', 'Nr. 6.1.1 d', 'Finanzierung'); frage('Kunde', `Wie wird der Eigenanteil${R.kosten.eigenanteil_eur != null ? ' von ca. ' + eur(R.kosten.eigenanteil_eur) : ''} finanziert (Eigenmittel, Darlehen) – mit Nachweis?`, 'Bonität und Finanzierung des Eigenanteils', 1, 'Nr. 6.1.1 d'); }
    else if (R.kosten.eigenanteil_eur != null && mittel.reduce((n, v) => n + v, 0) < R.kosten.eigenanteil_eur) chk('warnung', `Finanzierungsmittel ${eur(mittel.reduce((n, v) => n + v, 0))} < Eigenanteil ${eur(R.kosten.eigenanteil_eur)}`, 'Nr. 6.1.1 d', 'Finanzierung');
    if (fin.nachweis_vorhanden !== true) chk('offen', 'Nachweis zu Bonität/Finanzierung des Eigenanteils fehlt', 'Nr. 6.1.1 d', 'Finanzierung');
    const jMax = R.jahresplan.reduce((m, j) => Math.max(m, j.eigenanteil_eur || 0), 0);
    if (jMax) chk('info', `Höchster Eigenanteil in einem Kalenderjahr: ${eur(jMax)} – Liquidität (Vorfinanzierung bis Auszahlung) prüfen`, 'Nr. 6.1.1 d', 'Finanzierung');

    // ---------- Unterlagen ----------
    const vorhanden = (P.unterlagen_vorhanden || []).concat(kontext.vorhandene_unterlagen || []).map(normBez).join(' | ');
    [['KMU-Erklärung / Einstufungserklärung (inkl. verbundene/Partnerunternehmen)', 'kmu'], ['Gehaltsnachweise (Lohnjournal) für Projektpersonal', 'gehalt'],
     ['Angebote für Aufträge an Dritte', 'angebot'], ['Nachweis Finanzierung des Eigenanteils / Bonität', 'finanzierung'], ['Auflistung der Förderungen der letzten drei Jahre', 'förderungen']]
      .forEach(([t, k]) => { if (!vorhanden.includes(k)) R.fehlende_unterlagen.push(t); });

    // ---------- Status ----------
    const n = s => R.pruefungen.filter(p => p.schwere === s).length;
    R.zaehler = { fehler: n('fehler'), warnung: n('warnung'), offen: n('offen'), info: n('info') };
    R.fragen.sort((a, b) => a.prioritaet - b.prioritaet);
    R.fragen.forEach((f, i) => { f.id = 'PF' + (i + 1); });
    R.status = {
      foerderfaehigkeit: E.klasse === 'nicht_antragsberechtigt' ? 'nicht antragsberechtigt' : n('fehler') ? 'Ausschluss- oder Planungsfehler – erst beheben' : 'rechnerisch förderfähig (vorläufig)',
      einreichung: (n('fehler') || n('offen') || R.fehlende_unterlagen.length) ? 'nicht einreichungsreif' : 'Planung vollständig – menschliche Prüfung erforderlich',
      hinweis: 'Automatische Prüfungen ersetzen keine rechtliche Prüfung. Bestandene Prüfungen bedeuten nicht, dass das Projekt rechtskonform oder bewilligungsfähig ist.'
    };
    return R;
  }

  // ---------- Darstellung im Word-Bericht (WordprocessingML) ----------
  // Antragsteil C: Arbeitspakete, Zeitplan, Personaleinsatz, Kosten- und Finanzierungsplan (bearbeitbare Word-Tabellen).
  // Beraterblatt: Status, Einstufung, Kostenstufen, Prüfbefunde, Fragen, übersehene Kosten, Annahmen.
  const FARBE = { kopf: 'E8ECF2', balken: '2F6FB2', meilenstein: '173F6B', fehler: 'FDE8E8', warnung: 'FFF4D6', offen: 'E8EEFF', info: 'F4F4F4' };
  const SCHWERE = { fehler: '⛔ Fehler', warnung: '⚠ Warnung', offen: '◻ Offen', info: 'ℹ Hinweis' };
  const wr = (t, o) => { o = o || {}; const pr = (o.b ? '<w:b/>' : '') + (o.i ? '<w:i/>' : '') + (o.c ? '<w:color w:val="' + o.c + '"/>' : '') + (o.sz ? '<w:sz w:val="' + o.sz + '"/><w:szCs w:val="' + o.sz + '"/>' : '') + (o.hl ? '<w:highlight w:val="' + o.hl + '"/>' : '');
    return '<w:r>' + (pr ? '<w:rPr>' + pr + '</w:rPr>' : '') + '<w:t xml:space="preserve">' + esc(t) + '</w:t></w:r>'; };
  const wp = (text, o) => { o = o || {}; const ppr = (o.style ? '<w:pStyle w:val="' + o.style + '"/>' : '') + (o.eng ? '<w:spacing w:before="0" w:after="0"/>' : '') + (o.jc ? '<w:jc w:val="' + o.jc + '"/>' : '');
    const runs = String(text == null ? '' : text).split(/(\[OFFEN[^\]]*\])/).filter(Boolean).map(t => /^\[OFFEN/.test(t) ? wr(t, Object.assign({}, o, { hl: 'yellow' })) : wr(t, o)).join('');
    return '<w:p>' + (ppr ? '<w:pPr>' + ppr + '</w:pPr>' : '') + runs + '</w:p>'; };
  const istZahl = s => /^[0-9.,\s€%–+-]+(PM| €| PM)?$/.test(String(s)) && /[0-9]/.test(String(s));
  // Zelle: String oder { t, fill, b, c, jc, span, sz }
  function wt(rows, o) {
    o = o || {}; const n = Math.max(...rows.map(r => r.reduce((k, c) => k + ((c && c.span) || 1), 0)));
    const breiten = o.breiten || Array(n).fill(Math.floor((o.gesamt || 9200) / n));
    const rand = ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'].map(x => '<w:' + x + ' w:val="single" w:sz="4" w:space="0" w:color="BFC5CE"/>').join('');
    let xml = '<w:tbl><w:tblPr><w:tblW w:w="' + breiten.reduce((a, b) => a + b, 0) + '" w:type="dxa"/><w:tblBorders>' + rand + '</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="57" w:type="dxa"/><w:right w:w="57" w:type="dxa"/></w:tblCellMar></w:tblPr>' +
      '<w:tblGrid>' + breiten.map(w => '<w:gridCol w:w="' + w + '"/>').join('') + '</w:tblGrid>';
    rows.forEach((r, i) => {
      const kopf = i < (o.kopfzeilen == null ? 1 : o.kopfzeilen);
      let sp = 0;
      xml += '<w:tr>' + (kopf ? '<w:trPr><w:tblHeader/></w:trPr>' : '') + r.map(c0 => {
        const c = (c0 !== null && typeof c0 === 'object') ? c0 : { t: c0 }; const span = c.span || 1;
        const w = breiten.slice(sp, sp + span).reduce((a, b) => a + b, 0); sp += span;
        const fill = c.fill || (kopf ? FARBE.kopf : null);
        const tcPr = '<w:tcW w:w="' + w + '" w:type="dxa"/>' + (span > 1 ? '<w:gridSpan w:val="' + span + '"/>' : '') + (fill ? '<w:shd w:val="clear" w:color="auto" w:fill="' + fill + '"/>' : '') + '<w:vAlign w:val="center"/>';
        const txt = c.t == null ? '' : String(c.t);
        const absaetze = txt.split('\n').map(z => wp(z, { eng: true, sz: c.sz || o.sz || 18, b: c.b || kopf, c: c.c, jc: c.jc || (!kopf && istZahl(z) ? 'right' : 'left') })).join('');
        return '<w:tc><w:tcPr>' + tcPr + '</w:tcPr>' + absaetze + '</w:tc>';
      }).join('') + '</w:tr>';
    });
    return xml + '</w:tbl>' + wp('', { eng: true, sz: 8 });
  }
  const pmTxt = v => (v == null ? '–' : String(r2(v)).replace('.', ','));
  const H3 = t => wp(t, { style: 'Heading3' });
  const notiz = t => wp(t, { i: true, c: '555555', sz: 18 });

  function zeitplanTabelle(R) {
    const g = R.gantt, L = g.laufzeit;
    if (!L) return wp('[OFFEN: Laufzeit – Zeitplan nicht darstellbar]');
    const quartal = L > 36, spalten = quartal ? Math.ceil(L / 3) : L;
    const label = 2300, rest = 9200 - label, sw = Math.max(160, Math.floor(rest / spalten));
    const breiten = [label].concat(Array(spalten).fill(sw));
    const monatJahr = g.monate.map(m => m.jahr);
    // Kopfzeile 1: Kalenderjahre (verbunden), Kopfzeile 2: Projektmonate
    const jahre = []; for (let s = 0; s < spalten; s++) { const y = monatJahr[quartal ? s * 3 : s]; const l = jahre[jahre.length - 1]; if (l && l.y === y) l.span++; else jahre.push({ y, span: 1 }); }
    const z1 = [{ t: 'Arbeitspaket' }].concat(jahre.map(j => ({ t: j.y == null ? '' : String(j.y), span: j.span, jc: 'center', sz: 16 })));
    const z2 = [{ t: quartal ? 'Projektquartal' : 'Projektmonat', sz: 14 }].concat(Array.from({ length: spalten }, (_, s) => ({ t: String(s + 1), jc: 'center', sz: 12 })));
    const zeilen = g.balken.map(b => [{ t: b.id + ' ' + (b.titel || ''), sz: 16 }].concat(Array.from({ length: spalten }, (_, s) => {
      const von = quartal ? s * 3 + 1 : s + 1, bis = quartal ? von + 2 : von;
      const aktiv = b.start != null && b.ende != null && b.start <= bis && b.ende >= von;
      const ms = (b.meilensteine || []).some(m => m.monat >= von && m.monat <= bis);
      return { t: ms ? '◆' : '', fill: ms ? FARBE.meilenstein : (aktiv ? FARBE.balken : null), c: 'FFFFFF', jc: 'center', sz: 14 };
    })));
    return wt([z1, z2].concat(zeilen), { breiten, kopfzeilen: 2 }) + notiz('Blau = Bearbeitungszeitraum, ◆ = Meilenstein (' + (quartal ? 'Quartale' : 'Monate') + ' ab Projektstart' + (g.start ? ' ' + g.start : '') + ').');
  }

  function wordAntrag(R, opts) {
    if (!R || !R.kosten) return '';
    const K = R.kosten;
    const sum = k => R.ap_kosten.reduce((n, z) => n + (z[k] || 0), 0);
    let x = H3('Arbeitspakete');
    x += wt([['AP', 'Bezeichnung und Ziel', 'Entwicklungstätigkeiten', 'Zeitraum', 'PM', 'Meilensteine / Ergebnisse']].concat(R.arbeitspakete.map(a => [
      a.id, a.titel + '\n' + (a.ziel || '[OFFEN: Ziel]'), a.taetigkeiten.length ? a.taetigkeiten.map(t => '• ' + t).join('\n') : '[OFFEN: Tätigkeiten – Angabe des Unternehmens]',
      (a.start != null ? 'M' + a.start + '–M' + a.ende : '[OFFEN]'), pmTxt(a.pm), (a.meilensteine.map(m => 'M' + m.monat + ': ' + m.text).concat(a.ergebnisse || [])).join('\n') || '[OFFEN]'])),
      { breiten: [600, 2300, 2700, 1000, 600, 2000] });
    x += H3('Zeitplan') + zeitplanTabelle(R);
    // Personalplanung: wer arbeitet wie viel in welchem Arbeitspaket (Grafik, sonst Tabelle) und mit welcher Qualifikation
    const apIds = R.arbeitspakete.map(a => a.id), info = R.personen_info || [];
    const pmVon = (pid, a) => a.personal.filter(z => z.person === pid).reduce((n, z) => n + (z.pm || 0), 0);
    const mitEinsatz = info.filter(pi => R.arbeitspakete.some(a => pmVon(pi.id, a) > 0));
    const pmSumme = pi => R.arbeitspakete.reduce((n, a) => n + pmVon(pi.id, a), 0);
    if (mitEinsatz.length) {
      x += H3('Personalplanung');
      x += wp('Das Vorhaben wird mit ' + mitEinsatz.length + ' Mitarbeitenden und insgesamt ' + pmTxt(mitEinsatz.reduce((n, pi) => n + pmSumme(pi), 0))
        + ' Personenmonaten umgesetzt. Die folgende Übersicht zeigt, wer in welchem Arbeitspaket wie viel Zeit einbringt; darunter steht die Qualifikation der beteiligten Personen.');
      if (opts && opts.personalBild) x += opts.personalBild;
      else {
        const apBreite = Math.max(450, Math.floor(6000 / (apIds.length + 1)));
        x += wt([['Person / Funktion'].concat(apIds, ['Summe PM'])]
          .concat(mitEinsatz.map(pi => [pi.rolle].concat(R.arbeitspakete.map(a => pmTxt(pmVon(pi.id, a) || null)), [{ t: pmTxt(pmSumme(pi)), b: true }])),
            [[{ t: 'Summe', b: true }].concat(R.arbeitspakete.map(a => ({ t: pmTxt(a.pm), b: true })), [{ t: pmTxt(R.arbeitspakete.reduce((n, a) => n + (a.pm || 0), 0)), b: true }])]),
          { breiten: [3000].concat(Array(apIds.length + 1).fill(apBreite)) });
      }
      x += wt([['Person / Funktion', 'Qualifikation', 'Einsatz']].concat(mitEinsatz.map(pi => [pi.rolle, pi.qualifikation || '[OFFEN: Qualifikation – Angabe des Unternehmens]',
        pmTxt(pmSumme(pi)) + ' PM in ' + R.arbeitspakete.filter(a => pmVon(pi.id, a) > 0).map(a => a.id).join(', ')])), { breiten: [2600, 4800, 1800] });
    }
    const jahreK = [...new Set(R.personalmatrix.flatMap(p => Object.keys(p.je_jahr)))].sort();
    x += H3('Personaleinsatz (Personenmonate je Kalenderjahr)');
    x += wt([['Person / Funktion'].concat(jahreK, ['Summe PM'])].concat(R.personalmatrix.map(p => [p.rolle].concat(jahreK.map(y => pmTxt(p.je_jahr[y])), [{ t: pmTxt(p.pm_gesamt), b: true }])),
      [[{ t: 'Summe', b: true }].concat(jahreK.map(y => ({ t: pmTxt(R.personalmatrix.reduce((n, p) => n + (p.je_jahr[y] || 0), 0)), b: true })), [{ t: pmTxt(R.personalmatrix.reduce((n, p) => n + p.pm_gesamt, 0)), b: true }])]),
      { breiten: [3200].concat(Array(jahreK.length + 1).fill(Math.floor(6000 / (jahreK.length + 1)))) });
    x += H3('Kosten- und Finanzierungsplan');
    const zeilen = [['Kostenart', 'Geplante Kosten', 'davon zuwendungsfähig'],
      ['Personalkosten', eur(sum('personal_geplant')), eur(K.potenziell.personalkosten)],
      ['Aufträge an Dritte', eur(sum('auftraege')), eur(K.potenziell.auftraege_zf)],
      ['Übrige Kosten (Material, Geräte, Reisen)', eur(sum('uebrige')), eur(K.potenziell.uebrige_zf)]];
    if (sum('manuell')) zeilen.push(['FuE-Aufträge / Personalaufnahme (in Prüfung)', eur(sum('manuell')), '[OFFEN: Prüfung]']);
    zeilen.push([{ t: 'Gesamt', b: true }, { t: eur(K.geplant_gesamt_eur), b: true }, { t: eur(K.potenziell.zf_gedeckelt), b: true }],
      ['Zuwendung (Fördersatz ' + pct(K.foerdersatz) + ')', '', { t: eur(K.zuwendung_eur), b: true }],
      ['Eigenanteil des Unternehmens', { t: eur(K.eigenanteil_eur), b: true }, '']);
    x += wt(zeilen, { breiten: [4600, 2300, 2300] });
    x += H3('Finanzierungsplan nach Kalenderjahren');
    x += wt([['Jahr', 'Gesamtkosten', 'zuwendungsfähig', 'Zuwendung', 'Eigenanteil']].concat(R.jahresplan.map(j => [String(j.jahr), eur(j.geplant_eur), eur(j.zuwendungsfaehig_eur), eur(j.zuwendung_eur), eur(j.eigenanteil_eur)])),
      { breiten: [1200, 2000, 2000, 2000, 2000] });
    x += notiz('Entwurf aus den Planungsdaten des Unternehmens; Beträge gerundet. Fördersatz und übrige Kosten vorläufig – Prüfbefunde und offene Punkte siehe Beraterblatt.');
    return x;
  }

  function wordBerater(R, extra) {
    if (!R || !R.kosten) return wp('Projektplanung: ' + ((R && R.fehler) || 'nicht berechenbar'), { c: 'B42318' });
    extra = extra || {};
    const K = R.kosten, E = R.einstufung;
    let x = wp('Projektplanung & Förderkalkulation (Code-Prüfung)', { style: 'Heading2' });
    x += wp('Einreichungsstatus: ' + R.status.einreichung, { b: true, c: /nicht/.test(R.status.einreichung) ? 'B42318' : '0F766E' });
    x += wp('Förderfähigkeit (theoretisch, nur Kalkulation): ' + R.status.foerderfaehigkeit, { b: true });
    x += notiz(R.status.hinweis + ' Regelwerk ' + R.regelwerk + ', Regeln v' + R.regelwerk_version + (R.hinweis_daten ? ' · ' + R.hinweis_daten : '') + '.');
    x += H3('Kennzahlen');
    x += wt([['Kostenstufe', 'potenziell (bestätigt + Kundenschätzung)', 'nur bestätigte Werte'],
      ['Geplante Projektkosten', eur(K.geplant_gesamt_eur), ''],
      ['Personalkosten (zuwendungsfähig)', eur(K.potenziell.personalkosten), eur(K.bestaetigt.personalkosten)],
      ['Aufträge an Dritte (Grenze ' + pct(K.grenzen.auftraege_quote) + ' der Personalkosten)', eur(K.potenziell.auftraege_zf) + ' von ' + eur(K.potenziell.auftraege), eur(K.bestaetigt.auftraege_zf)],
      ['Übrige Kosten (Grenze ' + pct(K.grenzen.uebrige_quote) + ', vorläufig)', eur(K.potenziell.uebrige_zf) + ' von ' + eur(K.potenziell.uebrige), eur(K.bestaetigt.uebrige_zf)],
      ['Zuwendungsfähig (max. ' + eur(K.grenzen.max_kosten_eur) + ')', { t: eur(K.potenziell.zf_gedeckelt), b: true }, { t: eur(K.bestaetigt.zf_gedeckelt), b: true }],
      ['Fördersatz', pct(K.foerdersatz) + (K.foerdersatz_moeglich_bis ? ' (bis ' + pct(K.foerdersatz_moeglich_bis) + ' möglich)' : ''), ''],
      ['Zuwendung', { t: eur(K.zuwendung_eur) + (K.zuwendung_bis_eur ? ' bis ' + eur(K.zuwendung_bis_eur) : ''), b: true }, eur(K.zuwendung_bestaetigt_eur)],
      ['Eigenanteil / Restfinanzierung', eur(K.eigenanteil_eur), ''],
      ['Nicht zuwendungsfähig', eur(K.nicht_zuwendungsfaehig_summe_eur), ''],
      ['Manuelle Prüfung (nicht berechnet)', eur(K.manuelle_pruefung.reduce((n, p) => n + (p.betrag_eur || 0), 0)), '']], { breiten: [4200, 2800, 2200] });
    x += wp('Einstufung: ' + (E.klasse || 'unklar') + ' (' + E.status + ') – ' + E.gruende.join('; ') + (E.offen.length ? ' · offen: ' + E.offen.join('; ') : ''), { sz: 19 });
    if (extra.pm_notizen != null) { const pmPlan = R.personalmatrix.reduce((n, p) => n + p.pm_gesamt, 0); const gleich = Math.abs(pmPlan - extra.pm_notizen) < 0.01;
      x += wp((gleich ? '✓ ' : '⚠ ') + 'Abgleich: ' + pmTxt(pmPlan) + ' PM in der Planung, ' + pmTxt(extra.pm_notizen) + ' PM aus Notizen/Unterlagen abgelesen.', { sz: 19, c: gleich ? '0F766E' : '8A5A00' }); }
    if (K.nicht_zuwendungsfaehig.length) x += H3('Nicht zuwendungsfähig') + K.nicht_zuwendungsfaehig.map(n => wp('• ' + n.posten + ': ' + eur(n.betrag_eur) + ' (' + n.fundstelle + ')', { sz: 19 })).join('');
    x += H3('Prüfbefunde (' + R.zaehler.fehler + ' Fehler · ' + R.zaehler.warnung + ' Warnungen · ' + R.zaehler.offen + ' offen)');
    const ordnung = ['fehler', 'warnung', 'offen', 'info'];
    x += wt([['Art', 'Befund', 'Fundstelle']].concat(R.pruefungen.slice().sort((a, b) => ordnung.indexOf(a.schwere) - ordnung.indexOf(b.schwere))
      .map(p => [{ t: SCHWERE[p.schwere], fill: FARBE[p.schwere], b: p.schwere === 'fehler' }, { t: p.text, fill: FARBE[p.schwere] }, { t: p.fundstelle, fill: FARBE[p.schwere], sz: 16 }])), { breiten: [1300, 6300, 1600] });
    x += H3('Fragen zur Planung (nach Priorität)');
    x += wt([['Nr.', 'An', 'Frage', 'Wofür']].concat(R.fragen.map(f => [f.id + ' · P' + f.prioritaet, f.adressat, f.frage, f.warum + (f.fundstelle ? ' (' + f.fundstelle + ')' : '')])), { breiten: [900, 900, 4600, 2800] });
    x += H3('Möglicherweise übersehene Kosten – nur nach Bestätigung durch den Kunden');
    x += (R.uebersehen.map(u => wp('☐ ' + u.text + ' (' + u.fundstelle + ') – ' + u.aktion, { sz: 19 })).join('') || wp('Keine Hinweise.', { sz: 19 }));
    x += wp('Spielraum bis zu den Grenzen (informativ, kein Budgetziel): bis Höchstbetrag ' + eur(K.spielraum_informativ.bis_hoechstbetrag_eur) + ' · Aufträge ' + eur(K.spielraum_informativ.auftraege_bis_grenze_eur) + ' · übrige Kosten ' + eur(K.spielraum_informativ.uebrige_bis_grenze_eur) + '. Kosten nur mit betrieblicher Begründung und Kundenfreigabe ändern.', { i: true, c: '555555', sz: 18 });
    x += H3('Fehlende Unterlagen zur Kalkulation') + (R.fehlende_unterlagen.map(u => wp('☐ ' + u, { sz: 19 })).join('') || wp('Keine.', { sz: 19 }));
    x += H3('Annahmen der Berechnung') + R.annahmen.map(a => wp(a.id + ': ' + a.text + ' [' + a.status + ']', { i: true, c: '555555', sz: 16 })).join('');
    return x;
  }

  // Kurzfassung für die n8n-Ergebnisseite (Details stehen im Word-Bericht)
  function kurzHtml(R) {
    if (!R || !R.kosten) return '<p>⚠ Projektplanung: ' + esc((R && R.fehler) || 'nicht berechenbar') + '</p>';
    const K = R.kosten;
    return '<div style="border:1px solid #dde1e8;border-radius:8px;padding:8px 12px;margin:8px 0;background:#fff"><b>Projektplanung (Code)</b> · ' + esc(R.status.einreichung) +
      '<br>Geplant ' + eur(K.geplant_gesamt_eur) + ' · zuwendungsfähig ' + eur(K.potenziell.zf_gedeckelt) + ' · Zuwendung ' + eur(K.zuwendung_eur) + (K.zuwendung_bis_eur ? '–' + eur(K.zuwendung_bis_eur) : '') +
      ' · Eigenanteil ' + eur(K.eigenanteil_eur) + ' · ' + R.zaehler.fehler + ' Fehler, ' + R.zaehler.warnung + ' Warnungen, ' + R.zaehler.offen + ' offen' +
      '<br><span style="color:#555">Arbeitsplan, Zeitplan, Kosten- und Finanzierungsplan sowie alle Befunde: im Word-Bericht (Teil C und Beraterblatt).</span></div>';
  }
  return { berechne, wordAntrag, wordBerater, kurzHtml, einstufen, regelwerkWaehlen };
})();
if (typeof module !== 'undefined' && module.exports) module.exports = Planung;
