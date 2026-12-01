# Projektplanung & Förderkalkulation (PoC, Stand 01.12.2026)

Erweiterung des ZIM-Co-Piloten um Arbeitspaket-, Personal-, Kosten- und Förderplanung.
**Ziel:** alle *legitimen* zuwendungsfähigen Kosten erfassen – realistisch, regelkonform, nachvollziehbar, mit menschlicher Freigabe.
**Nicht-Ziel:** Die KI legt keine FuE-Strategie fest, erfindet keine Kosten und erhöht kein Budget. Spielraum bis zu Grenzen ist **Information, kein Budgetziel**.

## Bausteine

| Datei | Inhalt |
|---|---|
| `knowledge/program/zim_foerderregeln.json` | zentrale, versionierte Regeln mit Fundstelle + Wortlaut; RL 2025 und Anlage 2 (Altanträge) **getrennt** |
| `planung/planung.js` | deterministisches Modul: Einstufung, Kosten, Grenzen, Prüfungen, Fragen, Jahresplan, Zeitplan; Ausgabe als Word-Tabellen |
| `planung/test_planung.js` | 44 Tests (Grenzwerte, fehlende Werte, Überschneidungen, Dubletten, Förderkonflikte, Word-Ausgabe) |
| `knowledge/projektwissen/fall_b_faserkreis_planung.json` | **synthetische** Planungsdaten FaserKreis, getrennt von den Notizen |
| `checks.js` / `build_workflow.py` | Modul wird in den Code-Knoten eingebettet; Formularfeld `planung_json`; Ausgabe `planung` im JSON, Darstellung im **Word-Bericht** |
| `demo/fall_b_faserkreis_runde2_mit_planung/` | Beispiel: gespeicherte KI-Antworten Fall B Runde 2 + synthetische Planung → Word-Datei |

```
node n8n/planung/test_planung.js
python n8n/run_copilot.py --fall n8n/knowledge/projektwissen/fall_b_faserkreis.json --planung n8n/knowledge/projektwissen/fall_b_faserkreis_planung.json
python n8n/build_workflow.py   # danach workflow.json in n8n neu importieren
```

## Darstellung: nur im Word-Bericht

Kein eigenes Dashboard. Die Planung erscheint in der bestehenden Word-Datei als normale, bearbeitbare Tabellen:

- **Teil C (Antrag):** Arbeitspakete (Ziel, Tätigkeiten des Unternehmens, Zeitraum, PM, Meilensteine), Zeitplan als Tabelle mit farbigen Monatszellen und ◆-Meilensteinen, Personaleinsatz je Kalenderjahr, Kosten- und Finanzierungsplan, Finanzierungsplan nach Jahren. Offene Werte gelb `[OFFEN]`.
- **Beraterblatt (gleiche Datei, nicht einreichen):** Einreichungsstatus vs. rechnerische Förderfähigkeit, Kennzahlen (potenziell vs. bestätigt), Einstufung, PM-Abgleich Notizen ↔ Planung, nicht zuwendungsfähige Posten, farbige Prüfbefunde mit Fundstelle, Fragen nach Priorität, möglicherweise übersehene Kosten, Spielraum (informativ), fehlende Unterlagen, Annahmen.
- **n8n-Ergebnisseite:** nur eine Kurzfassung mit Verweis auf den Word-Bericht.

Ohne Planungsdaten bleibt Teil C wie bisher (Personenmonate aus den Notizen). Der Berater ändert den ersten Wurf direkt in Word; Word rechnet nicht nach – für eine neu gerechnete Fassung die Planungsdaten anpassen und neu laufen lassen.

## Regulatorische Quellen (Status 01.12.2026)

| Quelle | Status | Verwendung |
|---|---|---|
| ZIM-Richtlinie 2025 (PDF), Nr. 3.1.1, 4.5.2, 5.2.1, 5.3.1, 5.4.1, 6.1.1, 7, 8 | **verifiziert** (Volltext ausgewertet) | alle Rechenregeln |
| Anlage 2 der RL 2025 (Altanträge, Basis RL 2020) | **verifiziert** | eigenes Regelwerk: 120.000 € Gehalt, 25 % Aufträge, 550.000 € |
| AGVO Art. 25, Anhang I | nicht abrufbar (EUR-Lex leer) | nur Prüfhinweise, keine Berechnung |
| zim.de: Kosten EP, Dossier EP, FAQ FuE, FAQ FZD | nicht abrufbar (Bot-Schutz, nicht umgangen) | keine Inhalte übernommen |
| ZIM-Berechnungshinweise (RL Fn. 36) | nicht abrufbar | übrige Kosten + produktive Stunden nur **vorläufig** |

Die nicht abrufbaren Quellen bitte im Browser öffnen und Befunde in `zim_foerderregeln.json` nachtragen (Version erhöhen).

## Regeln (RL 2025, Einzelprojekt)

- Fördersätze (Nr. 5.2.1): kleine in GRW-Region 45 %, kleine junge (≤ 10 J.) 45 %, kleine 40 %, mittlere 35 %, nach 3.1.1 b (< 500 Beschäftigte inkl. Verbund) 25 %.
- Größenklasse: Beschäftigte **und** Umsatz *oder* Bilanzsumme (klein < 50 / ≤ 10 Mio.; mittel < 250 / ≤ 50 Mio. Umsatz bzw. ≤ 43 Mio. Bilanz), inkl. verbundener/Partnerunternehmen. Nie allein nach Köpfen.
- Höchstens 690.000 € zuwendungsfähige Kosten (Nr. 5.4.1); höchstens 2 Bewilligungen in 12 Monaten.
- Personal: Gehaltskosten bis 150.000 € je Person und Jahr (Nr. 5.3.1 a); GF/Inhaber nur wie vergleichbare leitende Mitarbeiter.
- Aufträge an Dritte bis 35 % der Personaleinzelkosten (Nr. 5.3.1 b).
- Übrige Kosten bis 100 % der Personalkosten (Nr. 5.3.1 c) – **Obergrenze, keine Pauschale**; nur geplante Einzelpositionen.
- FuE-Aufträge an wissenschaftliche Dritte / zeitweilige Personalaufnahme: Sonderkategorie → **manuelle Prüfung**, nicht berechnet.
- Beratung für Antragstellung/Administration nicht förderfähig.
- Ausschluss: Doppelförderung derselben FuE-Arbeiten (Nr. 4.5.2 a), Beginn vor bestätigtem Antragseingang (Nr. 4.5.2 b).

## Was Code macht, was KI macht

| Code (deterministisch) | KI (bestehende Agenten) | Mensch |
|---|---|---|
| alle Zahlen, Grenzen, Deckel, Fördersatz, Kapazität, Dubletten, Fristen, Status | (geplant) Klassifizierung von Aufträgen, semantische Abgrenzung zu anderen Förderungen, Erklärtexte | bestätigt Einstufung, GRW, KMU-Erklärung, Arbeitspakete, Kosten; entscheidet Sonderfälle |

Im PoC ist **nur der Code-Teil** umgesetzt; Klassifizierungsfragen gehen als Fragen an den Berater (z. B. „Prüfauftrag an Institut: FuE-Auftrag oder allgemeiner Auftrag?“).

## Kostenstufen

1. **Geplante Projektkosten** – alles, was der Kunde plant (auch nicht zuwendungsfähige Teile).
2. **Potenziell zuwendungsfähig** – Werte „bestätigt“ + „Schätzung Kunde“, nach Grenzen und Deckel.
3. **Bestätigte Kostenbasis** – nur Werte mit Status „bestätigt“.
4. Fördersatz → **Zuwendung** (bei offenem GRW/Jung-Status als Spanne).
5. **Eigenanteil / Restfinanzierung** = geplant − Zuwendung.
6. **Nicht zuwendungsfähig** – mit Grund und Fundstelle.
7. **Spielraum** bis zu den Grenzen – nur informativ.

„Benchmark“-Werte fließen nie in eine Rechnung (nur Plausibilität).

## Annahmen (in der Regel-Datei, je mit Status)

AN1 Kosten/PM = gedeckelte Jahres-Gehaltskosten ÷ 12 · AN2 Deckel inkl. AG-Anteil (konservativ) · AN3 gleichmäßige Verteilung · AN4 Kapazität = Verfügbarkeit · AN5 GRW nur nach Bestätigung · AN6 Einstufung ohne Verbund/Finanzdaten vorläufig · AN7 Geräte nur anteilige Abschreibung (vorläufig) · AN8 Benchmark nie gerechnet · AN9 unklassifizierte Aufträge als allgemeine Aufträge.

## Ergebnis Testfall FaserKreis (synthetisch)

Geplant 410.900 € · potenziell zuwendungsfähig 380.900 € (bestätigt 128.800 €) · Zuwendung 152.360–171.405 € (40 %, 45 % bei GRW) · Eigenanteil 258.540 €.
Gefunden: 3 Überbuchungen (AP-Überlappung M6–8 und M12–16 bei gleichmäßiger Verteilung), Laboranlage aus Landesprogramm (Doppelförderung), ungeklärter Institutsauftrag, fehlende AP2-Tätigkeiten, Finanzierung des Eigenanteils offen → **nicht einreichungsreif**.

## Offene Punkte / Grenzen

- AGVO Art. 25 Abs. 3 und ZIM-Berechnungshinweise verifizieren → dann übrige Kosten und Geräte von „vorläufig“ auf „verifiziert“.
- KMU-Verbundrechnung (Anhang I Art. 3) nicht implementiert – Eingabe „inkl. Verbund“ durch Berater.
- GRW-Liste nicht hinterlegt – Berater bestätigt.
- Jahresarbeitseinheiten (AGVO) statt Kopfzahl nicht unterschieden.
- Sonderkategorien (FuE-Aufträge, Personalaufnahme, Unternehmer ohne Gehalt) nur markiert.
- Kooperationsprojekte, Durchführbarkeitsstudien, Netzwerke nicht abgedeckt.
- Eingabe in n8n vorerst als JSON-Feld; ein Formular-UI wäre der nächste Schritt.
- KI-Klassifizierung (Aufträge, Abgrenzung andere Förderung) noch nicht angebunden.
- Kein Ersatz für rechtliche Prüfung; Status trennt **Einreichung** von **rechnerischer Förderfähigkeit**.
