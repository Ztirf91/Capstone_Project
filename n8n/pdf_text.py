"""Text aus einer PDF-Datei (für die Zitatprüfung der Recherche im lokalen Ablauf).
Aufruf: python pdf_text.py <datei.pdf>   → Text auf stdout (UTF-8). Höchstens 400 Seiten."""
import sys

from pypdf import PdfReader

sys.stdout.reconfigure(encoding="utf-8")
r = PdfReader(sys.argv[1])
print("\n".join((s.extract_text() or "") for s in r.pages[:400]))
