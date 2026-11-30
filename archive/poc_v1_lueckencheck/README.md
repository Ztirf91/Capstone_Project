# Archiv: PoC v1 "ZIM-Lückencheck" (abgelöst am 30.11.2026)

Dieser erste PoC wurde durch den **ZIM-Antrags-Co-Piloten (PoC v2)** in `n8n/` ersetzt.

**Was er gemacht hat:** Steckbrief → Prüfung von 14 Kriterien → Ampeltabelle mit drei Textbausteinen.

**Warum er abgelöst wurde:** Der Berater soll am gegliederten Antragsentwurf selbst arbeiten, nicht an einer Prüftabelle. Der Workflow von v2:
- vier KI-Rollen: Redakteur, fachlicher Prüfer, Rückfragen-Agent, Überarbeiter;
- Belege je Aussage;
- eine zweite Bearbeitungsrunde.

**Was in v2 weiterverwendet wurde:**
- die Idee der deterministischen Prüfungen: wörtliche Zitate und Zahlen nur mit Beleg;
- die Auswertung der ZIM-Richtlinie 2025.

**Korrigiert in v2:**
- Die 690.000 € sind die Obergrenze der *zuwendungsfähigen* Kosten. Ein höherer Aufwand macht ein Projekt nicht unzulässig.
- Die Frage zum Anreizeffekt lautet jetzt: Was ändert sich ohne Förderung an Startzeitpunkt, Umfang oder Ausgaben?

**Ausführen:** Die Dateien sind nur zur Nachvollziehbarkeit aufbewahrt. Die Skripte verweisen auf ihre alten Pfade unter `n8n/` und laufen am neuen Ort nicht ohne Anpassung.
- Die Ergebnisse der Evaluation v1 (10 synthetische Steckbriefe) stehen in `langsmith/results/` und `langsmith/README.md`.
- Die Testprofile liegen weiterhin unter `data/synthetic/`.
