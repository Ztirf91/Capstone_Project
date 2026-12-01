# Recherchequellen (Program Knowledge – öffentlich)

Treffer aus diesen Quellen sind **Klasse 2**: Status `ungeprüft`, nur auf dem Beraterblatt. In den Antrag (A6/A7, A1 Marktbedarf, B1) erst nach Freigabe durch den Berater. Recherche-Aufrufe erhalten **Suchbegriffe**, keine Gesprächsnotizen und keine Firmengeheimnisse.

## Stand der Technik – Patente und Papers

| Quelle | URL | Wofür | Abschnitt |
|---|---|---|---|
| Espacenet | https://worldwide.espacenet.com/ | Schnelle Patentsuche, manuell oder als Quercheck | A6, A7, A9 |
| EPO Open Patent Services (OPS) | https://www.epo.org/en/searching-for-patents/data/web-services/ops | API: bibliografisch, Volltext; Free Tier bis ca. 4 GB/Woche | A6, A7 |
| DPMA register / DEPATIS | https://www.dpma.de/recherchieren/ | Deutsche Schutzrechte | A6, A9 |
| DPMAconnectPlus | https://www.dpma.de/recherchieren/datenabgabe/dpmaconnectplus | Automatisierung Register/DEPATIS (Vertrag, Anschlussgebühr) | A6, A9 |
| OpenAlex | https://openalex.org/ | Papers, Institutionen; kostenlose API (Abstracts teils lückenhaft) | A6, A7 |
| Google Patents | https://patents.google.com/ | Manuelle Querprüfung, nicht alleinige Quelle | A6, A7 |

## Markt, Mengen, Branchenbedarf

Domänenabhängig erweitern. Beispiel Windenergie / Carbonfaser-Recycling (Fall RotorFaser):

| Quelle | URL | Wofür | Abschnitt |
|---|---|---|---|
| UBA: Rückbau-/Recyclingstandards Rotorblätter | https://www.umweltbundesamt.de/system/files/medien/479/publikationen/texte_92-2022_entwicklung_von_rueckbau-_und_recyclingstandards_fuer_rotorblaetter_0.pdf | Mengenprognosen GFK/CFK bis 2040 | A1, B1, B4 |
| energieforschung.de: Rotorblatt-Recycling | https://www.energieforschung.de/de/aktuelles/projekteinblicke/recycling-rotorblaetter-windenergieanlagen-ressourcen-glasfasern-kohlenstofffasern | Rückbaumengen, Carbonfaser-Preise, Verfahren | A1, A6, B1 |
| RDRWind Daten & Fakten | https://www.rdrwind.de/daten-fakten/ | EoL-Prognosen aus Marktstammdatenregister | A1, B1 |
| Marktstammdatenregister | https://www.marktstammdatenregister.de/ | Anlagenbestand Wind | A1 |
| UBA Faserverbundwerkstoffe | https://www.umweltbundesamt.de/faserverbundwerkstoffe-zukunftsmaterial-offener | CFK-Abfallmengen, Verwertungspfad | A1, A6 |

## Vergleichbare Förderprojekte

| Quelle | URL | Wofür | Abschnitt |
|---|---|---|---|
| CORDIS | https://cordis.europa.eu/ | EU-Projekte, Abstracts, Partner | A6, A7 |
| CORDIS Datalab / API | https://cordis.europa.eu/datalab/de | Automatisierter Abruf (Registrierung) | A6 |
| Förderkatalog des Bundes | https://foerderportal.bund.de/foekat | Deutsche Projektlandschaft | A6, A7 |
| Förderdatenbank XML-Export | https://www.foerderdatenbank.de/FDB/Content/DE/FAQ/05-export-foerderdatenbank.html | Programmwissen (nicht Projektmarkt) | Program Knowledge |

## Normen / Prüfvorschläge

Nur als **Vorschlagsliste** auf dem Beraterblatt. Nie als „das Projekt prüft nach X“, solange der Kunde X nicht bestätigt hat. Typische Einstiege: DIN/ISO Zugversuch für Fasern (genaue Nummer nach kurzer Recherche + Freigabe).

## Ausgabeformat je Treffer

```
verfahren | parameter (Einheit) | grenze / Wert | url | abrufdatum | status: ungeprüft
```

## Trennung

- **Program Knowledge** (Richtlinie, Schema, diese Datei): dauerhaft, versioniert.
- **Recherchetreffer**: projektbezogen, flüchtig, ungeprüft bis zur Übernahme.
- **Project Knowledge**: nur Kundendaten; nie in öffentliche Recherche-APIs legen.
