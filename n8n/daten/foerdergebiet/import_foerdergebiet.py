"""Nachprüfbarer Import: ZIM-Regionalstatus je Kreis, Gemeinden und PLZ → Kreis.

Quellen (werden heruntergeladen bzw. aus --roh gelesen):
  GRW  Koordinierungsrahmen der GRW ab Januar 2026, Anhang 5 „Regionalfördergebiet im Zeitraum vom 1. Januar 2022 bis 31. Dezember 2027“
       (PDF-Seiten 87–101). Die ZIM-Richtlinie 2025 (A5.2.1, Fußnote 68) verweist noch auf „Anhang 10“; in der verwendeten
       GRW-Fassung steht die Gebietsliste in Anhang 5.
  GV   Destatis Gemeindeverzeichnis (GV-ISys), Auszug Gebietsstand 30.06.2026 – amtliche Kreise und Gemeinden mit Schlüsseln.
  PLZ  GeoNames Postal Codes DE (CC BY 4.0, www.geonames.org) – Zustell-PLZ mit Ort und Kreisschlüssel; nur Kreisschlüssel,
       die im Destatis-Verzeichnis existieren, werden übernommen.

Regel (ZIM-RL 2025, Fußnote 68): strukturschwach = Landkreise und kreisfreie Städte, die ganz oder teilweise zum
GRW-Fördergebiet gehören. Jeder in Anhang 5 genannte Kreis → „ja“ (Fördergebietsart C/D und GRW-Sätze sind dafür unerheblich).
Alle übrigen Kreise → „nein“, weil Anhang 5 die Kulisse 2022–2027 für alle Länder abschließend auflistet (Baden-Württemberg
und Hamburg sind darin nicht enthalten).

Aufruf:  python import_foerdergebiet.py [--roh ORDNER]
Ausgabe: kreise_zim.json, gemeinden.json, plz_kreis.json, import_bericht.md (im Ordner dieses Skripts)
"""
import argparse, collections, datetime as dt, io, json, re, sys, unicodedata, urllib.request, zipfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
URL = {
    "grw": "https://www.bundeswirtschaftsministerium.de/Redaktion/DE/Downloads/G/koordinierungsrahmen-der-grw-ab-januar-2026.pdf?__blob=publicationFile&v=10",
    "gv": "https://www.destatis.de/DE/Themen/Laender-Regionen/Regionales/Gemeindeverzeichnis/Administrativ/Archiv/GVAuszugQ/AuszugGV2QAktuell.xlsx?__blob=publicationFile",
    "plz": "https://download.geonames.org/export/zip/DE.zip",
}
DATEI = {"grw": "grw2026.pdf", "gv": "AuszugGV2QAktuell.xlsx", "plz": "DE.zip"}
KULISSE = {"von": "2022-01-01", "bis": "2027-12-31"}
LAND = {"01": "Schleswig-Holstein", "02": "Hamburg", "03": "Niedersachsen", "04": "Bremen", "05": "Nordrhein-Westfalen", "06": "Hessen",
        "07": "Rheinland-Pfalz", "08": "Baden-Württemberg", "09": "Bayern", "10": "Saarland", "11": "Berlin", "12": "Brandenburg",
        "13": "Mecklenburg-Vorpommern", "14": "Sachsen", "15": "Sachsen-Anhalt", "16": "Thüringen"}

# Anhang 5, Kreisebene: (Land, Name wie im Anhang, "kf" = kreisfreie Stadt / "lk" = Landkreis/Kreis, PDF-Seite, Teilgebiet?)
# Teilgebiet = im Anhang nur mit „davon/ohne“ einzelner Gemeinden, Ortsteile, Bezirke oder Straßen genannt.
GRW = [
    ("09", "Cham", "lk", 87, True), ("09", "Freyung-Grafenau", "lk", 87, True), ("09", "Hof", "kf", 87, False), ("09", "Hof", "lk", 87, False),
    ("09", "Kronach", "lk", 87, False), ("09", "Neustadt a. d. Waldnaab", "lk", 87, False), ("09", "Regen", "lk", 87, False),
    ("09", "Schwandorf", "lk", 87, True), ("09", "Tirschenreuth", "lk", 87, False), ("09", "Weiden", "kf", 87, False),
    ("09", "Wunsiedel i. Fichtelgebirge", "lk", 87, False),
    ("11", "Berlin", "kf", 88, True),
    ("12", "Barnim", "lk", 89, False), ("12", "Brandenburg an der Havel", "kf", 89, False), ("12", "Cottbus", "kf", 89, False),
    ("12", "Dahme-Spreewald", "lk", 89, False), ("12", "Elbe-Elster", "lk", 89, False), ("12", "Frankfurt (Oder)", "kf", 89, False),
    ("12", "Havelland", "lk", 89, False), ("12", "Märkisch-Oderland", "lk", 89, False), ("12", "Oberhavel", "lk", 89, False),
    ("12", "Oberspreewald-Lausitz", "lk", 89, False), ("12", "Oder-Spree", "lk", 89, False), ("12", "Ostprignitz-Ruppin", "lk", 89, False),
    ("12", "Potsdam", "kf", 89, False), ("12", "Potsdam-Mittelmark", "lk", 89, False), ("12", "Prignitz", "lk", 89, False),
    ("12", "Spree-Neiße", "lk", 89, False), ("12", "Teltow-Fläming", "lk", 89, False), ("12", "Uckermark", "lk", 89, False),
    ("04", "Bremen", "kf", 89, False), ("04", "Bremerhaven", "kf", 89, False),
    ("06", "Odenwaldkreis", "lk", 90, False), ("06", "Vogelsbergkreis", "lk", 90, False), ("06", "Waldeck-Frankenberg", "lk", 90, False),
    ("06", "Werra-Meißner-Kreis", "lk", 90, False),
    ("13", "Ludwigslust-Parchim", "lk", 90, False), ("13", "Mecklenburgische Seenplatte", "lk", 90, False), ("13", "Nordwestmecklenburg", "lk", 90, False),
    ("13", "Rostock", "kf", 90, False), ("13", "Rostock", "lk", 91, False), ("13", "Schwerin", "kf", 91, False),
    ("13", "Vorpommern-Greifswald", "lk", 91, False), ("13", "Vorpommern-Rügen", "lk", 92, False),
    ("03", "Ammerland", "lk", 92, False), ("03", "Aurich", "lk", 92, False), ("03", "Cloppenburg", "lk", 92, False), ("03", "Cuxhaven", "lk", 92, False),
    ("03", "Delmenhorst", "kf", 92, False), ("03", "Diepholz", "lk", 92, False), ("03", "Emden", "kf", 92, False), ("03", "Friesland", "lk", 92, False),
    ("03", "Goslar", "lk", 92, False), ("03", "Göttingen", "lk", 92, False), ("03", "Hameln-Pyrmont", "lk", 92, False), ("03", "Heidekreis", "lk", 92, False),
    ("03", "Helmstedt", "lk", 92, False), ("03", "Holzminden", "lk", 92, False), ("03", "Leer", "lk", 92, False), ("03", "Lüchow-Dannenberg", "lk", 92, False),
    ("03", "Nienburg (Weser)", "lk", 92, False), ("03", "Northeim", "lk", 92, False), ("03", "Oldenburg", "kf", 92, False), ("03", "Oldenburg", "lk", 92, False),
    ("03", "Osnabrück", "kf", 92, False), ("03", "Osnabrück", "lk", 92, False), ("03", "Osterholz", "lk", 92, False), ("03", "Rotenburg (Wümme)", "lk", 93, False),
    ("03", "Schaumburg", "lk", 93, False), ("03", "Uelzen", "lk", 93, False), ("03", "Wesermarsch", "lk", 93, False), ("03", "Wilhelmshaven", "kf", 93, False),
    ("03", "Wittmund", "lk", 93, False),
    ("05", "Bielefeld", "kf", 93, True), ("05", "Bochum", "kf", 93, False), ("05", "Bottrop", "kf", 93, False), ("05", "Dortmund", "kf", 93, False),
    ("05", "Duisburg", "kf", 93, False), ("05", "Düren", "lk", 93, True), ("05", "Ennepe-Ruhr-Kreis", "lk", 94, False), ("05", "Essen", "kf", 94, False),
    ("05", "Euskirchen", "lk", 94, True), ("05", "Gelsenkirchen", "kf", 94, False), ("05", "Hagen", "kf", 94, False), ("05", "Hamm", "kf", 94, False),
    ("05", "Heinsberg", "lk", 94, False), ("05", "Herford", "lk", 94, False), ("05", "Herne", "kf", 94, False), ("05", "Hochsauerlandkreis", "lk", 94, False),
    ("05", "Höxter", "lk", 94, False), ("05", "Kleve", "lk", 94, False), ("05", "Lippe", "lk", 95, False), ("05", "Märkischer Kreis", "lk", 95, False),
    ("05", "Mönchengladbach", "kf", 95, False), ("05", "Mülheim an der Ruhr", "kf", 95, False), ("05", "Oberbergischer Kreis", "lk", 95, False),
    ("05", "Oberhausen", "kf", 95, False), ("05", "Paderborn", "lk", 95, True), ("05", "Recklinghausen", "lk", 95, False), ("05", "Remscheid", "kf", 95, False),
    ("05", "Solingen", "kf", 95, False), ("05", "Städteregion Aachen", "lk", 95, True), ("05", "Unna", "lk", 95, False), ("05", "Viersen", "lk", 95, False),
    ("05", "Wesel", "lk", 95, False), ("05", "Wuppertal", "kf", 96, False),
    ("07", "Ahrweiler", "lk", 96, False), ("07", "Altenkirchen (Westerwald)", "lk", 96, False), ("07", "Bad Kreuznach", "lk", 96, False),
    ("07", "Bernkastel-Wittlich", "lk", 96, False), ("07", "Birkenfeld", "lk", 96, False), ("07", "Cochem-Zell", "lk", 96, False),
    ("07", "Donnersbergkreis", "lk", 96, False), ("07", "Kaiserslautern", "kf", 96, False), ("07", "Kaiserslautern", "lk", 96, False),
    ("07", "Kusel", "lk", 96, False), ("07", "Pirmasens", "kf", 96, False), ("07", "Rhein-Hunsrück-Kreis", "lk", 96, False),
    ("07", "Südwestpfalz", "lk", 96, False), ("07", "Trier", "kf", 96, False), ("07", "Vulkaneifel", "lk", 96, False), ("07", "Worms", "kf", 97, False),
    ("07", "Zweibrücken", "kf", 97, False),
    ("10", "Merzig-Wadern", "lk", 97, False), ("10", "Neunkirchen", "lk", 97, False), ("10", "Regionalverband Saarbrücken", "lk", 97, True),
    ("10", "Saarlouis", "lk", 97, True), ("10", "Saarpfalz-Kreis", "lk", 97, True), ("10", "St. Wendel", "lk", 97, True),
    ("14", "Bautzen", "lk", 97, False), ("14", "Chemnitz", "kf", 97, False), ("14", "Dresden", "kf", 98, False), ("14", "Erzgebirgskreis", "lk", 98, False),
    ("14", "Görlitz", "lk", 98, False), ("14", "Leipzig", "kf", 98, False), ("14", "Leipzig", "lk", 98, False), ("14", "Meißen", "lk", 98, False),
    ("14", "Mittelsachsen", "lk", 98, False), ("14", "Nordsachsen", "lk", 98, False), ("14", "Sächsische Schweiz-Osterzgebirge", "lk", 98, False),
    ("14", "Vogtlandkreis", "lk", 98, False), ("14", "Zwickau", "lk", 99, False),
    ("15", "Altmarkkreis Salzwedel", "lk", 99, False), ("15", "Anhalt-Bitterfeld", "lk", 99, False), ("15", "Börde", "lk", 99, False),
    ("15", "Burgenlandkreis", "lk", 99, False), ("15", "Dessau-Roßlau", "kf", 99, False), ("15", "Halle (Saale)", "kf", 99, False),
    ("15", "Harz", "lk", 99, False), ("15", "Jerichower Land", "lk", 99, False), ("15", "Magdeburg", "kf", 99, False),
    ("15", "Mansfeld-Südharz", "lk", 99, False), ("15", "Saalekreis", "lk", 99, False), ("15", "Salzlandkreis", "lk", 99, False),
    ("15", "Stendal", "lk", 99, False), ("15", "Wittenberg", "lk", 99, False),
    ("01", "Dithmarschen", "lk", 99, False), ("01", "Flensburg", "kf", 99, False), ("01", "Kiel", "kf", 99, False), ("01", "Lübeck", "kf", 100, False),
    ("01", "Neumünster", "kf", 100, False), ("01", "Nordfriesland", "lk", 100, False), ("01", "Ostholstein", "lk", 100, False),
    ("01", "Pinneberg", "lk", 100, True), ("01", "Plön", "lk", 100, False), ("01", "Rendsburg-Eckernförde", "lk", 100, False),
    ("01", "Schleswig-Flensburg", "lk", 100, False), ("01", "Steinburg", "lk", 100, False),
    ("16", "Altenburger Land", "lk", 100, False), ("16", "Eichsfeld", "lk", 100, False), ("16", "Eisenach", "kf", 100, False),
    ("16", "Erfurt", "kf", 100, False), ("16", "Gera", "kf", 100, False), ("16", "Gotha", "lk", 100, False), ("16", "Greiz", "lk", 100, False),
    ("16", "Hildburghausen", "lk", 100, False), ("16", "Ilm-Kreis", "lk", 100, False), ("16", "Jena", "kf", 100, False),
    ("16", "Kyffhäuserkreis", "lk", 100, False), ("16", "Nordhausen", "lk", 100, False), ("16", "Saale-Holzland-Kreis", "lk", 100, False),
    ("16", "Saale-Orla-Kreis", "lk", 101, False), ("16", "Saalfeld-Rudolstadt", "lk", 101, False), ("16", "Schmalkalden-Meiningen", "lk", 101, False),
    ("16", "Sömmerda", "lk", 101, False), ("16", "Sonneberg", "lk", 101, False), ("16", "Suhl", "kf", 101, False),
    ("16", "Unstrut-Hainich-Kreis", "lk", 101, False), ("16", "Wartburgkreis", "lk", 101, False), ("16", "Weimar", "kf", 101, False),
    ("16", "Weimarer Land", "lk", 101, False),
]
# Gebietsänderungen nach Erstellung der Kulisse: im Anhang genannt, als Kreis nicht mehr vorhanden → Gebiet liegt heute in …
NACHFOLGER = {("16", "Eisenach", "kf"): ("16063", "Eingliederung der Stadt Eisenach in den Wartburgkreis zum 01.07.2021 (Thüringer Gesetz vom 23.06.2021)")}


def norm(s):
    s = unicodedata.normalize("NFKC", s).replace("β", "ß").lower()
    s = re.sub(r",\s*(stadt|landeshauptstadt|hansestadt|wissenschaftsstadt|universitätsstadt|kreisfreie stadt|klingenstadt)\b", "", s)
    s = re.sub(r"\b(freie und hansestadt|hansestadt|regionalverband|städteregion|landkreis|kreis)\b", " ", s) if not s.endswith("kreis") else s
    s = s.replace("ß", "ss").replace("i.d.opf.", "").replace("a.d.", "a d ").replace("a. d.", "a d ").replace("i.", "i ")
    return re.sub(r"[^a-z0-9äöü]+", "", s)


def schlicht(s):
    return re.sub(r"[^a-z0-9äöü]+", "", unicodedata.normalize("NFKC", s).replace("β", "ß").lower().replace("ß", "ss"))


def laden(roh, schluessel):
    p = roh / DATEI[schluessel] if roh else None
    if p and p.exists():
        return p.read_bytes()
    with urllib.request.urlopen(urllib.request.Request(URL[schluessel], headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as r:
        daten = r.read()
    if roh:
        roh.mkdir(parents=True, exist_ok=True); (roh / DATEI[schluessel]).write_bytes(daten)
    return daten


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--roh", help="Ordner mit/für Rohdateien (werden sonst heruntergeladen)"); a = ap.parse_args()
    roh = Path(a.roh) if a.roh else None
    bericht = [f"# Import Fördergebiet ZIM – {dt.date.today().isoformat()}", ""]

    # 1) GRW-PDF: Anhang 5 prüfen (Seite, Überschrift, jeder Name steht im Text)
    from pypdf import PdfReader
    pdf = PdfReader(io.BytesIO(laden(roh, "grw")))
    seiten = {i + 1: (pdf.pages[i].extract_text() or "") for i in range(86, len(pdf.pages))}
    assert "Anhang 5" in seiten[87] and "1. Januar 2022" in seiten[87] and "31. Dezember 2027" in seiten[87], "Anhang 5 nicht auf PDF-Seite 87"
    anhang = schlicht(" ".join(seiten.values()))
    fehlt_im_pdf = [n for _, n, _, s, _ in GRW if schlicht(n.replace("Regionalverband ", "").replace("Städteregion ", "")) not in anhang]
    bericht += ["## Quelle GRW", f"- {URL['grw']}", "- Anhang 5 „Regionalfördergebiet im Zeitraum vom 1. Januar 2022 bis 31. Dezember 2027“, PDF-Seiten 87–101",
                "- ZIM-RL 2025 Fußnote 68 verweist auf „Anhang 10“ – in dieser GRW-Fassung steht die Gebietsliste in Anhang 5.",
                f"- {len(GRW)} Kreiseinträge übertragen; im PDF-Text nicht wiedergefunden: {fehlt_im_pdf or 'keine'}", ""]

    # 2) Destatis: Kreise und Gemeinden
    import openpyxl
    wb = openpyxl.load_workbook(io.BytesIO(laden(roh, "gv")), read_only=True)
    ws = wb[[n for n in wb.sheetnames if n.startswith("Onlineprodukt")][0]]
    stand = re.search(r"am (\d\d\.\d\d\.\d{4})", str(next(ws.iter_rows(max_row=1, values_only=True))[0])).group(1)
    kreise, gemeinden = {}, []
    for r in ws.iter_rows(min_row=7, values_only=True):
        if r[0] == "40":
            kreise[r[2] + r[3] + r[4]] = {"name": r[7], "art": {"41": "Kreisfreie Stadt", "42": "Stadtkreis", "43": "Kreis", "44": "Landkreis", "45": "Regionalverband"}[r[1]], "typ": "kf" if r[1] in ("41", "42") else "lk"}
        elif r[0] == "60":
            gemeinden.append({"ags": r[2] + r[3] + r[4] + r[6], "name": r[7], "kreis": r[2] + r[3] + r[4], "plz_verwaltung": str(r[13] or "").zfill(5) if r[13] else ""})
    bericht += ["## Quelle Gemeindeverzeichnis", f"- {URL['gv']}", f"- Gebietsstand {stand}: {len(kreise)} Kreise, {len(gemeinden)} Gemeinden", ""]

    # 3) Abgleich Anhang 5 → Kreisschlüssel
    zuordnung, ungeklaert = collections.defaultdict(list), []
    for land, name, typ, seite, teil in GRW:
        if (land, name, typ) in NACHFOLGER:
            ks, grund = NACHFOLGER[(land, name, typ)]
            zuordnung[ks].append({"eintrag": f"{name} ({'kreisfreie Stadt' if typ == 'kf' else 'Landkreis/Kreis'})", "seite": seite, "teilgebiet": teil, "hinweis": grund}); continue
        treffer = [k for k, v in kreise.items() if k[:2] == land and v["typ"] == typ and norm(v["name"]) == norm(name)]
        if len(treffer) != 1:
            treffer = [k for k, v in kreise.items() if k[:2] == land and v["typ"] == typ and (norm(v["name"]).startswith(norm(name)) or norm(name).startswith(norm(v["name"])))]
        if len(treffer) == 1:
            zuordnung[treffer[0]].append({"eintrag": f"{name} ({'kreisfreie Stadt' if typ == 'kf' else 'Landkreis/Kreis'})", "seite": seite, "teilgebiet": teil})
        else:
            ungeklaert.append(f"{LAND[land]}: {name} ({typ}) → {len(treffer)} Treffer {treffer}")
    erstellt = dt.date.today().isoformat()
    out = {}
    for ks, v in sorted(kreise.items()):
        e = {"kreis": ks, "name": v["name"], "art": v["art"], "land": LAND[ks[:2]], "gueltig_von": KULISSE["von"], "gueltig_bis": KULISSE["bis"],
             "datenstand_gebiet": stand, "quelle": "GRW-Koordinierungsrahmen ab Januar 2026, Anhang 5 (Kulisse 2022–2027); Kreise: Destatis GV-ISys"}
        if ks in zuordnung:
            e.update(zim_region="ja", fundstelle="; ".join(f"Anhang 5, PDF-Seite {z['seite']}: {z['eintrag']}" + (" – Teilgebiet" if z["teilgebiet"] else "") + (f" ({z['hinweis']})" if z.get("hinweis") else "") for z in zuordnung[ks]))
        else:
            e.update(zim_region="nein" if not ungeklaert else "ungeklärt", fundstelle="in Anhang 5 nicht genannt (Liste für alle Länder vollständig geprüft)")
        out[ks] = e
    bericht += ["## Abgleich", f"- Kreise mit ZIM-Regionalstatus „ja“: {sum(1 for e in out.values() if e['zim_region'] == 'ja')}",
                f"- „nein“: {sum(1 for e in out.values() if e['zim_region'] == 'nein')}", f"- ungeklärte Anhang-Einträge: {ungeklaert or 'keine'}",
                "- Gebietsänderung: " + "; ".join(f"{n[1]} → {v[0]} {kreise[v[0]]['name']}: {v[1]}" for n, v in NACHFOLGER.items()), ""]

    # 4) PLZ → Kreis (GeoNames, nur gültige Kreisschlüssel)
    z = zipfile.ZipFile(io.BytesIO(laden(roh, "plz")))
    plz, verworfen = collections.defaultdict(lambda: {"orte": collections.defaultdict(set)}), collections.Counter()
    for zeile in z.read("DE.txt").decode("utf-8").splitlines():
        f = zeile.split("\t")
        p, ort, ks = f[1].zfill(5), f[2], f[8]
        if ks not in kreise:
            verworfen[ks or "(leer)"] += 1; continue
        plz[p]["orte"][ks].add(ort)
    for g in gemeinden:  # Verwaltungs-PLZ aus Destatis ergänzen
        if g["plz_verwaltung"]:
            plz[g["plz_verwaltung"]]["orte"][g["kreis"]].add(re.sub(r",.*$", "", g["name"]))
    plz_out = {p: {ks: sorted(o) for ks, o in v["orte"].items()} for p, v in sorted(plz.items())}
    mehrdeutig = {p: list(v) for p, v in plz_out.items() if len(v) > 1}
    kreise_ohne_plz = [f"{k} {v['name']}" for k, v in kreise.items() if not any(k in x for x in plz_out.values())]
    bericht += ["## PLZ", f"- {URL['plz']} (CC BY 4.0, GeoNames) + Verwaltungs-PLZ aus Destatis", f"- {len(plz_out)} PLZ, davon {len(mehrdeutig)} in mehreren Kreisen (→ Gemeindeauswahl)",
                f"- verworfene GeoNames-Zeilen mit unbekanntem Kreisschlüssel: {dict(verworfen) or 'keine'}", f"- Kreise ohne PLZ-Treffer: {kreise_ohne_plz or 'keine'}",
                "- Datenlücke: GeoNames ist nicht amtlich; einzelne Zustell-PLZ (Großkunden, Postfächer) und neu vergebene PLZ fehlen. Für diese Standorte gilt der Weg über die Auswahl der amtlichen Gemeinde.", ""]
    meta = {"erstellt": erstellt, "kulisse": KULISSE, "gebietsstand": stand, "quellen": URL,
            "hinweis": "ZIM-RL 2025 Fußnote 68 verweist auf Anhang 10; in der GRW-Fassung ab Januar 2026 steht die Gebietsliste in Anhang 5."}
    (HIER / "kreise_zim.json").write_text(json.dumps({"meta": meta, "kreise": out}, ensure_ascii=False, indent=1), encoding="utf-8")
    (HIER / "gemeinden.json").write_text(json.dumps({"meta": meta, "gemeinden": [[g["ags"], g["name"], g["kreis"]] for g in gemeinden]}, ensure_ascii=False), encoding="utf-8")
    (HIER / "plz_kreis.json").write_text(json.dumps({"meta": {**meta, "lizenz_plz": "GeoNames CC BY 4.0 (www.geonames.org)"}, "plz": plz_out}, ensure_ascii=False), encoding="utf-8")
    (HIER / "import_bericht.md").write_text("\n".join(bericht), encoding="utf-8")
    print("\n".join(bericht))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
