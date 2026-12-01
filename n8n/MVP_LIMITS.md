# Glasbox MVP v1 – Limits und Quick-Start (Stand 01.12.2026)

## Stack-Entscheidung
**MVP läuft in n8n** (PoC eingefroren; siehe `poc_documentation.md`). Qualität = N2 + R1, nicht Orchestrator-Wechsel.

## Was der MVP kann
- Notizen → 6 Agenten → Antrag A–C (nur belegte Sätze) + Beraterblatt
- **Gates A–D** auf dem Blatt (Strategy, Research-Tabelle, Kundenfragen, Freigabe)
- **Runde 2 / Qualität:** `antworten_runde2` → Dokument **N2**; `gate_b_freigabe` → Dokument **R1** (übernommene SdT-/Markt-Zeilen)
- **Kostenplanung:** `geplante_kosten_eur` optional; Kosten aus PM + optional Ø EUR/PM + Aufträge; Hinweis Ausschöpfung bis 690 000 € (keine erfundenen Gehälter)
- Evidence-Gate per Code; Warnsignale; Privacy „prepared for“

## Was er bewusst noch nicht kann
- Keine Live-Abrufe Espacenet/OpenAlex (Research schlägt Suchplan + ungeprüfte Zeilen vor; Freigabe = R1-Text)
- Keine Klick-UI zum Abhaken der Gates in n8n (Checkliste auf dem Blatt; Freigabe per Formularfeld)
- Keine echten Kundendaten ohne DPA (siehe `privacy_trust.md`)
- Kein vollständiges zim.de-FAQ (Bot-Schutz; manuell nachziehbar)
- Kein Auto-Mail an Kunden; kein Submit ans Portal

## Quick-Start Demo (Donnerstag)
```bash
python n8n/build_workflow.py
python n8n/run_copilot.py --fall n8n/knowledge/projektwissen/fall_b_faserkreis.json
# Qualität: N2 + Gate-B-Freigabe (R1)
python n8n/run_copilot.py --fall n8n/knowledge/projektwissen/fall_b_faserkreis_runde2.json
```
Ergebnisse: `n8n/demo/fall_b_faserkreis/` bzw. `…_runde2/` (je nach Fall-Stem).  
Oder n8n: `workflow.json` importieren, Credential in **6** KI-Knoten, Formular.

## Pitch-Satz Gates
- **A** Welche Geschichte?  
- **B** Welche öffentlichen Vergleichszeilen dürfen rein? → als **R1** einspielen  
- **C** Was fragen wir den Kunden? → Antworten als **N2**  
- **D** Freigabe vor kundenreif  
