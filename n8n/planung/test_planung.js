// Tests für das Planungsmodul: Grenzfälle, fehlende Werte, Überschneidungen, Dubletten, widersprüchliche Förderangaben.
// Aufruf: node n8n/planung/test_planung.js   (Exit-Code 1 bei Fehlschlag)
const P = require('./planung.js');
const REGELN = require('../knowledge/program/zim_foerderregeln.json');

const T = [];
const test = (id, titel, fn) => { try { const r = fn(); T.push({ id, titel, ok: r === true, detail: r === true ? '' : String(r) }); } catch (e) { T.push({ id, titel, ok: false, detail: 'Exception: ' + e.message }); } };
const eq = (a, b, was) => a === b ? true : `${was}: erwartet ${b}, erhalten ${a}`;
const alle = (...xs) => xs.find(x => x !== true) || true;
const hat = (R, schwere, re) => R.pruefungen.some(p => p.schwere === schwere && re.test(p.text));

// Basis: kleines Unternehmen, bestätigt, eine Person mit 120.000 €/Jahr = 10.000 €/PM, 10 PM in 10 Monaten
const basis = (aend) => {
  const b = {
    projekt: { antragsdatum: '2027-02-01', projektstart: '2027-04-01', laufzeit_monate: 12 },
    unternehmen: { beschaeftigte: 20, beschaeftigte_inkl_verbund: 20, umsatz_eur: 2e6, bilanzsumme_eur: 1e6, gruendungsdatum: '2000-01-01', grw_region: false, zim_bewilligungen_letzte_12_monate: 0, kmu_erklaerung_geprueft: true },
    personal: [{ id: 'P1', rolle: 'Ingenieur', jahresgehalt_eur: 100000, ag_beitraege_eur: 20000, status: 'bestätigt', verfuegbarkeit_pm_pro_monat: 1 }],
    arbeitspakete: [{ id: 'AP1', titel: 'Entwicklung', ziel: 'Z', taetigkeiten: ['T'], start_monat: 1, ende_monat: 10, freigabe: 'Kunde bestätigt', pm_status: 'bestätigt',
      personal: [{ person: 'P1', pm: 10 }], kosten: [] }],
    andere_foerderungen: [], finanzierung: { eigenmittel_eur: 1e6, nachweis_vorhanden: true },
    unterlagen_vorhanden: ['KMU-Erklärung', 'Gehaltsnachweise', 'Angebote', 'Finanzierung', 'Förderungen']
  };
  if (aend) aend(b);
  return b;
};
const run = (aend, kontext) => P.berechne(basis(aend), REGELN, kontext || {});
const auftrag = (betrag, extra) => Object.assign({ kategorie: 'auftrag', auftrag_art: 'allgemein', bezeichnung: 'Prüfung', betrag_eur: betrag, status: 'bestätigt', begruendung: 'b', angebot_vorhanden: true }, extra || {});
const material = (betrag, extra) => Object.assign({ kategorie: 'material', bezeichnung: 'Material', betrag_eur: betrag, status: 'bestätigt', begruendung: 'b' }, extra || {});

// --- Grundrechnung ---
test('G1', 'Personalkosten = PM × gedeckelte Jahreskosten / 12', () => { const R = run(); return alle(eq(R.kosten.potenziell.personalkosten, 100000, 'PK'), eq(R.kosten.zuwendung_eur, 40000, 'Zuwendung 40 %')); });
test('G2', 'Saubere Basis: keine Fehler/Offen, Einreichungsstatus trotzdem nur "menschliche Prüfung erforderlich"', () => { const R = run(); return alle(eq(R.zaehler.fehler, 0, 'Fehler'), eq(R.zaehler.offen, 0, 'Offen'), eq(R.status.einreichung, 'Planung vollständig – menschliche Prüfung erforderlich', 'Status'), /ersetzen keine rechtliche Prüfung/.test(R.status.hinweis) || 'Haftungshinweis fehlt'); });
test('G3', 'Deterministisch und Eingabe unverändert (nichts wird erhöht)', () => { const b = basis(x => x.arbeitspakete[0].kosten.push(auftrag(5000))); const vor = JSON.stringify(b); const r1 = JSON.stringify(P.berechne(b, REGELN, {})); const r2 = JSON.stringify(P.berechne(b, REGELN, {})); return alle(eq(JSON.stringify(b), vor, 'Eingabe'), eq(r1, r2, 'Ergebnis')); });

// --- Grenzwerte ---
test('B1', 'Aufträge genau 35 % → voll zuwendungsfähig, keine Warnung', () => { const R = run(b => b.arbeitspakete[0].kosten.push(auftrag(35000))); return alle(eq(R.kosten.potenziell.auftraege_zf, 35000, 'A zf'), eq(hat(R, 'warnung', /über der Grenze/), false, 'Warnung')); });
test('B2', 'Aufträge 35 % + 1 € → 1 € nicht zuwendungsfähig, Warnung', () => { const R = run(b => b.arbeitspakete[0].kosten.push(auftrag(35001))); return alle(eq(R.kosten.potenziell.auftraege_zf, 35000, 'A zf'), eq(hat(R, 'warnung', /über der Grenze/), true, 'Warnung'), eq(R.kosten.nicht_zuwendungsfaehig[0].betrag_eur, 1, 'Überschuss')); });
test('B3', 'Gehaltskosten genau 150.000 € → kein Deckel', () => { const R = run(b => { b.personal[0].jahresgehalt_eur = 130000; }); return alle(eq(R.kosten.potenziell.personalkosten, 125000, 'PK'), eq(hat(R, 'info', /über Deckel/), false, 'Deckelhinweis')); });
test('B4', 'Gehaltskosten 150.001 € → gedeckelt, Mehrbetrag nicht zuwendungsfähig', () => { const R = run(b => { b.personal[0].jahresgehalt_eur = 130001; }); return alle(eq(R.kosten.potenziell.personalkosten, 125000, 'PK'), eq(hat(R, 'info', /über Deckel/), true, 'Deckelhinweis'), eq(R.kosten.nicht_zuwendungsfaehig.some(x => /Deckel/.test(x.posten)), true, 'Liste')); });
test('B5', 'Übrige Kosten genau 100 % → nicht gekappt; +1 € → gekappt', () => { const a = run(b => b.arbeitspakete[0].kosten.push(material(100000))); const c = run(b => b.arbeitspakete[0].kosten.push(material(100001)));
  return alle(eq(a.kosten.potenziell.uebrige_zf, 100000, 'U=100%'), eq(hat(a, 'warnung', /gekappt/), false, 'keine Kappung'), eq(c.kosten.potenziell.uebrige_zf, 100000, 'U gekappt'), eq(hat(c, 'warnung', /gekappt/), true, 'Kappung')); });
test('B6', 'Übrige Kosten sind keine automatische Pauschale (ohne Positionen = 0)', () => { const R = run(); return eq(R.kosten.potenziell.uebrige_zf, 0, 'U ohne Positionen'); });
test('B7', 'Zuwendungsfähige Kosten genau 690.000 € → ungedeckelt; darüber → gedeckelt', () => {
  const genau = run(b => { b.arbeitspakete[0].personal[0].pm = 10; b.arbeitspakete[0].kosten.push(material(100000), auftrag(35000)); b.personal.push({ id: 'P2', rolle: 'Technikerin', jahresgehalt_eur: 109200, ag_beitraege_eur: 0, status: 'bestätigt' }); b.arbeitspakete[0].personal.push({ person: 'P2', pm: 10 }); b.arbeitspakete[0].kosten.push(material(355000 - 100000 - 91000 + 91000, { bezeichnung: 'Material 2' })); });
  // PK = 100.000 + 91.000 = 191.000; A = 35.000 (≤ 66.850); U = 100.000 + 255.000 = 355.000 → gekappt auf 191.000 → Summe 417.000
  const ueber = run(b => { b.unternehmen.beschaeftigte = 20; b.arbeitspakete[0].ende_monat = 12; b.arbeitspakete[0].personal[0].pm = 12; b.personal[0].jahresgehalt_eur = 130000; b.personal.push({ id: 'P2', rolle: 'X', jahresgehalt_eur: 150000, ag_beitraege_eur: 0, status: 'bestätigt' }, { id: 'P3', rolle: 'Y', jahresgehalt_eur: 150000, ag_beitraege_eur: 0, status: 'bestätigt' });
    b.arbeitspakete[0].personal.push({ person: 'P2', pm: 12 }, { person: 'P3', pm: 12 }); b.arbeitspakete[0].kosten.push(material(300000)); });
  // PK = 450.000, U = 300.000 → 750.000 → 690.000
  return alle(eq(genau.kosten.potenziell.zf_gedeckelt, genau.kosten.potenziell.summe_zf, 'ungedeckelt'), eq(ueber.kosten.potenziell.summe_zf, 750000, 'Summe'), eq(ueber.kosten.potenziell.zf_gedeckelt, 690000, 'gedeckelt'), eq(ueber.kosten.zuwendung_eur, 276000, 'Zuwendung 40 % von 690.000'), eq(hat(ueber, 'info', /über 690\.000/), true, 'Hinweis'));
});

// --- Einstufung / Fördersatz ---
const st = (u, kontext) => run(b => Object.assign(b.unternehmen, u), kontext).einstufung;
test('K1', '< 50 Beschäftigte, Umsatz UND Bilanz > 10 Mio. → mittel (35 %), nicht klein', () => { const e = st({ beschaeftigte: 49, beschaeftigte_inkl_verbund: 49, umsatz_eur: 12e6, bilanzsumme_eur: 11e6 }); return alle(eq(e.klasse, 'mittel', 'Klasse'), eq(e.foerdersatz, 0.35, 'Satz')); });
test('K2', '< 50 Beschäftigte, Umsatz > 10 Mio. aber Bilanz ≤ 10 Mio. → klein', () => eq(st({ beschaeftigte: 49, beschaeftigte_inkl_verbund: 49, umsatz_eur: 12e6, bilanzsumme_eur: 9e6 }).klasse, 'klein', 'Klasse'));
test('K3', 'Verbund zählt: 45 eigene, 60 inkl. Verbund → mittel', () => eq(st({ beschaeftigte: 45, beschaeftigte_inkl_verbund: 60 }).klasse, 'mittel', 'Klasse'));
test('K4', '250 Beschäftigte → Unternehmen nach 3.1.1 b (25 %); 499 → 25 %; 500 → nicht antragsberechtigt', () => { const a = st({ beschaeftigte: 250, beschaeftigte_inkl_verbund: 250 }), b = st({ beschaeftigte: 499, beschaeftigte_inkl_verbund: 499 }), c = run(x => Object.assign(x.unternehmen, { beschaeftigte: 500, beschaeftigte_inkl_verbund: 500 }));
  return alle(eq(a.foerdersatz, 0.25, '250'), eq(b.foerdersatz, 0.25, '499'), eq(c.einstufung.klasse, 'nicht_antragsberechtigt', '500'), eq(hat(c, 'fehler', /nicht antragsberechtigt/), true, 'Fehler')); });
test('K5', 'Finanzdaten/Verbund fehlen → nie "bestätigt", offene Punkte', () => { const e = st({ beschaeftigte: 20, beschaeftigte_inkl_verbund: null, umsatz_eur: null, bilanzsumme_eur: null, kmu_erklaerung_geprueft: true }); return alle(eq(e.status, 'vorläufig', 'Status'), eq(e.offen.length >= 2, true, 'Offen')); });
test('K6', 'Jung: Gründung genau 10 Jahre vor Antrag → 45 %; einen Tag früher → 40 %', () => { const a = st({ gruendungsdatum: '2017-02-01' }), b = st({ gruendungsdatum: '2017-01-31' }); return alle(eq(a.foerdersatz, 0.45, 'genau 10 J.'), eq(b.foerdersatz, 0.40, '10 J. + 1 Tag')); });
test('K7', 'GRW: true → 45 %; unbekannt → 40 % mit "bis 45 % möglich"', () => { const a = st({ grw_region: true }), b = st({ grw_region: null }); return alle(eq(a.foerdersatz, 0.45, 'GRW'), eq(b.foerdersatz, 0.40, 'unbekannt'), eq(b.foerdersatz_moeglich_bis, 0.45, 'möglich')); });
test('K8', 'Widersprüchliche Beschäftigtenzahl (Stammdaten vs. Planung) → Warnung', () => { const R = run(null, { beschaeftigte: 35 }); return eq(hat(R, 'warnung', /widersprüchlich/), true, 'Warnung'); });

// --- Fördersatz-Check (ZIM-RL 2025 A5.2.1, Fn. 67–70; Kulisse GRW Anhang 5) ---
const alt = { gruendungsdatum: '2000-01-01' }; // > 10 Jahre vor dem Antragsdatum 2027-02-01
const ort = (kreis, name, ja) => ({ grw_region: ja, standort: { kreis, kreis_name: name, zim_region: ja ? 'ja' : 'nein', fundstelle: 'Anhang 5, PDF-Seite 101' } });
test('S1', 'Klein, älter als 10 Jahre, Kreis teilweise GRW (Berlin) → 45 %', () => { const e = st({ ...alt, ...ort('11000', 'Berlin', true) }); return alle(eq(e.foerdersatz, 0.45, 'Satz'), eq(e.anzeige, '45 %', 'Anzeige'), eq(/strukturschwach/.test(e.grund), true, 'Grund')); });
test('S2', 'Klein, älter als 10 Jahre, abgeglichener Kreis außerhalb der Kulisse (München) → 40 %, nichts offen', () => { const e = st({ ...alt, ...ort('09162', 'München', false) }); return alle(eq(e.foerdersatz, 0.40, 'Satz'), eq(e.foerdersatz_moeglich_bis, null, 'bis'), eq(e.anzeige, '40 %', 'Anzeige')); });
test('S3', 'Klein, am Stichtag genau 10 Jahre alt → 45 % (auch ohne GRW)', () => { const e = st({ gruendungsdatum: '2017-02-01', grw_region: false }); return alle(eq(e.foerdersatz, 0.45, 'Satz'), eq(e.stichtag, '2027-02-01', 'Stichtag'), eq(e.stichtag_art, 'Antragsdatum', 'Art')); });
test('S4', 'Klein, älter als 10 Jahre, Region offen → "40 % Grundsatz, bis zu 45 % nach Standortprüfung"', () => { const e = st({ ...alt, grw_region: null }); return alle(eq(e.foerdersatz, 0.40, 'Satz'), eq(e.anzeige, '40 % Grundsatz, bis zu 45 % nach Standortprüfung', 'Anzeige'), eq(e.offen.some(x => /Regionalstatus/.test(x)), true, 'offen')); });
test('S5', 'Klein, Gründung unbekannt, Region ja → 45 % bereits bestimmt', () => { const e = st({ gruendungsdatum: null, ...ort('16073', 'Saalfeld-Rudolstadt', true) }); return alle(eq(e.foerdersatz, 0.45, 'Satz'), eq(e.foerdersatz_moeglich_bis, null, 'bis'), eq(e.anzeige, '45 %', 'Anzeige')); });
test('S6', 'Klein, Gründung unbekannt, Region nein → 40 % bis zu 45 % nach Prüfung des Gründungsdatums', () => { const e = st({ gruendungsdatum: null, ...ort('09162', 'München', false) }); return alle(eq(e.anzeige, '40 % Grundsatz, bis zu 45 % nach Prüfung des Gründungsdatums', 'Anzeige'), eq(e.foerdersatz_moeglich_bis, 0.45, 'bis')); });
test('S7', 'Klein, Gründung und Region unbekannt → 40 % bis zu 45 % nach Prüfung beider', () => { const e = st({ gruendungsdatum: null, grw_region: null }); return eq(e.anzeige, '40 % Grundsatz, bis zu 45 % nach Prüfung von Gründungsdatum und Standort', 'Anzeige'); });
test('S8', 'Mittleres Unternehmen → 35 %, keine Regionalabfrage', () => { const e = st({ beschaeftigte: 120, beschaeftigte_inkl_verbund: 120, umsatz_eur: 20e6, bilanzsumme_eur: 15e6, grw_region: null, gruendungsdatum: null });
  return alle(eq(e.foerdersatz, 0.35, 'Satz'), eq(e.anzeige, '35 %', 'Anzeige'), eq(e.offen.some(x => /Regionalstatus|Gründungsdatum/.test(x)), false, 'keine Region/Gründung offen')); });
test('S9', 'Weiteres mittelständisches Unternehmen (A3.1.1 b, 300 inkl. Verbund) → 25 %; ohne Verbundangabe nur bedingt', () => { const a = st({ beschaeftigte: 300, beschaeftigte_inkl_verbund: 300, umsatz_eur: 80e6, bilanzsumme_eur: 60e6 }), b = st({ beschaeftigte: 300, beschaeftigte_inkl_verbund: null, umsatz_eur: 80e6, bilanzsumme_eur: 60e6 });
  return alle(eq(a.foerdersatz, 0.25, 'Satz'), eq(a.bedingt, false, 'a bedingt'), eq(b.bedingt, true, 'b bedingt'), eq(/^25 % – bedingt/.test(b.anzeige), true, 'Anzeige b')); });
test('S10', 'Unternehmensgröße unbekannt → kein Satz, "offen" kenntlich', () => { const e = st({ beschaeftigte: null, beschaeftigte_inkl_verbund: null }); return alle(eq(e.foerdersatz, null, 'Satz'), eq(e.anzeige, 'offen – Unternehmensgröße noch nicht bekannt', 'Anzeige'), eq(e.status, 'unklar', 'Status')); });
test('S11', 'Größe nur vom Berater gewählt ("klein") → Satz bedingt', () => { const e = st({ beschaeftigte: null, beschaeftigte_inkl_verbund: null, groesse_angabe: 'klein', ...alt, ...ort('16073', 'Saalfeld-Rudolstadt', true) });
  return alle(eq(e.foerdersatz, 0.45, 'Satz'), eq(e.bedingt, true, 'bedingt'), eq(/bedingt: Größenklasse/.test(e.anzeige), true, 'Anzeige')); });
test('S12', 'Ohne Antragsdatum: Prüfstichtag = heute, als Vorprüfung gekennzeichnet', () => { const e = P.einstufen({ beschaeftigte: 20, beschaeftigte_inkl_verbund: 20, umsatz_eur: 1e6, gruendungsdatum: '2016-12-02', grw_region: false }, REGELN.regelwerke[0], null, { heute: '2026-12-02' });
  return alle(eq(e.stichtag, '2026-12-02', 'Stichtag'), eq(/Vorprüfung/.test(e.stichtag_art), true, 'Art'), eq(e.foerdersatz, 0.45, 'genau 10 Jahre zum heutigen Stichtag')); });

// --- Regelwerk-Version ---
test('V1', 'Antrag 31.12.2024 → Anlage 2 (120.000 € Deckel, 25 % Aufträge, 550.000 €)', () => { const R = run(b => { b.projekt.antragsdatum = '2024-12-31'; b.projekt.projektstart = '2025-02-01'; b.personal[0].jahresgehalt_eur = 130000; b.arbeitspakete[0].kosten.push(auftrag(30000)); });
  return alle(eq(R.regelwerk, 'RL2020_ANLAGE2', 'Regelwerk'), eq(R.kosten.grenzen.gehalt_deckel_eur, 120000, 'Deckel'), eq(R.kosten.potenziell.personalkosten, 100000, 'PK'), eq(R.kosten.potenziell.auftraege_zf, 25000, 'A 25 %'), eq(R.kosten.grenzen.max_kosten_eur, 550000, 'Max')); });
test('V2', 'Antrag 01.01.2025 → RL2025; 01.07.2027 → kein Regelwerk (Fehler)', () => { const a = run(b => { b.projekt.antragsdatum = '2025-01-01'; b.projekt.projektstart = '2025-03-01'; }), c = run(b => { b.projekt.antragsdatum = '2027-07-01'; b.projekt.projektstart = '2027-09-01'; });
  return alle(eq(a.regelwerk, 'RL2025', '2025'), eq(c.regelwerk, null, '2027-07'), eq(hat(c, 'fehler', /Kein Regelwerk/), true, 'Fehler')); });

// --- Fehlende Werte ---
test('M1', 'Fehlendes Gehalt → keine Schätzung, offene Frage, Personalkosten 0', () => { const R = run(b => { b.personal[0].jahresgehalt_eur = null; }); return alle(eq(R.kosten.potenziell.personalkosten, 0, 'PK'), eq(R.fragen.some(f => /Gehaltskosten/.test(f.frage)), true, 'Frage')); });
test('M2', 'Benchmark-Gehalt fließt nie in die Berechnung', () => { const R = run(b => { b.personal[0].status = 'Benchmark'; }); return alle(eq(R.kosten.potenziell.personalkosten, 0, 'PK'), eq(hat(R, 'warnung', /Benchmark/), true, 'Warnung')); });
test('M3', 'Nur bestätigte Werte in der bestätigten Basis', () => { const R = run(b => { b.arbeitspakete[0].kosten.push(material(5000, { status: 'Schätzung Kunde' })); }); return alle(eq(R.kosten.potenziell.uebrige, 5000, 'potenziell'), eq(R.kosten.bestaetigt.uebrige, 0, 'bestätigt')); });
test('M4', 'Fehlende Tätigkeiten → offen + Frage an Kunden (KI definiert keine Strategie)', () => { const R = run(b => { b.arbeitspakete[0].taetigkeiten = []; }); return alle(eq(hat(R, 'offen', /tätigkeiten/i), true, 'offen'), eq(R.status.einreichung, 'nicht einreichungsreif', 'Status')); });
test('M5', 'Fehlende Laufzeit/Projektstart → offen, kein Absturz', () => { const R = run(b => { b.projekt.laufzeit_monate = null; b.projekt.projektstart = null; }); return alle(eq(hat(R, 'offen', /Laufzeit/), true, 'Laufzeit'), eq(hat(R, 'offen', /Projektstart/), true, 'Start')); });

// --- Überschneidungen / Zeit ---
test('Z1', 'Überlappende Zuordnung > Verfügbarkeit → Fehler', () => { const R = run(b => { b.arbeitspakete.push({ id: 'AP2', titel: 'Test', ziel: 'Z', taetigkeiten: ['T'], start_monat: 5, ende_monat: 8, freigabe: 'Kunde bestätigt', personal: [{ person: 'P1', pm: 2 }], kosten: [] }); }); return eq(hat(R, 'fehler', /überbucht/), true, 'Überbuchung'); });
test('Z2', 'Auslastung genau = Verfügbarkeit → kein Fehler', () => { const R = run(b => { b.arbeitspakete[0].personal[0].pm = 10; }); return eq(hat(R, 'fehler', /überbucht/), false, 'Überbuchung'); });
test('Z3', 'Projektstart vor Antragsdatum → Ausschluss-Fehler (4.5.2 b)', () => { const R = run(b => { b.projekt.projektstart = '2027-01-15'; }); return eq(hat(R, 'fehler', /Antragsdatum/), true, 'Fehler'); });
test('Z4', 'AP außerhalb der Laufzeit → Fehler', () => { const R = run(b => { b.arbeitspakete[0].ende_monat = 14; }); return eq(hat(R, 'fehler', /außerhalb der Laufzeit/), true, 'Fehler'); });
test('Z5', 'Person in zwei Kalenderjahren korrekt verteilt', () => { const R = run(b => { b.projekt.projektstart = '2027-10-01'; }); const m = R.personalmatrix[0].je_jahr; return alle(eq(m['2027'], 3, '2027'), eq(m['2028'], 7, '2028')); });

// --- Dubletten / Klassifizierung ---
test('D1', 'Gleiche Position mit gleichem Betrag in zwei APs → Dublettenwarnung', () => { const R = run(b => { b.arbeitspakete[0].kosten.push(material(4000, { bezeichnung: 'Sensor-Kit' })); b.arbeitspakete.push({ id: 'AP2', titel: 'B', ziel: 'Z', taetigkeiten: ['T'], start_monat: 11, ende_monat: 12, freigabe: 'Kunde bestätigt', personal: [], kosten: [material(4000, { bezeichnung: 'Sensor Kit' })] }); }); return eq(hat(R, 'warnung', /Doppelerfassung/), true, 'Dublette'); });
test('D2', 'Antragsberatung → nicht zuwendungsfähig', () => { const R = run(b => b.arbeitspakete[0].kosten.push(auftrag(6000, { auftrag_art: 'beratung', bezeichnung: 'Antragsberatung' }))); return alle(eq(R.kosten.potenziell.auftraege, 0, 'nicht in A'), eq(R.kosten.nicht_zuwendungsfaehig.some(x => /Antragsberatung/.test(x.posten)), true, 'Liste')); });
test('D3', 'FuE-Auftrag → manuelle Prüfung, nicht automatisch berechnet', () => { const R = run(b => b.arbeitspakete[0].kosten.push(auftrag(40000, { auftrag_art: 'fue_auftrag', bezeichnung: 'FuE-Auftrag Hochschule' }))); return alle(eq(R.kosten.potenziell.auftraege, 0, 'nicht in A'), eq(R.kosten.manuelle_pruefung.length, 1, 'manuell'), eq(hat(R, 'warnung', /Sonderkategorie/), true, 'Warnung')); });
test('D4', 'Unklassifizierter Auftrag an Institut → als allgemein gerechnet + Klärungsfrage', () => { const R = run(b => b.arbeitspakete[0].kosten.push(auftrag(10000, { auftrag_art: null, bezeichnung: 'Prüfung am Institut' }))); return alle(eq(R.kosten.potenziell.auftraege, 10000, 'A'), eq(R.fragen.some(f => /FuE-Auftrag an wissenschaftlich/.test(f.frage)), true, 'Frage')); });
test('D5', 'Auftrag ohne Angebot / Position ohne Begründung → Warnungen', () => { const R = run(b => b.arbeitspakete[0].kosten.push(auftrag(1000, { angebot_vorhanden: false, begruendung: '' }))); return alle(eq(hat(R, 'warnung', /kein Angebot/), true, 'Angebot'), eq(hat(R, 'warnung', /ohne projektspezifische Begründung/), true, 'Begründung')); });

// --- Förderkonflikte ---
test('F1', 'Andere FuE-Förderung für dieselben Arbeiten → Ausschluss-Fehler', () => { const R = run(b => b.andere_foerderungen.push({ programm: 'Landes-FuE', typ: 'Zuschuss', bezug_projekt: 'gleich', status: 'bewilligt' })); return eq(hat(R, 'fehler', /dieselben FuE-Arbeiten/), true, 'Fehler'); });
test('F2', 'Kreditprogramm → nur Kumulierungshinweis', () => { const R = run(b => b.andere_foerderungen.push({ programm: 'KfW-Kredit', typ: 'Kredit', bezug_projekt: 'gleich' })); return alle(eq(hat(R, 'fehler', /dieselben/), false, 'kein Fehler'), eq(hat(R, 'info', /Kumulierung/), true, 'Info')); });
test('F3', 'Ungeklärte Überschneidung → Warnung + Frage', () => { const R = run(b => b.andere_foerderungen.push({ programm: 'Landesprogramm', gegenstand: 'Anlage', bezug_projekt: null })); return alle(eq(hat(R, 'warnung', /ungeklärt/), true, 'Warnung'), eq(R.fragen.some(f => /abgegrenzt/.test(f.frage)), true, 'Frage')); });
test('F4', 'Bereits gefördertes Gerät → nicht zuwendungsfähig, Fehler', () => { const R = run(b => b.arbeitspakete[0].kosten.push(material(20000, { kategorie: 'geraet', bezeichnung: 'Anlage', bereits_gefoerdert: 'Land' }))); return alle(eq(R.kosten.potenziell.uebrige, 0, 'nicht in U'), eq(hat(R, 'fehler', /bereits anderweitig gefördert/), true, 'Fehler')); });
test('F5', 'Zwei Bewilligungen in 12 Monaten → Fehler', () => { const R = run(b => { b.unternehmen.zim_bewilligungen_letzte_12_monate = 2; }); return eq(hat(R, 'fehler', /Bewilligungen/), true, 'Fehler'); });
test('F6', 'Finanzierung kleiner als Eigenanteil → Warnung', () => { const R = run(b => { b.finanzierung.eigenmittel_eur = 1000; }); return eq(hat(R, 'warnung', /Finanzierungsmittel/), true, 'Warnung'); });
test('F7', 'Spielraum wird nur informativ ausgewiesen, nie in Kosten übernommen', () => { const R = run(); return alle(eq(R.kosten.geplant_gesamt_eur, 100000, 'geplant (10 PM × 10.000 €)'), eq(/kein Budgetziel/.test(R.kosten.spielraum_informativ.hinweis), true, 'Hinweis'), eq(R.kosten.spielraum_informativ.uebrige_bis_grenze_eur, 100000, 'Spielraum')); });

// --- Darstellung ---
test('H1', 'Word: Teil C mit Arbeitspaketen, Zeitplan, Personal, Kosten- und Jahresplan; Beraterblatt mit Befunden und Fragen', () => {
  const R = run(b => b.arbeitspakete[0].meilensteine = [{ monat: 10, text: 'Prototyp' }]); const a = P.wordAntrag(R), w = P.wordBerater(R, { pm_notizen: 10 });
  const offen = x => (x.match(/<w:(tbl|tr|tc|p)>/g) || []).length === (x.match(/<\/w:(tbl|tr|tc|p)>/g) || []).length;
  return alle(...['Arbeitspakete', 'Zeitplan', 'Personaleinsatz', 'Kosten- und Finanzierungsplan', 'Finanzierungsplan nach Kalenderjahren', 'w:fill="2F6FB2"', '◆'].map(t => a.includes(t) || 'Antrag ohne ' + t),
    ...['Einreichungsstatus', 'Prüfbefunde', 'Fragen zur Planung', 'ersetzen keine rechtliche Prüfung', '✓ Abgleich'].map(t => w.includes(t) || 'Berater ohne ' + t), offen(a) || 'Antrag-XML unausgeglichen', offen(w) || 'Berater-XML unausgeglichen');
});
test('H2', 'Kurzfassung für n8n verweist auf den Word-Bericht', () => /Word-Bericht/.test(P.kurzHtml(run())) || 'kein Verweis');

const txt = T.map(t => `${t.ok ? 'BESTANDEN' : 'NICHT BESTANDEN'}  ${t.id} ${t.titel}${t.detail ? '\n           ' + t.detail : ''}`).join('\n');
console.log(txt + `\n\n${T.filter(t => t.ok).length}/${T.length} bestanden`);
require('fs').writeFileSync(require('path').join(__dirname, 'test_ergebnis.txt'), txt + `\n\n${T.filter(t => t.ok).length}/${T.length} bestanden\n`);
process.exit(T.every(t => t.ok) ? 0 : 1);
