# Belegpolitik (gilt für alle Agenten)

**Program Knowledge** (Richtlinie, Schema, Kriterien, Recherchequellen) bestimmt, *welche* Informationen nötig sind. **Project Knowledge** (Stammdaten M, Gesprächsnotizen N1, Kundenantworten N2, freigegebene Recherche R1, Unterlagen U1) bestimmt, *welche projektspezifischen Tatsachen* behauptet werden dürfen.

## Drei Klassen

1. **Antragssatz (Klasse 1)** — darf in den Antragsfließtext.
   - Jede Sachaussage steht wörtlich in M/N1/**N2**/**R1**/U1, oder ist eine **Rechnung** aus solchen Zahlen (z. B. Summe Personenmonate), ausgewiesen als art "Rechnung".
   - **N2** = Kundenantworten nach Gate C (Runde 2); damit werden `[OFFEN]`-Stellen geschlossen.
   - **R1** = vom Berater in Gate B **übernommene** Stand-der-Technik-/Markt-Zeilen (Formularfeld `gate_b_freigabe`). Nur R1 darf öffentliche Vergleichszahlen in A6/A7/A1 tragen – ungeprüfte Research-Zeilen nie.
   - Formulierung frei in Antragsstimme (dritte Person, ganze Sätze, kein Notizstil); der **Inhalt** muss belegt sein, nur das Zitat ist wörtlich. Eine neue Aussage ist nicht erlaubt.
   - Vermutungen des Kunden bleiben Vermutungen („Das Unternehmen vermutet …; geprüft wurde dies nicht.“).
   - Kundenmeinungen bleiben Kundenmeinungen („Die Geschäftsführung schätzt das technische Risiko als gering ein …“), nicht umgedeutet.
   - `[OFFEN: …]` nur in einem Satz, dessen **übriger Inhalt bereits belegt** ist. Fehlt das Prädikat selbst → Abschnitt leer lassen, Lücke routen.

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
2. **Kein „Fachwissen“ im Antragstext.** Allgemeines Ingenieurwissen und Argumentationshilfen gehören in `vorschlaege`, nicht als Beleg mit quelle_dok "Fachwissen".
3. **Verbotene Meta-Floskeln** im Antrag: „im vorliegenden Wissen“, „für den Antrag“, „muss ergänzt werden“, „ist noch zu konkretisieren“, „typischerweise“, Sätze deren einziger Inhalt die Lücke ist.
4. **Warnsignale** („nichts Vergleichbares“, „Risiko gering“, „bewährte Technik“, parallele Förderung) wörtlich im betroffenen Abschnitt belassen, als Kundenaussage. Gegenhypothese nur auf dem Beraterblatt.
   **Ausnahme Anreizeffekt** („hätten wir sowieso gekauft/gemacht“): nie in den Antragstext, auch nicht ins Gegenteil umgedeutet. Nur Beraterblatt + Kundenfrage. Die Erklärung zum Anreizeffekt gibt der Kunde selbst ab; eine vorformulierte, unzutreffende Begründung wäre ein Subventionsbetrug-Risiko (§ 264 StGB).
4b. **Kein leerer Abschnitt:** belegter Kontextsatz + `[OFFEN: …]`; derselbe Fakt darf in mehreren Abschnitten stehen, wenn die Leitfrage ihn verlangt.
5. **Antragsstimme:** dritte Person („Die FaserKreis GmbH entwickelt …“); nie Ich-/Wir-Form aus Notizen.
6. **Code prüft:** Quelle existiert, Zitat wörtlich, jede Zahl im Satz steht im Zitat, Notiz-Aussagekerne abgedeckt, Befund-Sätze werden aus dem Antragsfließtext entfernt. **Gutachter prüft:** Trägt das Zitat die Aussage?
7. Entwurf mit offenen Stellen, Prüfbefunden oder kritischer Förderfähigkeit ist **nicht einreichungsreif**.
