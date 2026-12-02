# ZIM-Co-Pilot – Ablauf (Stand 02.12.2026)

Ein Antrag ist ein **Projekt mit beliebig vielen Treffen** bis zur Abgabefrist. Die KI verkürzt das Schreiben; der Engpass sind die Informationen, die nur der Kunde liefern kann. Deshalb erzeugt jeder Lauf neben dem Antrag auch **Projektmanagement**: was noch fehlt, von wem, bis wann.

## Ein Lauf = ein Treffen

```
Formular ─► Projektakte ─► Analyse ─► Websuche ─► Recherche ─► Strategie ─► Fachexperte ─► Marktanalyst ─► Nachrecherche ─► Quellenprüfung ─► Gutachter ─► Lektor ─► Prüfcode ─► Word + Projektakte
            (Code)          (KI)       (KI,         (Code:      (KI)         (KI: Teil A    (KI: Teil B)    (KI)         (KI)              (Code)
                                       seriöse      Zitat-              + Arbeitsplan)
                                       Quellen)     prüfung)
                                       
```

| Schritt | Was passiert |
|---|---|
| **Projektakte** (Code) | Akte vom letzten Treffen + neues Material → alle Dokumente (M Stammdaten, N1… Gespräche/Antworten, U1… Unterlagen, R1 Quellenregister, P Planung) |
| **Analyst** | Projekt-Steckbrief (Messlatte: das Projekt bleibt genau dies), Lücken, Förderfähigkeit, Suchanfragen |
| **Websuche** | OpenAI-Websuche nach seriösen Quellen (Beratungshäuser, Verbände, Institute, Behörden, Statistikämter, Fachpresse); Sperrliste und Einordnung in `knowledge/program/vertrauenswuerdige_quellen.json` |
| **Recherche** (Code) | **eigener Abruf jeder Webseite**: Kandidat nur, wenn das Zitat wörtlich auf der Seite steht; gesperrte Seiten nie, unbekannte mit Hinweis „Seriosität prüfen“ |
| **Strategie** | Argumentationslinie (Gate A) |
| **Fachexperte** | schreibt Teil A und den Arbeitsplan (je Arbeitspaket ausführlich) |
| **Marktanalyst** | schreibt Teil B (Markteinführungskonzept); Rechnungen als Formel – der Code rechnet |
| **Nachrecherche** | Websuche gezielt zu den Lücken, die Fachexperte und Marktanalyst melden; der Code prüft jedes Zitat auf der Seite. Neue Quellen sind als „Nachrecherche zu …“ gekennzeichnet (Word-Kommentar, App, Beraterbericht) |
| **Gutachter / Lektor** | Bewertung, Einwände, Projekttreue; der Lektor setzt um und schließt `[OFFEN]`-Stellen mit den Quellen der Nachrecherche |
| **Prüfcode** | Quellennummern [n] im Text und Quellenverzeichnis; Herkunft je Satz, Zitate, Zahlen, Quellen, Floskeln; Planung/Kosten; Projektstand; Word + Projektakte |

## Regeln für jeden Satz im Antrag

| Herkunft | erlaubt, wenn |
|---|---|
| Kundenangabe | wörtliches Zitat aus Unterlagen des Kunden; Zahlen stehen im Zitat |
| Quelle | wörtliches Zitat aus dem Quellenregister (freigegeben) oder aus K (abgerufen, Freigabe ausstehend → nicht einreichungsreif) |
| Ableitung | Schluss/Rechnung aus belegten Sätzen |
| Erklärung | gesichertes Fachwissen, keine fremden Zahlen, Unternehmen nicht Gegenstand, keine Quellenverweise |
| Zur Bestätigung | Vorschlag für Vorgehen/Pläne, im Antrag türkis markiert, Kunde bestätigt |

Offene Punkte: (1) Redaktionelles entscheidet die KI, (2) Vorgehen/Pläne als Vorschlag zur Bestätigung, (3) Fakten, die nur der Kunde kennt, bleiben `[OFFEN]` + Frage. **Erfundene Quellen sind ausgeschlossen:** Zitierfähig ist nur, was der Code selbst abgerufen und geprüft hat oder was der Berater freigegeben hat.

## Bedienung

- **Erstes Treffen:** Stammdaten, Abgabefrist, Notizen (optional Unterlagen, Planung).
- **Jedes weitere Treffen:** Projektakte vom letzten Lauf hochladen + nur das Neue (Notizen, Antworten des Kunden, Unterlagen, freigegebene Quellen, `K`-Nummern zur Freigabe).
- **Ergebnis:** Word (Antrag + Beraterblatt mit Projektstand, Fragen an den Kunden mit Antwort-Termin, Tagesordnung) und die neue Projektakte.

Lokal: `python n8n/run_copilot.py --fall <fall.json> [--akte projektakte.json] [--frist JJJJ-MM-TT] [--planung planung.json] [--out ordner]`.
Messung: `python n8n/messung/laeufe.py --stufe <name> --n 1` und `python n8n/messung/kennzahlen.py`.

## Grenzen

- Die Projektakte ist eine Datei, die der Berater hochlädt (Speicherung in n8n und eine Oberfläche für Berater und Kunden folgen später).
- Manche Webseiten (Bot-Schutz, PDF) sind nicht automatisch prüfbar – sie erscheinen nur als „selbst prüfen“ auf dem Beraterblatt.
- Länge: Der Antrag wächst mit Kundeninformationen, Recherche und Treffen – kein Auffüllen. Gliederung und Zielumfang sollten an einer echten Vorlage ausgerichtet werden.
