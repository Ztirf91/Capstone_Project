# n8n-Formular: Fall B FaserKreis – Runde 2 mit Projektplanung (SYNTHETISCH)

Alle Daten sind **fiktiv**. Feld für Feld in das n8n-Formular „ZIM-Antrags-Co-Pilot“ kopieren.
Erwartung: Word-Datei mit Planungstabellen in Teil C und Planungsprüfung im Beraterblatt; auf der Ergebnisseite eine Kurzzeile „Projektplanung (Code)“.
Vergleich: `demo/fall_b_faserkreis_runde2_mit_planung/Antragsentwurf_Demo.docx` (lokal erzeugt; KI-Text kann abweichen, die Planungszahlen müssen gleich sein:
geplant 410.900 € · zuwendungsfähig 380.900 € · Zuwendung 152.360–171.405 € · Eigenanteil 258.540 € · 4 Fehler, 5 Warnungen, 4 offen).

| Feld | Wert |
|---|---|
| Firma | FaserKreis GmbH (fiktiv) |
| Standort | Rudolstadt |
| Beschäftigte | 22 |
| Geplante Projektkosten | **leer lassen** (siehe Hinweis unten) |
| Ø Personalkosten je PM | leer lassen (Gehälter stehen in der Planung) |
| Geplantes Antragsdatum | 2027-02-20 |
| Geplanter Projektstart | 2027-04-15 |
| Laufzeit (Monate) | 24 |
| Welche Unterlagen liegen schon vor? | nur „Handelsregisterauszug oder Gewerbeanmeldung“ ankreuzen |

Hinweis: Im Testfall steht „geplante Kosten 580.000 €“ (Schätzung aus dem Erstgespräch), die Planung ergibt 410.900 €. Für diesen Lauf leer lassen, damit nur die Planung zählt. (Der Widerspruch wird heute noch nicht automatisch gemeldet – siehe offene Punkte.)

## Gesprächsnotizen
```
Erstgespräch 24.11.2026 mit Fr. Wendt (GF), ca. 45 min.

- FaserKreis recycelt Verbundwerkstoffe. Ausgediente Rotorblätter von Windkraftanlagen enthalten carbonfaserverstärkte Gurte, die heute meist geschreddert oder verbrannt werden.
- Ziel: Carbonfasern aus Rotorblattgurten zurückgewinnen, mit mindestens 80 Prozent der ursprünglichen Zugfestigkeit, Durchsatz 50 kg pro Stunde.
- Fr. Wendt: "Nach unserer Recherche gibt es weltweit nichts Vergleichbares, wir wären die Ersten."
- Verfahren: zweistufige Pyrolyse mit anschließender Oxidation der Restmatrix.
- Fr. Wendt: "Das technische Risiko ist gering, wir setzen auf bewährte Pyrolyse-Technik."
- Laborversuche im Sommer: Fasern zurückgewonnen, Festigkeit noch nicht gemessen.
- Markt: Rückbauunternehmen und Hersteller von Faserverbundbauteilen. Ziel ab 2030: 1.000 Tonnen pro Jahr.
- Für die Laboranlage wurde im Herbst bereits eine Förderung aus einem Landesprogramm beantragt.
- Eigenanteil über Gesellschafterdarlehen.
```

## Unterlagen
```
Kurzbeschreibung Technikum
Arbeitspakete AP1 Laborversuche (Monat 1–8), AP2 Technikumsanlage (Monat 6–16), AP3 Faserprüfung (Monat 12–20), AP4 Optimierung (Monat 18–24).
Personal: Fr. Wendt 6 Personenmonate, Verfahrenstechniker 24 Personenmonate, Laborant 18 Personenmonate.
Prüfaufträge an ein Institut: ca. 50.000 EUR.
```

## Runde 2 – Kundenantworten (N2)
```
F_messwert: In den Sommerversuchen wurde die Zugfestigkeit noch nicht gemessen; geplante Methode ist Zugversuch nach DIN EN ISO 527 an 10 Proben, Bezug: Ausgangsfaser aus demselben Gurt.
F_risiko: Offen ist vor allem das Temperatur- und Oxidationsfenster für Carbonfasern aus Rotorblattgurten bei Skalierung auf 50 kg/h; Labor-Pyrolyse an Kleinstmengen lief, Technikumsfenster ist unklar.
F_anreiz: Ohne ZIM würden wir die Technikumsanlage um 12–18 Monate verschieben und nur Laborversuche fortsetzen; die 50 kg/h-Linie und die Institutsprüfungen entfielen vorerst.
F_landes: Landesförderung betrifft nur die Anschaffung der Laboranlage (Invest), nicht die FuE-Arbeitspakete AP1–AP4 dieses ZIM-Vorhabens; Kosten und Leistungen sind getrennt.
F_abnehmer: Zwei Rückbauunternehmen haben Interesse an Mustermengen signalisiert; LOIs sind für Q3 2027 geplant. Vertrieb über Direktansprache und Messe JEC.
```

## Gate B – freigegebene SdT-/Markt-Zeilen (R1)
```
Freigegebene Recherche Gate B (Demo, Beraterübernahme – fiktive Vergleichszeilen für Qualitäts-Demo):
Vergleichsansatz einstufige Pyrolyse von CFK-Produktionsabfällen: öffentlich genannte Restfestigkeit der zurückgewonnenen Faser oft unter 70 Prozent der Ausgangsfaser.
Vergleichsansatz Schreddern und energetische Verwertung von Rotorblattgurten: keine stoffliche Rückgewinnung von Carbonfasern mit definiertem Festigkeitsziel.
Markt-/Bedarfshinweis: Rückbau von Windenergieanlagen erzeugt wachsende Mengen faserhaltiger Gurte; stoffliche Verwertung gilt in Fachliteratur als offene Lücke gegenüber Verbrennung und Deponierung.
Zielabgrenzung FaserKreis: mindestens 80 Prozent der ursprünglichen Zugfestigkeit bei 50 kg pro Stunde Durchsatz gegenüber den genannten Vergleichslinien.
```

## Projektplanung (planung_json) – eine Zeile, komplett kopieren
```
{"hinweis":"SYNTHETISCHE Testdaten (fiktiv)","projekt":{"antragsdatum":"2027-02-20","projektstart":"2027-04-15","laufzeit_monate":24},"unternehmen":{"beschaeftigte":22,"beschaeftigte_inkl_verbund":null,"umsatz_eur":3400000,"bilanzsumme_eur":2100000,"gruendungsdatum":"2014-05-01","sitz":"Rudolstadt","landkreis":"Saalfeld-Rudolstadt","grw_region":null,"zim_bewilligungen_letzte_12_monate":0,"kmu_erklaerung_geprueft":false,"wert_status":"Schätzung Kunde (synthetisch)"},"personal":[{"id":"P1","rolle":"Geschäftsführerin (Fr. Wendt)","ist_geschaeftsfuehrung":true,"jahresgehalt_eur":96000,"ag_beitraege_eur":null,"status":"Schätzung Kunde","verfuegbarkeit_pm_pro_monat":0.3,"produktive_jahresstunden":1600,"benchmark_jahresgehalt_eur":90000},{"id":"P2","rolle":"Verfahrenstechniker/in","jahresgehalt_eur":62000,"ag_beitraege_eur":12400,"status":"bestätigt","verfuegbarkeit_pm_pro_monat":1.0,"produktive_jahresstunden":1600},{"id":"P3","rolle":"Laborant/in","jahresgehalt_eur":42000,"ag_beitraege_eur":8400,"status":"bestätigt","verfuegbarkeit_pm_pro_monat":1.0,"produktive_jahresstunden":1600}],"arbeitspakete":[{"id":"AP1","titel":"Laborversuche","start_monat":1,"ende_monat":8,"ziel":"Prozessfenster der zweistufigen Pyrolyse mit Oxidation im Labormaßstab bestimmen","taetigkeiten":["Pyrolyseversuche an Gurtproben","Oxidation der Restmatrix","Faserentnahme für Prüfung"],"meilensteine":[{"monat":8,"text":"Prozessfenster Labor festgelegt"}],"ergebnisse":["Versuchsbericht Labor"],"freigabe":"Kunde bestätigt","pm_status":"bestätigt","personal":[{"person":"P1","pm":2},{"person":"P2","pm":6},{"person":"P3","pm":8}],"kosten":[{"kategorie":"material","bezeichnung":"Rotorblatt-Gurtproben und Laborverbrauchsmaterial","betrag_eur":8000,"status":"bestätigt","begruendung":"Probenmaterial für Pyrolyseversuche"},{"kategorie":"geraet","bezeichnung":"Vorhandener Labor-Pyrolyseofen (Nutzung)","status":"Schätzung Kunde","begruendung":"Versuche im Labormaßstab","geraet":{"anschaffung_eur":120000,"nutzungsdauer_monate":120,"nutzungsmonate":8,"nutzungsanteil":0.5}}]},{"id":"AP2","titel":"Technikumsanlage","start_monat":6,"ende_monat":16,"ziel":"Durchsatz 50 kg pro Stunde im Technikum erreichen","taetigkeiten":[],"meilensteine":[{"monat":16,"text":"Technikum läuft mit Zieldurchsatz"}],"freigabe":"offen","personal":[{"person":"P1","pm":2},{"person":"P2","pm":10},{"person":"P3","pm":4}],"kosten":[{"kategorie":"material","bezeichnung":"Komponenten Umbau Technikumsreaktor","betrag_eur":45000,"status":"Schätzung Kunde","begruendung":""},{"kategorie":"geraet","bezeichnung":"Laboranlage (Landesprogramm beantragt)","betrag_eur":30000,"status":"Schätzung Kunde","begruendung":"Anlage für Technikumsversuche","bereits_gefoerdert":"Landesprogramm beantragt"}]},{"id":"AP3","titel":"Faserprüfung","start_monat":12,"ende_monat":20,"ziel":"Mindestens 80 Prozent der ursprünglichen Zugfestigkeit nachweisen","taetigkeiten":["Zugversuche an rückgewonnenen Fasern","Auswertung gegen Neufaser"],"meilensteine":[{"monat":20,"text":"Festigkeitsnachweis"}],"freigabe":"Kunde bestätigt","pm_status":"bestätigt","personal":[{"person":"P1","pm":1},{"person":"P2","pm":4},{"person":"P3","pm":6}],"kosten":[{"kategorie":"auftrag","bezeichnung":"Prüfaufträge an ein Institut","auftragnehmer":"Prüfinstitut (noch offen)","betrag_eur":50000,"status":"Schätzung Kunde","begruendung":"Zugprüfung nach Norm extern","angebot_vorhanden":false},{"kategorie":"reise","bezeichnung":"Reisen zum Prüfinstitut","betrag_eur":1500,"status":"Schätzung Kunde","begruendung":"Begleitung der Prüfungen"}]},{"id":"AP4","titel":"Optimierung","start_monat":18,"ende_monat":24,"ziel":"","taetigkeiten":["Parameteroptimierung Technikum"],"meilensteine":[{"monat":24,"text":"Abschlussbericht"}],"freigabe":"Kunde bestätigt","personal":[{"person":"P1","pm":1},{"person":"P2","pm":4}],"kosten":[]}],"andere_foerderungen":[{"programm":"Landesprogramm (Thüringen) – Laboranlage","typ":"Zuschuss","gegenstand":"Laboranlage","status":"beantragt","bezug_projekt":null}],"finanzierung":{"gesellschafterdarlehen_eur":null,"nachweis_vorhanden":false},"unterlagen_vorhanden":["Handelsregisterauszug"]}
```

## Variante Runde 1
Felder „Runde 2 – Kundenantworten“ und „Gate B“ leer lassen. Planung kann trotzdem mitgegeben werden.
