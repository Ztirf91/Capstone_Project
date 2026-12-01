# Datenschutz und Vertrauen (UC1 Antragscopilot)

Formulierung nach außen: **„prepared for“** DSGVO / AI Act – nicht „compliant“. Endgültige Freigabe durch DSB und Rechtsberatung vor echten Kundendaten.

## Was Berater und Kunden sehen müssen

1. **Kein Consumer-ChatGPT.** Nur freigegebene API/Business-Stufe mit Auftragsverarbeitung (Art. 28 DSGVO), Region EU wo möglich, **keine Trainingsnutzung der Inputs**, Retention kurz oder null. Steht in der AI-Klausel des Beratungsvertrags.
2. **Datensparsamkeit vor dem Modell.** In den Prompt nur das, was der Abschnitt braucht. CVs, Bankdaten, vollständige Finanzpläne und NDA-fremde Partnertexte bleiben draußen, bis sie nötig sind.
3. **Recherche ohne Geheimnisse.** Abrufe an EPO / OpenAlex / CORDIS / Statistikquellen bekommen **Suchbegriffe**, keine Gesprächsnotizen und keine Firmengeheimnisse (`research_sources.md`).
4. **Getrennte Speicher.** Program Knowledge = öffentlich. Project Knowledge = pro Mandant, rollenbasiert, nach Projekt löschbar. Traces (z. B. LangSmith) ohne Klartext-Geheimnisse oder mit gekürzten Inputs; Zugriff nur intern.
5. **Glasbox.** Jeder Satz zeigt Quelle, oder „Recherche ungeprüft“, oder „Vorschlag Berater“. Code prüft Zitate. Der Berater gibt frei, bevor etwas den Kunden erreicht. Kein Auto-Submit.
6. **Pilot.** Bis DPA und Speicher stehen: nur öffentliche, synthetische oder ausdrücklich freigegebene Dossiers.
7. **GeschGehG / NDA.** Unveröffentlichte Technik und Patentpläne sind Geschäftsgeheimnisse. Die AI-Klausel und die freigegebene Tool-Liste sind die „angemessenen Geheimhaltungsmaßnahmen“.
8. **AI Act.** Antragscopilot ist nicht Annex-III-hochriskant; Pflicht vor allem Art.-4-Kompetenz der Nutzer. Kennzeichnung intern: „mit KI-Unterstützung erstellt“. Antragsteller haftet weiter (§ 264 StGB).

## Pitch-Satz

„Wir schicken eure Projektideen nicht ins freie Netz. Es gibt einen festen Provider mit Vertrag, EU-Option und ohne Training. Recherche läuft über öffentliche Patent- und Statistikquellen ohne eure Notizen. Was im Antrag steht, hat entweder der Kunde gesagt oder ihr explizit übernommen – und das könnt ihr Satz für Satz nachweisen.“

## Checkliste vor Pilot mit echten Daten

- [ ] AV-Vertrag (DPA) mit Modell-Provider, no-training, Retention dokumentiert
- [ ] EU-Region / EU-Option gewählt oder begründet
- [ ] AI-Klausel in Beratungsvertrag und Datenschutzerklärung (Art. 13)
- [ ] Mandanten-getrennter Dokumentenspeicher + Löschkonzept
- [ ] Art.-4-Schulung der schreibenden Berater
- [ ] Freigabe DSB / Rechtsberatung
