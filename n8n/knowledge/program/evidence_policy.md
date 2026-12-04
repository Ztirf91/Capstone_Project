# Belegpolitik (gilt für alle Agenten)

**Program Knowledge** (Richtlinie, Schema, Kriterien, Recherchequellen) bestimmt, *welche* Informationen nötig sind. **Project Knowledge** (Stammdaten M, Gesprächsnotizen N1, Kundenantworten N2, freigegebene Recherche R1, Unterlagen U1) bestimmt, *welche projektspezifischen Tatsachen* behauptet werden dürfen.

## Drei Klassen

1. **Antragstext (Klasse 1)** – drei Arten von Aussagen:
   - **Fakten über Unternehmen und Projekt** (beobachtet, gemessen, erreicht, besitzt, kann, plant; Zahlen): Beleg aus den Unterlagen (M, N…, U…, P) mit wörtlichem Zitat – oder als **Vorschlag zur Bestätigung** (im Antrag türkis markiert; bis zur Bestätigung nicht einreichungsreif).
   - **Fakten von außen** (Stand der Technik, Markt, Statistiken): nur aus dem Quellenregister **R1** (freigegeben) oder **K** (vom Code abgerufen und geprüft; Freigabe ausstehend → nicht einreichungsreif), wörtliches Zitat. Quellen aus dem Gedächtnis sind ausgeschlossen.
   - **Alles andere ist frei:** Erklärung, Fachwissen, Argumentation, Ableitung, Struktur. Zahlen nur, wenn sie in Unterlagen oder Quellen stehen.
   - Offene Punkte: Redaktionelles entscheidet die KI; Vorgehen/Pläne als Vorschlag zur Bestätigung; Fakten, die nur der Kunde kennt, als `[OFFEN]` + Frage.
   - **Prüfung:** Gelöscht wird nur bei echtem Risiko – erfundene Zahl (in keinem Dokument), Quelle ohne Prüfung, Quellenverweis aus dem Gedächtnis, Anreizeffekt, neues Ziel/Zielwert/Verfahren/Tätigkeit. Alles andere bleibt im Text und wird als Kommentar zur Prüfung markiert.
   - Ausführlich schreiben (Umfang je Abschnitt laut Schema), mit Substanz statt Wiederholung. Vermutungen bleiben Vermutungen, Meinungen bleiben Meinungen. Zuschreibungen („nach Angaben des Unternehmens“) nur bei Meinungen/Einschätzungen und Warnsignalen – belegte Fakten als normale Aussage, Beleg am Rand.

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
4. **Warnsignale und Kundenaussagen, die der Förderung schaden** („nichts Vergleichbares“, „Risiko gering“, „bewährte Technik“, „sowieso“): nicht in den Antrag – der Berater sieht sie als Hinweis. Der Antrag stellt die Sache fachlich richtig dar. Wir stehen auf der Seite des Kunden und maximieren die Erfolgschance, aber nie mit unwahren oder irreführenden Angaben. Pflichtangaben (parallele Förderung mit Abgrenzung, Unternehmensgröße, kein vorzeitiger Beginn) bleiben vollständig.
   **Anreizeffekt:** keine ausdrücklichen Sätze („ohne Förderung würde …“), auch wenn der Kunde sie sagt; der Förderbedarf ergibt sich aus Risiko und Aufwand. „Sowieso“-Aussagen nie in den Text, auch nicht ins Gegenteil umgedeutet – Beraterblatt + Kundenfrage. Die Erklärung zum Anreizeffekt gibt der Kunde selbst ab; eine vorformulierte, unzutreffende Begründung wäre ein Subventionsbetrug-Risiko (§ 264 StGB).
4b. **Kein leerer Abschnitt:** belegter Kontextsatz + `[OFFEN: …]`; derselbe Fakt darf in mehreren Abschnitten stehen, wenn die Leitfrage ihn verlangt.
5. **Antragsstimme:** dritte Person („Die FaserKreis GmbH entwickelt …“); nie Ich-/Wir-Form aus Notizen.
6. **Code prüft:** Herkunft je Satz, Quelle im Register, Zitat wörtlich, jede Zahl belegt, Erklärung ohne Unternehmen als Subjekt und ohne Quellenverweis, Floskeln, Abweichung vom Steckbrief; Befund-Sätze werden aus dem Antragsfließtext entfernt. **Gutachter prüft:** Trägt das Zitat die Aussage? Ist die Erklärung fachlich korrekt? Bleibt das Projekt unverändert?
7. Entwurf mit offenen Stellen, Sätzen „zur Bestätigung“, Prüfbefunden oder kritischer Förderfähigkeit ist **nicht einreichungsreif**.
