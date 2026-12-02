# Fördersatz-Check ZIM-FuE-Einzelprojekt

Ermittelt den **voraussichtlichen Förderhöchstsatz** aus Unternehmensgröße, Gründungsdatum und Standort. Er ist in die App integriert (Projektplanung → Reiter „Fördersatz“) und in die Kostenrechnung (`planung/planung.js`, Funktion `einstufen`).

## Regeln (ZIM-Richtlinie 2025, A3.1.1 und A5.2.1 mit Fn. 67–70)

| Unternehmen | Satz | Bedingung |
|---|---|---|
| klein, Gründung ≤ 10 Jahre | 45 % | Fn. 69 – genau zehn Jahre zählen noch |
| klein, strukturschwache Region | 45 % | Fn. 68 – Kreis ganz oder teilweise im GRW-Fördergebiet |
| übriges kleines Unternehmen | 40 % | |
| mittleres Unternehmen | 35 % | Standort und Alter ohne Einfluss |
| weiteres mittelständisches Unternehmen (A3.1.1 b) | 25 % | < 500 Beschäftigte inkl. verbundener/Partnerunternehmen zum Zeitpunkt der Antragstellung |

- Die beiden 45-%-Gründe sind Alternativen; jeder bestätigte Grund genügt.
- Offene Angaben werden ausgewiesen: „40 % Grundsatz, bis zu 45 % nach Standortprüfung“ (bzw. „… nach Prüfung des Gründungsdatums“ / „… von Gründungsdatum und Standort“).
- Größe unbekannt → kein Satz, „offen – Unternehmensgröße noch nicht bekannt“. Vom Berater gewählte Größe ohne KMU-Rohdaten und 25 % ohne Verbundangabe → nur **bedingt**.
- **Prüfstichtag:** Antragsdatum. Fehlt es, Vorprüfung zum heutigen Datum (im Ergebnis gekennzeichnet). Die Richtlinie nennt für „jung“ (Fn. 69) keinen ausdrücklichen Stichtag; angesetzt wird – wie bei A3.1.1 b – der Zeitpunkt der Antragstellung. Vor Einreichung mit dem Projektträger abstimmen.

## Daten (`import_foerdergebiet.py` → `kreise_zim.json`, `gemeinden.json`, `plz_kreis.json`, `import_bericht.md`)

- **Fördergebiet:** GRW-Koordinierungsrahmen ab Januar 2026, **Anhang 5** „Regionalfördergebiet 1. Januar 2022 bis 31. Dezember 2027“ (PDF-Seiten 87–101). Die ZIM-RL verweist in Fn. 68 noch auf „Anhang 10“ – in dieser GRW-Fassung steht die Liste in Anhang 5. 191 Kreiseinträge übertragen, jeder mit PDF-Seite; Abgleich mit dem PDF-Text und mit Destatis ohne ungeklärte Einträge.
- **Kreise/Gemeinden:** Destatis GV-ISys, Gebietsstand 30.06.2026 (401 Kreise, 10.943 Gemeinden). Kreisschlüssel fünfstellig als String.
- **Ergebnis:** 190 Kreise „ja“, 211 „nein“. „Nein“ ist zulässig, weil Anhang 5 die Kulisse für alle Länder abschließend auflistet (Baden-Württemberg und Hamburg ohne Gebiete).
- **Gebietsänderung:** Eisenach (im Anhang noch kreisfreie Stadt) gehört seit 01.07.2021 zum Wartburgkreis (16063, ebenfalls „ja“).
- **Gültigkeit:** Für Stichtage außerhalb 01.01.2022–31.12.2027 oder unbekannte Kreise gibt der Check „ungeklärt“ aus, bis ein Folgedatensatz importiert ist.
- **PLZ → Kreis:** GeoNames Postal Codes DE (CC BY 4.0) plus Verwaltungs-PLZ aus Destatis; nur Kreisschlüssel, die bei Destatis existieren. 10.845 PLZ, davon 180 in mehreren Kreisen.

## Ablauf Standort

1. PLZ (fünfstellig, führende Null bleibt erhalten) + Ort → Kreis. Eindeutig, wenn alle passenden Orte im selben Kreis liegen.
2. **Eindeutiger PLZ-Treffer = nur Vorschlag.** Die App zeigt die passende amtliche Gemeinde (Name = Ort zuerst) zur Bestätigung. Erst die bestätigte Gemeinde wirkt auf den Fördersatz; bis dahin gilt der Standort als offen („40 % Grundsatz, bis zu 45 % nach Standortprüfung“). Gespeichert werden Gemeindeschlüssel (AGS), Kreis und Bestätigungsdatum; ändert sich die PLZ, ist erneut zu bestätigen.
3. PLZ in mehreren Kreisen oder ohne Treffer → **Auswahl der amtlichen Gemeinde** (Destatis), eingeschränkt auf die betroffenen Kreise bzw. per Namenssuche; die Auswahl ist die Bestätigung. Dieser Weg funktioniert immer, auch ohne PLZ-Datensatz.

## Datenlücken

- GeoNames ist **kein amtlicher** PLZ-Datensatz: Großkunden- und Postfach-PLZ sowie neu vergebene PLZ können fehlen. Solche Standorte werden über die Gemeindeauswahl geprüft.
- PLZ, die Kreisgrenzen schneiden (180 Fälle), sind ohne Adresse nicht eindeutig → Gemeindeauswahl. Ein Adress-Geokodierer (z. B. BKG-Dienst) ist nicht eingebunden; Zugang und Lizenz wären vorher zu klären.
- Teilgebiete innerhalb eines Kreises (Ortsteile, Verkehrszellen, Straßen) sind für ZIM unerheblich und werden nicht ausgewertet.

## Tests

- `node n8n/planung/test_planung.js` – u. a. S1–S12 (Fördersätze, Stichtag, offene und bedingte Fälle)
- `python n8n/app/test_foerdergebiet.py` – P1–P6 (PLZ, führende Null, mehrdeutig, Fallback Gemeinde), R1–R7 (Regionalstatus, Gültigkeit, Vollständigkeit), B1–B3 (Gemeindevorschlag, nur bestätigter Standort zählt)
