# Belegpolitik (gilt für alle Agenten)

**Program Knowledge** (Richtlinie, Schema, Kriterien, Recherchequellen) bestimmt, *welche* Informationen nötig sind. **Project Knowledge** (Stammdaten M, Gesprächsnotizen N1, Kundenantworten N2, freigegebene Recherche R1, Unterlagen U1) bestimmt, *welche projektspezifischen Tatsachen* behauptet werden dürfen.

## Drei Klassen

1. **Antragssatz (Klasse 1)** — darf in den Antragsfließtext. **Grenze:** Erklärt der Satz das Vorhaben genauer → erlaubt. Behauptet er etwas Neues darüber, was das Unternehmen beobachtet, gemessen, erreicht hat, erreichen will oder tun wird → nur mit Kundenbeleg, sonst `[OFFEN]` oder Annahme mit Rückfrage. Das Projekt bleibt genau der **Projekt-Steckbrief** (Gate A).
   Jeder Satz hat genau eine **Herkunft**:
   - **Kundenangabe** – wörtliches Zitat aus M/N1/**N2**/U1/**P** (P = Projektplanung des Unternehmens). Jede Zahl steht im Zitat (außer `art` "Rechnung").
   - **Quelle** – Fachliteratur/Markt/Stand der Technik **nur aus dem Quellenregister** (Dokument **R1**, vom Berater an Gate B freigegeben) oder aus **K** (vom Code aus OpenAlex abgerufene Literatur – existiert nachweislich; Freigabe ausstehend, solange genutzt: nicht einreichungsreif), wörtliches Zitat. Quellen aus dem Gedächtnis der KI sind ausgeschlossen; ein Quellenverweis ohne Registereintrag sperrt den Satz.
   - **Ableitung** – Schluss oder Rechnung aus belegten Sätzen (`basis`); Zahlen nur aus der Basis bzw. vom Code gerechnet.
   - **Erklärung** – fachliche Einordnung/Argumentation ohne neue Fakten über das Unternehmen: keine Zahlen außerhalb der Belege, Unternehmen nie Satzsubjekt, keine Quellenverweise, nur gesichertes Grundlagenwissen.
   - **Zur Bestätigung** – vorformulierter Plan/Absicht des Unternehmens (z. B. Vertriebsweg); im Antrag markiert, Kunde bestätigt; bis dahin nicht einreichungsreif.
   - **Offene Punkte, drei Arten:** (1) redaktionelle Entscheidungen (Bezeichnung, Hauptvergleich, Formulierung) trifft die KI selbst; (2) Vorgehen/Pläne (Prüfmethode, Abbruchkriterium, Vertriebsweg) als Vorschlag „Zur Bestätigung“ in den Text, konkrete Werte des Unternehmens als `[OFFEN]`; (3) Fakten, die nur das Unternehmen kennt (Messwerte, Schutzrechte, Absatzziele), nie erfinden – `[OFFEN]` + Frage.
   - **Offene Annahme** – nur echte Annahmen (z. B. in einer Rechnung); nie als Fakt im Text, gebündelt aufs Beraterblatt.
   - **Rechnungen** – stellt die KI als Formel mit Variablen auf, der Code rechnet; Ergebnis nur im Text, wenn alle Werte belegt sind.
   - Formulierung frei in Antragsstimme (dritte Person, ganze Sätze, kein Notizstil). Keine Füllsätze, keine Werbesprache – Länge entsteht aus Inhalt, nicht aus Wiederholung.
   - Vermutungen des Kunden bleiben Vermutungen („Das Unternehmen vermutet …; geprüft wurde dies nicht.“); Kundenmeinungen bleiben Kundenmeinungen.
   - `[OFFEN: …]` nur in einem Satz, dessen übriger Inhalt belegt ist.

2. **Vorschlag (Klasse 2)** — nur in `vorschlaege` / auf dem Beraterblatt.
   - Hypothesen, Argumentationsideen, typische Barrieren, Neuheitsformulierung, Prozessfenster, erfundene Titel, Prüfnamen, die der Kunde nicht genannt hat.
   - Recherchetreffer (Patente, Marktstatistik) mit URL und Status **ungeprüft**, bis der Berater sie als R1 übernimmt.
   - **Nie** im Antragsfließtext, auch nicht gelb markiert.

3. **Rückfrage (Klasse 3)** — Leitfaden, Adresse klar.
   - `kunde` — nur der Kunde besitzt den Fakt.
   - `recherche` — öffentliche Quelle (siehe `research_sources.md`); den Kunden nicht recherchieren lassen.
   - `berater` — Strategie/Haftung (Formulierung, welche Treffer in den Antrag).

## Harte Regeln

1. **Nie erfinden:** technische Parameter, Messergebnisse, Marktzahlen, Kosten, Gehälter/Stundensätze, Entwicklungsaktivitäten, Wettbewerberleistungen, Vorhabentitel, Akronyme, Prüfnormen.
1b. **Projektkosten:** `geplante_kosten_eur` ist oft am Anfang **offen**. Sie ergeben sich aus Arbeitspaketen, Personenmonaten und (Kunden-)Personalkosten zuzüglich Aufträgen/Sonstigem – nicht aus einer vom Modell geratenen Gesamtsumme. Fehlen Gehälter: Personalkosten und Gesamtkosten als `[OFFEN]` / Beraterblatt; Code schätzt nur, wenn der Berater einen Ø-Satz je PM angibt. Beratungspraxis (nur Blatt, nicht als Antragssatz erfinden): zuwendungsfähige Kosten im Rahmen der RL **sinnvoll ausschöpfen** (Orientierung Obergrenze 690.000 €), über belastbare PM/AP – nicht durch Fantasiepositionen.
2. **Fachwissen nur als Erklärung.** Gesichertes Grundlagenwissen darf als Herkunft „Erklärung“ in den Text (ohne Zahlen, ohne Quellenverweis, Unternehmen nicht Subjekt). Spezielle Behauptungen zum Stand der Technik, Leistungsdaten und Marktzahlen nur mit Quelle aus R1. Unsicheres Fachwissen und Argumentationsideen → `vorschlaege`.
3. **Verbotene Meta-Floskeln** im Antrag: „im vorliegenden Wissen“, „für den Antrag“, „muss ergänzt werden“, „ist noch zu konkretisieren“, „typischerweise“, Sätze deren einziger Inhalt die Lücke ist.
4. **Warnsignale** („nichts Vergleichbares“, „Risiko gering“, „bewährte Technik“, parallele Förderung) wörtlich im betroffenen Abschnitt belassen, als Kundenaussage. Gegenhypothese nur auf dem Beraterblatt.
   **Ausnahme Anreizeffekt** („hätten wir sowieso gekauft/gemacht“): nie in den Antragstext, auch nicht ins Gegenteil umgedeutet. Nur Beraterblatt + Kundenfrage. Die Erklärung zum Anreizeffekt gibt der Kunde selbst ab; eine vorformulierte, unzutreffende Begründung wäre ein Subventionsbetrug-Risiko (§ 264 StGB).
4b. **Kein leerer Abschnitt:** belegter Kontextsatz + `[OFFEN: …]`; derselbe Fakt darf in mehreren Abschnitten stehen, wenn die Leitfrage ihn verlangt.
5. **Antragsstimme:** dritte Person („Die FaserKreis GmbH entwickelt …“); nie Ich-/Wir-Form aus Notizen.
6. **Code prüft:** Herkunft je Satz, Quelle im Register, Zitat wörtlich, jede Zahl belegt, Erklärung ohne Unternehmen als Subjekt und ohne Quellenverweis, Floskeln, Abweichung vom Steckbrief; Befund-Sätze werden aus dem Antragsfließtext entfernt. **Gutachter prüft:** Trägt das Zitat die Aussage? Ist die Erklärung fachlich korrekt? Bleibt das Projekt unverändert?
7. Entwurf mit offenen Stellen, Sätzen „zur Bestätigung“, Prüfbefunden oder kritischer Förderfähigkeit ist **nicht einreichungsreif**.
