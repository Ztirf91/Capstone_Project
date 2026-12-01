# Expert-backed operating model (MVP v1)

Glasbox does **not** replace senior consultants. It removes tedious assembly so experts spend time where quality is won: **funder fit and persuasive argument**. Inspired by Grantific (consultancy + AI + experts in the loop).

## Where experts create the win

| Outcome | Expert lever | AI role |
|---|---|---|
| **Quality / approval odds** | Owns the innovation story, risk framing, which research enters A6/A7 | Drafts, compares, flags gaps |
| **Customer satisfaction** | Edits and sends client questions; runs the clarification meeting | Prioritised question list + open slots in the draft |
| **Success rate** | Decides strategy under ZIM criteria; signs off before anything leaves | Compliance checklist + tensions |
| **Speed** | Only touches Gates A–D (below), not every sentence | First draft + evidence gate in minutes |

## Four mandatory gates (Berater entscheidet)

On the **Beraterblatt** (HTML + Word part D). Checklist first; interactive UI later.

### Gate A – Strategy freigeben
**Frage:** Welche Geschichte erzählen wir dem Gutachter?

Nach dem Strategy-Agent: Förderstory + Argumentplan je Abschnitt (Behauptung ↔ ZIM-Kriterium ↔ Belegstatus).  
Berater stellt Weichen (z. B. „Risiko gering“ belassen und umrahmen vs. hart nachfragen).  
Nichts aus dem Plan wird Fakt im Antrag, bis belegt oder ausdrücklich übernommen.

### Gate B – Research übernehmen
**Frage:** Welche *öffentlichen* Vergleichs-/Markthinweise dürfen in den Antrag?

Der Research-Agent liefert eine **Tabelle** (Stand der Technik, ggf. Markt) – jede Zeile mit Status **`ungeprüft`**, oft mit Link.

Berater macht nur das:
1. Link öffnen (oder streichen, wenn zu dünn),
2. Zeile **übernehmen** oder **streichen**,
3. Erst Übernommenes darf nach A6/A1 (sonst bleibt `[OFFEN]`).

Das ist **nicht** „Berater schreibt A6 von Null“ und **nicht** „Kunde googelt Patente“.

### Gate C – Kundenkontakt
**Frage:** Was hört der Kunde von uns?

Max. 8 Fragen auf dem Blatt. Berater schärft Ton/Reihenfolge und **sendet selbst**. KI mailt nie.  
Antworten kommen als Runde 2 (`N2`) zurück → neuer Lauf schließt Leerstellen.
Übernommene Research-Zeilen kommen als `gate_b_freigabe` → Dokument **R1** (Stand der Technik / Markt) und dürfen erst dann in A6/A7.

### Gate D – Fachliche Freigabe
**Frage:** Darf dieses Pack als kundenreif gelten?

Unterschrift auf dem Beraterblatt. Antragsteller haftet weiter (§ 264 StGB).

## Pipeline (expert time marked)

```
Form Runde1 → KB → Analyst → Research → Strategy → Writer → Reviewer → Editor → Code
                                                                      ↓
                                                         Beraterblatt Gates A–D
                                                                      ↓
                                                    Gate C senden → Antworten N2 → Re-Lauf → Gate D
```

Zielzeit nach Erstgespräch: Gates A/B skimmen (20–40 Min) → C senden → nach Antworten Re-Lauf → D.

## Pitch line

„AI drafts and researches; your seniors decide strategy, sources and every client touch. Same expert brand — less assembly work.“
