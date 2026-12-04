"""Grafik aus einer PDF-Seite (Marktgrafiken für Teil B stehen oft in Berichten von Verbänden und Behörden).
Kein KI-Aufruf: Der Code sucht die Seite über die Bildunterschrift und schneidet die größte Grafik der Seite aus.

Aufruf (für die Recherche-Prüfung):  python pdf_seite.py <datei.pdf> <seite> <datei_mit_bildunterschrift.txt>
→ JSON auf stdout: {"seite": 54, "zitat_gefunden": true, "grafik": true}   (seite 0 = keine Seite mit Grafik gefunden)
"""
import json
import re
import sys


def _kern(t):
    return re.sub(r"[^0-9a-zäöüß]", "", str(t or "").lower())


def _grafik_rechteck(page):
    """Größte Grafik der Seite (Vektordiagramm oder eingebettetes Bild) als Rechteck – oder None."""
    import pymupdf
    flaeche = abs(page.rect)
    rechtecke = []
    try:
        rechtecke += [pymupdf.Rect(r) for r in page.cluster_drawings()]
    except Exception:  # noqa: BLE001 – ältere PyMuPDF-Version oder defekte Seite
        pass
    try:
        rechtecke += [pymupdf.Rect(i["bbox"]) for i in page.get_image_info()]
    except Exception:  # noqa: BLE001
        pass
    # Seitenhintergründe, Linien und Logos zählen nicht: 6 % bis 85 % der Seite, nicht zu schmal
    gut = [r & page.rect for r in rechtecke if 0.06 * flaeche <= abs(r & page.rect) <= 0.85 * flaeche and (r & page.rect).width > 120 and (r & page.rect).height > 80]
    return max(gut, key=abs) if gut else None


def finde_seite(doc, seite, zitat):
    """Seite (1-basiert) mit Grafik: zuerst die gemeldete Seite und ihre Nachbarn, das Zitat (Bildunterschrift) muss dort stehen.
    → (seite oder 0, zitat_gefunden)"""
    k = _kern(zitat)[:80]
    n = doc.page_count
    reihenfolge = [s for s in (seite, seite + 1, seite - 1, seite + 2, seite - 2) if 1 <= s <= n] if seite else []
    reihenfolge += [s for s in range(1, min(n, 400) + 1) if s not in reihenfolge]
    if len(k) >= 20:
        for s in reihenfolge:
            if k in _kern(doc[s - 1].get_text()) and _grafik_rechteck(doc[s - 1]) is not None:
                return s, True
    # Bildunterschrift nicht gefunden: die gemeldete Seite gilt nur, wenn dort wirklich eine Grafik steht
    if seite and 1 <= seite <= n and _grafik_rechteck(doc[seite - 1]) is not None:
        return seite, False
    return 0, False


def grafik_png(doc, seite, dpi=170):
    """Größte Grafik der Seite als PNG, mit Rand für Titel, Achsenbeschriftung und Bildunterschrift. Ohne erkennbare Grafik: ganze Seite."""
    import pymupdf
    page = doc[seite - 1]
    r = _grafik_rechteck(page)
    if r is not None:
        r = pymupdf.Rect(r.x0 - 28, r.y0 - 44, r.x1 + 28, r.y1 + 44) & page.rect
    return page.get_pixmap(dpi=dpi, clip=r).tobytes("png")


def aus_url(url, seite):
    """PDF abrufen und die Grafik der Seite als PNG liefern (für die Übernahme in der Berater-App)."""
    import urllib.request

    import pymupdf
    req = urllib.request.Request(url.split("#")[0], headers={"User-Agent": "Mozilla/5.0 (compatible; Glasbox-Recherchepruefung)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        daten = r.read()
    return grafik_png(pymupdf.open(stream=daten, filetype="pdf"), seite)


if __name__ == "__main__":
    import pymupdf
    sys.stdout.reconfigure(encoding="utf-8")
    d = pymupdf.open(sys.argv[1])
    s, ok = finde_seite(d, int(sys.argv[2] or 0), open(sys.argv[3], encoding="utf-8").read())
    print(json.dumps({"seite": s, "zitat_gefunden": ok, "grafik": bool(s)}))
