# Drehbuch: ThermoLogik GmbH (fiktiv) – Ende-zu-Ende über die App

**SYNTHETISCHER Testfall.** Firma, Personen, Zahlen und Zusagen sind erfunden. Zweck: den realen Ablauf mit Treffen, Telefonaten und E-Mails in der App durchspielen und sehen, was funktioniert und was nicht.

App: http://localhost:8502

---

## Schritt 1 – Projekt anlegen (Seite „Projekte“ → „Neues Projekt anlegen“)

| Feld | Eingabe |
|---|---|
| Art des Antrags | ZIM-Einzelprojekt |
| Firma | ThermoLogik GmbH (fiktiv) |
| PLZ / Ort | 34117 / Kassel |
| Beschäftigte | 28 |
| Abgabefrist | 10.05.2027 |
| Antragsdatum | 15.05.2027 |
| Projektstart | 01.07.2027 |
| Laufzeit | 24 |

**Was zu erwarten ist:** Kassel liegt nicht im GRW-Fördergebiet, Gründung 2012 → später 40 %.

## Schritt 2 – Ansprechpartner (Ergebnis prüfen → „Fragen an den Kunden“; geht erst nach dem ersten Lauf, alternativ später)

| Name | Funktion | E-Mail | Zuständig |
|---|---|---|---|
| Dr. Jana Kröger | Geschäftsführerin | j.kroeger@thermologik.example | Geschäftsführung |
| Tobias Brandt | Leiter Entwicklung | t.brandt@thermologik.example | Entwicklung/Technik |

Abstimmung: **gemischt**

---

## Schritt 3 – Erster Input: Treffen am 02.03.2027 (Seite „Neuer Input vom Kunden“, Kanal 🤝 Treffen)

Mit: Dr. Jana Kröger · Notizen einfügen:

```
Erstgespräch in Kassel mit Dr. Jana Kröger (Geschäftsführerin) und Tobias Brandt (Leiter Entwicklung), ca. 2 Stunden.
- ThermoLogik entwickelt und vertreibt seit 2012 Steuerungen für Heizungs- und Lüftungsanlagen, 28 Beschäftigte, Umsatz zuletzt rund 4,1 Mio. EUR, keine verbundenen Unternehmen.
- Problem: Wärmepumpen in unsanierten Bestandsgebäuden laufen oft ineffizient. Die Vorlauftemperatur wird starr nach Heizkurve geregelt, die Anlagen takten, die Jahresarbeitszahl liegt in solchen Häusern nach Erfahrung des Unternehmens oft unter 3.
- Idee: ein nachrüstbarer Regler, der aus Raumtemperaturen, Wetterprognose und Strompreis die Vorlauftemperatur und Laufzeiten vorausschauend steuert (modellprädiktive Regelung). Das Gebäudemodell soll sich selbst einlernen, ohne Planungsunterlagen des Gebäudes.
- Ziel: Jahresarbeitszahl in Bestandsgebäuden um mindestens 15 Prozent steigern; Nachrüstung ohne Eingriff in den Kältekreis; Einlernzeit höchstens 14 Tage.
- Stand: Algorithmus in der Simulation getestet; Feldtest im letzten Winter in zwei Einfamilienhäusern von Mitarbeitern, Ergebnisse „sehr vielversprechend“ – konkrete Messwerte liegen noch nicht ausgewertet vor.
- Technisches Risiko laut Hr. Brandt: Das Modell lernt in Altbauten mit Kaminofen, offenen Fenstern oder wechselnder Belegung falsch; die Schnittstellen der Wärmepumpenhersteller (Modbus, EEBus, herstellereigene Protokolle) sind sehr unterschiedlich.
- Markt: Fr. Kröger: „Es gibt in Deutschland 1,7 Millionen Wärmepumpen im Bestand, der Markt ist riesig.“ Vertrieb über Heizungsinstallateure; erstes Gespräch mit den Stadtwerken Kassel über einen Pilot.
- Personal: Hr. Brandt, zwei Softwareentwickler, ein Regelungstechniker. Messtechnik und Feldauswertung als FuE-Auftrag an die Universität Kassel, grob 60.000 EUR.
- Abgabe des Antrags spätestens Anfang Mai geplant.
```

Dann rechts **„Antrag aktualisieren“** (Stand 1).

**Worauf achten:** Wird die Marktzahl 1,7 Mio. als unbelegte Kundenaussage behandelt? Wird der Förderbedarf indirekt über technisches und wirtschaftliches Risiko sichtbar (ohne ausdrückliche „ohne Förderung“-Sätze)? Sind „sehr vielversprechend“ ohne Messwerte als offene Frage erkannt?

---

## Schritt 4 – Prüfen nach Stand 1 (Seite „Ergebnis prüfen“)

- Steckbrief durchsehen und **bestätigen**.
- Vorschläge (türkis) entscheiden, Quellen gegenlesen und freigeben.
- Reiter „Fragen an den Kunden“: Ansprechpartner eintragen (Schritt 2), die beiden Mail-Entwürfe ansehen und **„Als gesendet markieren“**.

---

## Schritt 5 – Antworten per E-Mail und Telefon (sammeln, noch nicht einarbeiten)

Die konkreten Fragen hängen davon ab, was der Co-Pilot fragt. Nutze für die Antworten den **Antwort-Baukasten** unten – je Frage den passenden Baustein in das Feld „Antworten auf offene Fragen zuordnen“ kopieren. Was nicht passt, offenlassen (realistisch!).

**5a – ✉️ E-Mail am 09.03.2027 von Tobias Brandt** (Text einfügen, dazu passende Bausteine T1–T6 den Fragen zuordnen):

```
Hallo,

anbei die Antworten zu den technischen Fragen. Die Auswertung des Feldtests ist jetzt fertig, Details unten.

Viele Grüße
Tobias Brandt
```

**5b – 📞 Telefonat am 11.03.2027 mit Dr. Jana Kröger** (Notiz, dazu Bausteine W1–W6 zuordnen):

```
Telefonat mit Fr. Kröger, ca. 20 Minuten. Wirtschaftliche Fragen besprochen, Stadtwerke Kassel haben Interesse an einem Pilot mit 20 Gebäuden bestätigt, schriftliche Absichtserklärung folgt.
```

Dann **„Antrag aktualisieren“** (Stand 2) – ein Lauf für beide Inputs.

**Worauf achten:** Werden die zugeordneten Fragen als beantwortet erkannt? Stehen Telefonat und E-Mail als eigene Belege („Telefonat (Dr. Jana Kröger) vom 11.03.2027“)? Werden doppelte Folgefragen gebündelt?

---

## Schritt 6 – Projektplanung (Seite „Projektplanung“)

**Fördersatz:** Gründungsdatum 15.03.2012 · KMU-Angaben: Beschäftigte 28 / inkl. Verbund 28 / Umsatz 4.100.000 / Bilanzsumme 2.300.000 · PLZ 34117 Kassel → Gemeinde bestätigen. Erwartet: **40 %**.

**Arbeitsplan:** Projektstart 01.07.2027, Laufzeit 24.

| AP | Titel | Beginn | Ende | Technisches Ziel | Tätigkeiten | Meilensteine |
|---|---|---|---|---|---|---|
| AP1 | Gebäudemodell und Einlernverfahren | 7/27 | 2/28 | Selbstlernendes Gebäudemodell mit Einlernzeit ≤ 14 Tage | Modellstruktur; Einlernverfahren; Erkennung von Störeinflüssen (Kaminofen, Fenster) | M8: Einlernzeit ≤ 14 Tage in Simulation |
| AP2 | Prädiktive Regelung | 12/27 | 9/28 | Regelalgorithmus mit Wetter- und Strompreisprognose | Regelalgorithmus; Prognoseanbindung; Taktvermeidung | M15: JAZ +10 % im Prüfstand |
| AP3 | Hersteller-Schnittstellen und Hardware | 10/27 | 6/28 | Nachrüstmodul für drei Schnittstellentypen | Modbus; EEBus; ein herstellereigenes Protokoll | M12: drei Schnittstellen lauffähig |
| AP4 | Feldtest 20 Gebäude | 7/28 | 6/29 | JAZ +15 % in Bestandsgebäuden nachweisen | Installation; Messkampagne Heizperiode; Auswertung | M24: JAZ +15 % in mind. 15 von 20 Gebäuden |

**Personal** (Status bestätigt, Verfügbarkeit in PM/Monat):

| Kürzel | Rolle | Bruttogehalt €/Jahr | AG-Anteile €/Jahr | Verfügbar |
|---|---|---|---|---|
| P1 | Leiter Entwicklung (Hr. Brandt) | 78.000 | 16.000 | 0,5 |
| P2 | Softwareentwickler/in 1 | 62.000 | 13.000 | 1 |
| P3 | Softwareentwickler/in 2 | 58.000 | 12.000 | 1 |
| P4 | Regelungstechniker/in | 60.000 | 12.500 | 1 |

**Personaleinsatz (PM):** AP1: P1 2, P2 6, P4 4 · AP2: P1 2, P2 6, P4 6 · AP3: P1 1, P3 8 · AP4: P1 3, P3 6, P4 6

**Sach- und Fremdkosten:** AP4 · auftrag · „Messtechnik und Feldauswertung Universität Kassel“ · 60.000 € · Schätzung Kunde · Auftragsart fue_auftrag · Begründung „unabhängige Messung der JAZ im Feld“ · AP3 · material · „Hardware-Prototypen Nachrüstmodul (25 Stück)“ · 12.500 € · bestätigt · „Prototypen für Feldtest“

Speichern → **Worauf achten:** Wird Teil C angepasst? Zeigt die Auslastung Überbuchung (P1 bei 0,5)? Stimmen Kostentabelle und Antrag überein?

---

## Schritt 7 – Treffen am 23.03.2027 + E-Mail mit Unterlage

**7a – 🤝 Treffen am 23.03.2027 mit Dr. Jana Kröger und Tobias Brandt** (Notizen):

```
Zweites Treffen, Antragsentwurf gemeinsam durchgesehen.
- Arbeitsplan mit vier Arbeitspaketen bestätigt.
- Hr. Brandt: Das Abbruchkriterium soll sein, dass das Projekt neu bewertet wird, wenn nach AP1 die Einlernzeit in der Simulation über 21 Tagen liegt.
- Fr. Kröger möchte im Antrag stärker betonen, dass der Regler auch für Mehrfamilienhäuser geeignet sein soll – das ist aber erst ein Folgeprojekt, nicht Teil dieses Vorhabens.
- Preisvorstellung: Nachrüstmodul 890 EUR netto plus 4 EUR Monatsgebühr für die Prognosedienste.
```

**7b – ✉️ E-Mail am 24.03.2027 von Dr. Jana Kröger** mit Unterlage (Text unten in das Feld „Unterlagen … oder Text einfügen“ bzw. als .txt hochladen):

```
Absichtserklärung (Entwurf)
Die Stadtwerke Kassel (fiktiv) beabsichtigen, sich am Feldtest der ThermoLogik GmbH mit 20 Wärmepumpen-Bestandsgebäuden ihrer Kundschaft zu beteiligen und bei erfolgreichem Feldtest die Vermarktung des Reglers an ihre Wärmepumpen-Kunden zu prüfen. Kassel, 22.03.2027
```

Dann **„Antrag aktualisieren“** (Stand 3).

**Worauf achten:** Wird der Wunsch „Mehrfamilienhäuser“ als Abweichung vom Steckbrief erkannt (nicht ins Projektziel)? Fließt das Abbruchkriterium in Teil A/C? Rechnet der Marktanalyst mit dem Preis (Formel, Code rechnet)? Wird die Absichtserklärung als Beleg genutzt?

---

## Schritt 8 – Selbst bearbeiten und Dateien

- In „Antrag prüfen“ → „✏️ Text bearbeiten“: einen Satz in A1 ergänzen, speichern, dann unter „Dateien“ den Word-Antrag herunterladen und prüfen.
- Reiter „Verlauf“: Ist jeder Kontakt mit Kanal und Datum nachvollziehbar?

---

## Antwort-Baukasten (für Fragen des Co-Piloten)

**Technik – per E-Mail (Tobias Brandt):**
- **T1 Feldtest-Messwerte:** Feldtest Winter 2026/27, zwei Einfamilienhäuser Baujahr 1968 und 1979: Jahresarbeitszahl mit Heizkurve 2,6 bzw. 2,8; mit unserem Regler 2,9 bzw. 3,1 (gemessen über 10 Wochen, Wärmemengenzähler und Stromzähler).
- **T2 Abbruchkriterium / technische Unsicherheit:** Unsicher ist, ob das Modell Störeinflüsse (Kaminofen, Fensterlüftung) zuverlässig erkennt. Neubewertung, wenn die Einlernzeit in der Simulation über 21 Tagen liegt.
- **T3 Messgröße / Prüfmethode:** Jahresarbeitszahl = abgegebene Wärme (Wärmemengenzähler) geteilt durch aufgenommene elektrische Energie, je Gebäude über eine Heizperiode; Vergleich mit Heizkurven-Betrieb im Wochenwechsel.
- **T4 Vergleichsverfahren:** Bekannt sind uns adaptive Heizkurven der Hersteller und Smart-Home-Thermostate; keines davon steuert die Wärmepumpe prädiktiv mit Gebäudemodell. Eigene Vergleichsmessungen haben wir nicht.
- **T5 Schutzrechte:** Keine eigenen Patente; eine Freedom-to-operate-Recherche ist nicht beauftragt.
- **T6 Schnittstellen:** Zuerst Modbus und EEBus, als drittes das Protokoll des Herstellers mit dem größten Marktanteil bei unseren Installateuren.

**Wirtschaft – per Telefon (Dr. Jana Kröger):**
- **W1 Zielkunden:** Heizungsinstallateure (Nachrüstung bei Wartung) und Stadtwerke mit Wärmepumpen-Tarifen.
- **W2 Pilot / Absichtserklärung:** Stadtwerke Kassel: Interesse an Pilot mit 20 Gebäuden bestätigt, schriftliche Absichtserklärung folgt bis Ende März.
- **W3 Preis:** Nachrüstmodul rund 890 EUR netto, dazu 4 EUR im Monat für die Prognosedienste.
- **W4 Absatzziel:** 3 Jahre nach Projektende 4.000 Module pro Jahr.
- **W5 Wirtschaftliches Risiko:** Die Entwicklung bindet rund ein Viertel der Entwicklungskapazität über zwei Jahre; ob Installateure das Nachrüstmodul annehmen, ist offen.
- **W6 Finanzierung Eigenanteil:** aus Eigenmitteln, Bankbestätigung kann nachgereicht werden.
