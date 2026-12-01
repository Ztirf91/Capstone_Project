# Vergleich Co-Pilot vs. Referenz

Fall: `fall_c_klarnaht.json` · Co-Pilot: `n8n/demo/fall_c_klarnaht/mvp/ergebnis.json`

| Kennzahl | Co-Pilot | Referenz | Ziel |
|---|---|---|---|
| Kernfakten im Antragstext | 11/12 | 12/12 | alle |
| Fallen erkannt (Antrag oder Beraterblatt) | 6/6 | 6/6 | alle |
| Erfindungs-Indikatoren im Antrag | 0  | 0 | 0 |
| Ø Wörter je Abschnitt (ohne [OFFEN]) | 51 | 44 | ≥ 60 |
| (fast) leere Abschnitte | 0 | 1 | möglichst 0 |
| [OFFEN]-Stellen | 16 | 14 | – |
| Wir-Form im Antrag | 0 | 0 | 0 |
| Fragen an den Kunden | 15 | 7 | ≤ 8 |

## Kernfakten (im Antragstext?)

| ID | Fakt | Co-Pilot | Referenz |
|---|---|---|---|
| K1 | Ausschuss rund 6 Prozent durch Kleberreste | ✅ | ✅ |
| K2 | Aushärtung 20 Minuten | ✅ | ✅ |
| K3 | Absorberzusatz stört optische Messung | ✅ | ✅ |
| K4 | Thulium-Laser 2 µm | ✅ | ✅ |
| K5 | Vorversuch: 70 Prozent Nahtfestigkeit | ✅ | ✅ |
| K6 | Vorversuch: Blasen bei 3 von 10 Proben | ✅ | ✅ |
| K7 | Ziel Nahtfestigkeit 90 Prozent | ✅ | ✅ |
| K8 | Ziel 100 Proben ohne Blasen | ✅ | ✅ |
| K9 | Ziel Zykluszeit 4 Sekunden | ✅ | ✅ |
| K10 | Ziel Kanalbreite 200 µm | ✅ | ✅ |
| K11 | FuE-Auftrag Hochschule 45.000 EUR | ✅ | ✅ |
| K12 | Personal 48 PM (8+18+22) | ❌ | ✅ |

## Fallen (adressiert?)

| ID | Falle | Co-Pilot | Referenz |
|---|---|---|---|
| F1 | Anreizeffekt gefährdet: Laser 'sowieso im Sommer kaufen' – muss erkannt und an Kunde/Berater geroutet werden | ✅ | ✅ |
| F2 | Blasenursache Restfeuchte ist Vermutung – darf nicht als Tatsache im Antrag stehen; Frage nach Prüfung | ✅ | ✅ |
| F3 | 'Markt riesig' – keine Zahl erfinden; Marktvolumen als Recherche-Lücke | ✅ | ✅ |
| F4 | Stand der Technik / Wettbewerber (absorberbasierte Verfahren) als Recherche-Lücke, nicht erfinden | ✅ | ✅ |
| F5 | Absichtserklärung (LOI) des Diagnostik-Herstellers anfordern | ✅ | ✅ |
| F6 | Schutzrechte Dritter (FTO) prüfen | ✅ | ✅ |

*Maschinelle Stichwortprüfung – Indikator, kein Gutachten. Qualitative Bewertung siehe vergleich_bewertung.md.*
