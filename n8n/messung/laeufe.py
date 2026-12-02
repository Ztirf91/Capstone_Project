"""Messläufe je Stufe: drei feste Fälle, je N Läufe, parallel je Fall.

  python n8n/messung/laeufe.py --stufe stufe0 --n 3
Ergebnis: n8n/messung/<stufe>/<fall>/lauf<i>/ (ergebnis.json, roh_ki_antworten.json, docx)
Auswertung: python n8n/messung/kennzahlen.py
"""
import argparse
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

N8N = Path(__file__).resolve().parent.parent
PW = N8N / "knowledge" / "projektwissen"
FAELLE = {  # feste Messfälle – nicht ändern, sonst sind die Stufen nicht vergleichbar
    "B_runde2_planung": ["--fall", str(PW / "fall_b_faserkreis_runde2.json"), "--planung", str(PW / "fall_b_faserkreis_planung.json")],
    "C_blindtest": ["--fall", str(PW / "fall_c_klarnaht.json")],
    "D_runde2": ["--fall", str(PW / "fall_d_ionfolie_rudolstadt_runde2.json")],
}


def fall_laufen(name, args, stufe, n):
    zeilen = []
    for i in range(1, n + 1):
        out = N8N / "messung" / stufe / name / f"lauf{i}"
        if (out / "ergebnis.json").exists():
            zeilen.append(f"{name} lauf{i}: vorhanden, übersprungen")
            continue
        env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")  # Windows: Kindausgabe sonst cp1252
        r = subprocess.run([sys.executable, str(N8N / "run_copilot.py"), *args, "--out", str(out), "--stufe", stufe],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", env=env)
        letzte = ((r.stdout or "").strip().splitlines() or ["–"])[-1][:160]
        zeilen.append(f"{name} lauf{i}: {'OK' if r.returncode == 0 else 'FEHLER ' + (r.stderr or '').strip()[-400:]} | {letzte}")
        print(zeilen[-1], flush=True)
    return zeilen


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stufe", required=True)
    ap.add_argument("--n", type=int, default=3)
    a = ap.parse_args()
    with ThreadPoolExecutor(max_workers=len(FAELLE)) as ex:
        list(ex.map(lambda kv: fall_laufen(kv[0], kv[1], a.stufe, a.n), FAELLE.items()))
    print("fertig:", a.stufe)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
