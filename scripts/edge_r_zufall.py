#!/usr/bin/env python3
"""Edge in R gegen einen Zufalls-Einstieg (13.12.2026, Easy-Auftrag).

Grundlage für die kommende Präregistrierung („Setup schlägt zufälligen
Einstieg nach Kosten um mindestens 0,3 R", n ≥ 150, spätestens 30.06.2027).
NEUES, EIGENES Skript — `evaluate.py` (SHA-gepinnt), Score, Filter, Sammlung
und Workflows der Auswertung bleiben unangetastet. Es wird von nichts
aufgerufen außer vom manuellen Workflow `edge_r_kurse.yml` (nur Abruf +
Abdeckung, nie Auswertung).

ZWEI MODI, die nie gemischt werden:
  --kurse-holen : eigene Kursbasis (Open/High/Low/Close, ganzes Universum aus
                  config.MARKETS, 2 Jahre, ``auto_adjust=True`` wie
                  ``evaluate.fetch_prices``). Schreibt NUR nach ``--kurse``.
  --abdeckung   : NUR Abdeckung (Ticker mit/ohne Kurse, fehlende Opens je
                  Markt, Fälle mit berechenbarem Einstieg, Zufalls-Kandidaten
                  je Tag). KEINE Ergebnis-Kennzahl.
  --auswerten   : volle Rechnung (Mittel, t, Ticker-Block-Untergrenze, Holm).
                  Bewusst NUR auf ausdrücklichen Aufruf — der Workflow ruft
                  ihn nie auf (per Test erzwungen).

REGELN (Easy-Auftrag, wörtlich umgesetzt):
  1. Einstieg = Eröffnungskurs der ersten Sitzung NACH dem Anlage-Zeitpunkt,
     bestimmt über die KURSREIHE des Tickers (nicht über market_calendar —
     der kennt nur gemeinsame Schließtage): erster Kurstag, dessen Sitzung
     nach ``created_utc`` öffnet (s. ``erster_einstiegs_index``).
  2. Stopp/Ziel = absolute Marken des Records (``invalidation_price``,
     ``target_zone.low``). R = (Ausstieg − Einstieg) ÷ (Einstieg − Stopp).
     Eröffnung ≤ Stopp bzw. ≥ Ziel → Ausstieg zur Eröffnung.
  3. Ziel/Invalidierung EXAKT wie ``forward_collection.py:247–270``
     (Schlusskurs ≤ Stopp / ≥ Ziel-Unterkante, beides am selben Tag =
     Invalidierung), Ausstieg zum Schlusskurs dieses Tages; sonst Schluss-
     kurs am 10. Handelstag ab Einstieg (Einstiegstag = Tag 1).
  4. Kosten je Markt (``KOSTEN_PROZENT``) je Hin- und Rückweg, in R.
  5. Zufall: gleicher Einstiegstag, zufällige ANDERE Aktie desselben Markts
     mit Kursen, gleiche relative Stopp-/Zielabstände (% vom Plan-Einstieg
     ``entry_close`` des Records), Regeln 1–4. ``ZIEHUNGEN`` je Fall, fester
     Seed, je Fall eigener, reihenfolgeunabhängiger Zufallsstrom.
  6. Kennzahl je Fall: Setup-R − mittleres Zufalls-R.

SCHREIBSCHUTZ: ``--out`` und ``--kurse`` (beim Abruf) werden IM REPO immer
verweigert (data/, docs/, Wurzel, alles) — Lehre aus dem ``--out``-Risiko in
``auswertung_stichtage.py`` (Repo-Wurzel war dort offen).
"""
from __future__ import annotations

import argparse
import datetime as _dt
import json
import math
import random
import statistics
import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

import repo_path  # noqa: F401 — EIN Pfad-Baustein (Repo-Root + scripts/)

REPO_ROOT = repo_path.REPO_ROOT

# ---------------------------------------------------------------------------
# ZENTRALE PARAMETER — hier ändern, nirgends sonst.
# ---------------------------------------------------------------------------
KOSTEN_PROZENT: Dict[str, float] = {"US": 0.10, "DE": 0.30}   # je Hin+Rück
HORIZONT_TAGE = 10            # = forward_collection.HORIZON_DAYS (per Test)
ZIEHUNGEN = 200               # Zufalls-Einstiege je Fall
SEED = 20260728               # wie EVAL_SEED
JAHRE = 2                     # Kurshistorie beim Abruf
BOOTSTRAP_ZIEHUNGEN = 10_000
CI_NIVEAU = 0.975

# H-EDGE-1 — Präregistrierung (docs/validation_registry.md, Abschnitt
# „H-EDGE-1"). Per Test gegen die Registry gepinnt; Änderung nur per
# neuer, datierter Easy-Entscheidung.
H_EDGE_1 = {
    "stichtag_utc": "2026-12-15T00:00:00Z",  # nur Records mit created_utc >= Stichtag
    "schwelle_r": 0.3,                        # Mittel(Setup-R − Zufall-R) >= 0,3 R
    "t_min": 3.0,                             # t > 3
    "n_min": 150,                             # rechenbare Fälle für die Auswertung
    "spaetestens": "2027-06-30",              # sonst bei n < 150: nicht entscheidbar
}

# Sitzungs-Eröffnung je Markt (Ortszeit) — dieselben Werte wie in_session.py.
_TZ = {"US": "America/New_York", "DE": "Europe/Berlin"}


def _oeffnung(markt: str) -> _dt.time:
    import in_session as ins  # noqa: PLC0415 — stdlib-only Modul
    return ins.MARKET_OPEN[markt]


def _finite(x) -> bool:
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


# ---------------------------------------------------------------------------
# Schreibschutz
# ---------------------------------------------------------------------------
def pfad_verboten(pfad: Path, root: Optional[Path] = None) -> bool:
    """True, wenn ``pfad`` im Repo liegt (data/, docs/, Wurzel — alles)."""
    root = (root or REPO_ROOT).resolve()
    try:
        Path(pfad).resolve().relative_to(root)
    except ValueError:
        return False
    return True


# ---------------------------------------------------------------------------
# Regel 1 — erste Sitzung nach Anlage, über die Kursreihe
# ---------------------------------------------------------------------------
def erster_einstiegs_index(dates: Sequence[str], created_utc: str,
                           markt: str) -> Optional[int]:
    """Index des ersten Kurstags, dessen Sitzung NACH ``created_utc`` öffnet.

    Kurstag d zählt, wenn d > Ortstag der Anlage, oder d == Ortstag und die
    Anlage vor der Eröffnung lag. Feiertage/Wochenenden ergeben sich aus der
    Kursreihe selbst (ein Tag ohne Kurs ist kein Kurstag). None = keiner.
    """
    from zoneinfo import ZoneInfo  # noqa: PLC0415
    try:
        utc = _dt.datetime.fromisoformat(str(created_utc).replace("Z", "+00:00"))
        lokal = utc.astimezone(ZoneInfo(_TZ[markt]))
    except Exception:  # noqa: BLE001
        return None
    tag = lokal.date().isoformat()
    vor_oeffnung = lokal.time() < _oeffnung(markt)
    for i, d in enumerate(dates):
        if d > tag or (d == tag and vor_oeffnung):
            return i
    return None


# ---------------------------------------------------------------------------
# Regeln 2–4 — ein Trade
# ---------------------------------------------------------------------------
def simuliere(opens: Sequence[Optional[float]], closes: Sequence[float],
              start: int, stopp: float, ziel: float
              ) -> Optional[Tuple[float, float, str]]:
    """(einstieg, ausstieg, grund) oder None (nicht rechenbar/nicht reif).

    grund ∈ {luecke_stopp, luecke_ziel, invalidiert, ziel, horizont}.
    """
    if start is None or start >= len(closes):
        return None
    einstieg = opens[start] if start < len(opens) else None
    if not _finite(einstieg) or einstieg <= 0:
        return None
    # Reife ZUERST (H-EDGE-1, Guardian N1): ohne vollen Horizont ist JEDER
    # Fall „zu jung" — auch einer mit Kurslücke —, damit nie nach Ausgang
    # ausgewählt wird. Gilt symmetrisch für Setup und Zufall.
    ende = start + HORIZONT_TAGE
    if ende > len(closes):
        return None
    if einstieg <= stopp:
        return einstieg, einstieg, "luecke_stopp"
    if einstieg >= ziel:
        return einstieg, einstieg, "luecke_ziel"
    for i in range(start, ende):
        c = closes[i]
        if not _finite(c):
            return None
        # Reihenfolge wie forward_collection.py:263–269: Gleichstand am
        # selben Tag zählt als Invalidierung.
        if c <= stopp:
            return einstieg, c, "invalidiert"
        if c >= ziel:
            return einstieg, c, "ziel"
    return einstieg, closes[ende - 1], "horizont"


def r_wert(einstieg: float, ausstieg: float, stopp: float, markt: str,
           plan_risiko: float) -> Optional[float]:
    """R netto nach Kosten.

    Normalfall: Risiko = Einstieg − Stopp. Lücke unter den Stopp (Einstieg ≤
    Stopp) macht diesen Nenner ≤ 0 — dann gilt das PLAN-Risiko des Records
    (``plan_risiko`` = entry_close − Stopp bzw. derselbe %-Abstand beim
    Zufall). Ausstieg = Einstieg → brutto 0 R, netto −Kosten.
    """
    risiko = einstieg - stopp
    if risiko <= 0:
        risiko = plan_risiko
    if not _finite(risiko) or risiko <= 0:
        return None
    kosten = KOSTEN_PROZENT[markt] / 100.0 * einstieg
    return (ausstieg - einstieg - kosten) / risiko


# ---------------------------------------------------------------------------
# Fall-Quellen (Schnittstelle für eine spätere Vergleichsregel)
# ---------------------------------------------------------------------------
def faelle_aus_sammlung(coll: Dict, ab_datum: Optional[str] = None) -> List[Dict]:
    """Fall = {ticker, markt, created_utc, plan_einstieg, stopp, ziel, quelle}."""
    out = []
    for r in coll.get("records") or []:
        created = r.get("created_utc") or ""
        if ab_datum and created[:10] < ab_datum:
            continue
        tz = r.get("target_zone") or {}
        out.append({"ticker": r.get("ticker"), "markt": r.get("market"),
                    "created_utc": created,
                    "plan_einstieg": r.get("entry_close"),
                    "stopp": r.get("invalidation_price"),
                    "ziel": tz.get("low") if isinstance(tz, dict) else None,
                    "quelle": "sammlung"})
    return out


FALL_QUELLEN: Dict[str, Callable[[Dict, Optional[str]], List[Dict]]] = {
    "sammlung": faelle_aus_sammlung,
}


def _abstaende(fall: Dict) -> Optional[Tuple[float, float]]:
    e, s, z = fall.get("plan_einstieg"), fall.get("stopp"), fall.get("ziel")
    if not all(_finite(v) for v in (e, s, z)) or e <= 0 or s >= e or z <= e:
        return None
    return (e - s) / e, (z - e) / e


# ---------------------------------------------------------------------------
# Ein Fall: Setup-R, Zufalls-R, Differenz
# ---------------------------------------------------------------------------
def _reihe(kurse: Dict, ticker: str) -> Optional[Dict]:
    k = (kurse.get("kurse") or {}).get(ticker)
    return k if k and k.get("dates") else None


def _kandidaten(kurse: Dict, markt: str, datum: str, ausser: str) -> List[str]:
    """Andere Ticker desselben Markts mit Open am Tag und vollem Horizont."""
    out = []
    for t, k in sorted((kurse.get("kurse") or {}).items()):
        if t == ausser or k.get("markt") != markt:
            continue
        try:
            i = k["dates"].index(datum)
        except ValueError:
            continue
        if _finite(k["opens"][i]) and i + HORIZONT_TAGE <= len(k["closes"]):
            out.append(t)
    return out


def berechne_fall(fall: Dict, kurse: Dict, ziehungen: int = ZIEHUNGEN,
                  seed: int = SEED) -> Dict:
    """Ergebnis-Dict mit ``status`` und ggf. ``setup_r``/``zufall_r``/``diff``."""
    abst = _abstaende(fall)
    if abst is None:
        return {"status": "geometrie_ungueltig"}
    s_pct, z_pct = abst
    k = _reihe(kurse, fall["ticker"])
    if k is None:
        return {"status": "keine_kurse"}
    i = erster_einstiegs_index(k["dates"], fall["created_utc"], fall["markt"])
    if i is None:
        return {"status": "kein_einstiegstag"}
    if not _finite(k["opens"][i]):
        return {"status": "open_fehlt"}
    res = simuliere(k["opens"], k["closes"], i, fall["stopp"], fall["ziel"])
    if res is None:
        return {"status": "nicht_reif"}
    plan_risiko = fall["plan_einstieg"] - fall["stopp"]
    setup_r = r_wert(res[0], res[1], fall["stopp"], fall["markt"], plan_risiko)
    datum = k["dates"][i]
    kand = _kandidaten(kurse, fall["markt"], datum, fall["ticker"])
    if not kand:
        return {"status": "keine_zufalls_kandidaten", "datum": datum}
    rng = random.Random(f"{seed}|{fall['ticker']}|{fall['created_utc']}")
    werte = []
    for _ in range(ziehungen):
        t = rng.choice(kand)
        kk = kurse["kurse"][t]
        j = kk["dates"].index(datum)
        o = kk["opens"][j]
        st, zi = o * (1 - s_pct), o * (1 + z_pct)
        r2 = simuliere(kk["opens"], kk["closes"], j, st, zi)
        if r2 is None:
            continue
        w = r_wert(r2[0], r2[1], st, fall["markt"], o * s_pct)
        if w is not None:
            werte.append(w)
    if not werte or setup_r is None:
        return {"status": "zufall_nicht_rechenbar", "datum": datum}
    zr = statistics.fmean(werte)
    return {"status": "ok", "datum": datum, "ticker": fall["ticker"],
            "grund": res[2], "setup_r": setup_r, "zufall_r": zr,
            "diff": setup_r - zr, "kandidaten": len(kand)}


# ---------------------------------------------------------------------------
# Statistik (nur --auswerten)
# ---------------------------------------------------------------------------
def ticker_block_bootstrap(faelle: Sequence[Dict], seed: int = SEED,
                           ziehungen: int = BOOTSTRAP_ZIEHUNGEN
                           ) -> Tuple[float, float]:
    """(Untergrenze auf CI_NIVEAU, einseitiger p-Wert für Mittel ≤ 0).
    Blockbildung WIEDERVERWENDET: ``evaluate_cluster_sensitivity._bloecke``."""
    import evaluate_cluster_sensitivity as ecs  # noqa: PLC0415
    bloecke = list(ecs._bloecke(faelle, "ticker").values())
    rng = random.Random(seed)
    mittel = []
    for _ in range(ziehungen):
        zug = [f for _b in range(len(bloecke)) for f in rng.choice(bloecke)]
        mittel.append(statistics.fmean(f["diff"] for f in zug))
    mittel.sort()
    unter = mittel[int((1 - CI_NIVEAU) * ziehungen)]
    p = (1 + sum(1 for m in mittel if m <= 0)) / (ziehungen + 1)
    return unter, p


def kennzahlen(ok: Sequence[Dict]) -> Dict:
    d = [f["diff"] for f in ok]
    n = len(d)
    mittel = statistics.fmean(d)
    sd = statistics.stdev(d) if n > 1 else float("nan")
    t = mittel / (sd / math.sqrt(n)) if n > 1 and sd > 0 else float("nan")
    unter, p = ticker_block_bootstrap(ok)
    return {"n": n, "mittel_diff": mittel, "sd": sd, "t": t,
            "untergrenze_ticker_block": unter, "p_einseitig": p}


def verdikt_h_edge_1(k: Dict) -> str:
    """Vorab festgelegtes Urteil H-EDGE-1: bestanden nur, wenn ALLE drei
    gelten — Mittel >= Schwelle, t > t_min, Ticker-Block-Untergrenze > 0.
    Bei n < n_min: „nicht entscheidbar"."""
    if k.get("n", 0) < H_EDGE_1["n_min"]:
        return "nicht entscheidbar"
    ok = (k["mittel_diff"] >= H_EDGE_1["schwelle_r"]
          and k["t"] > H_EDGE_1["t_min"]
          and k["untergrenze_ticker_block"] > 0)
    return "bestanden" if ok else "nicht bestanden"


def holm(pwerte: Dict[str, float], alpha: float = 0.05) -> Dict[str, Dict]:
    """Holm über mehrere Hypothesen — WIEDERVERWENDET aus evaluate.holm."""
    import evaluate as ev  # noqa: PLC0415 — nur lesend
    return ev.holm(pwerte, alpha)


# ---------------------------------------------------------------------------
# Abdeckung (das EINZIGE, was auf echten Daten berichtet wird)
# ---------------------------------------------------------------------------
def abdeckung(faelle: Sequence[Dict], kurse: Dict) -> Dict:
    k = kurse.get("kurse") or {}
    pro_markt: Dict[str, Dict] = {}
    for t, v in k.items():
        m = pro_markt.setdefault(v.get("markt"), {"ticker_mit_kursen": 0,
                                                  "zeilen": 0, "opens_fehlen": 0})
        m["ticker_mit_kursen"] += 1
        m["zeilen"] += len(v["dates"])
        m["opens_fehlen"] += sum(1 for o in v["opens"] if not _finite(o))
    status: Dict[str, int] = {}
    kandidaten_je_tag: Dict[str, int] = {}
    for f in faelle:
        r = berechne_fall(f, kurse, ziehungen=1)
        status[r["status"]] = status.get(r["status"], 0) + 1
        if r.get("datum"):
            kandidaten_je_tag[f"{f['markt']}|{r['datum']}"] = len(
                _kandidaten(kurse, f["markt"], r["datum"], f["ticker"]) or [])
    kz = sorted(kandidaten_je_tag.values())
    return {"faelle": len(faelle), "status": dict(sorted(status.items())),
            "maerkte": pro_markt,
            "ticker_ohne_kurse": kurse.get("ticker_ohne_kurse") or [],
            "zufalls_kandidaten_je_tag": (
                {"tage": len(kz), "min": kz[0], "median": kz[len(kz) // 2],
                 "max": kz[-1]} if kz else {"tage": 0})}


# ---------------------------------------------------------------------------
# Kursabruf (nur --kurse-holen)
# ---------------------------------------------------------------------------
def kurse_holen(ziel: Path, jahre: int = JAHRE) -> Dict:
    import yfinance as yf  # noqa: PLC0415
    import config  # noqa: PLC0415
    from elliott_pipeline import _normalize_columns  # noqa: PLC0415

    daten: Dict[str, Dict] = {}
    ohne: List[str] = []
    for markt, cfg in config.MARKETS.items():
        for t in cfg["universe"]:
            try:
                df = yf.download(t, period=f"{jahre}y", interval="1d",
                                 auto_adjust=True, progress=False, threads=False)
                df = _normalize_columns(df)
                if df is None or df.empty or "Close" not in df.columns:
                    raise ValueError("leer")
                dates, opens, highs, lows, closes = [], [], [], [], []
                for idx, row in df.iterrows():
                    try:
                        c = float(row.get("Close"))
                    except (TypeError, ValueError):
                        continue          # Zeile ohne Schluss: verwerfen
                    if not math.isfinite(c):
                        continue
                    dates.append(idx.strftime("%Y-%m-%d"))
                    closes.append(c)
                    for lst, key in ((opens, "Open"), (highs, "High"), (lows, "Low")):
                        try:
                            v = float(row.get(key))
                        except (TypeError, ValueError):
                            v = float("nan")
                        lst.append(v if math.isfinite(v) else None)
                if not dates:
                    raise ValueError("keine endlichen Schlusskurse")
                daten[t] = {"markt": markt, "dates": dates, "opens": opens,
                            "highs": highs, "lows": lows, "closes": closes}
            except Exception as exc:  # noqa: BLE001
                print(f"{t}: keine Kurse ({type(exc).__name__})")
                ohne.append(t)
    payload = {"erstellt_utc": _dt.datetime.now(_dt.timezone.utc)
               .strftime("%Y-%m-%dT%H:%M:%SZ"), "jahre": jahre,
               "auto_adjust": True, "ticker_ohne_kurse": ohne, "kurse": daten}
    ziel.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
    return payload


# ---------------------------------------------------------------------------
def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    modus = ap.add_mutually_exclusive_group(required=True)
    modus.add_argument("--kurse-holen", action="store_true")
    modus.add_argument("--abdeckung", action="store_true")
    modus.add_argument("--auswerten", action="store_true")
    ap.add_argument("--kurse", required=True, help="Kursbasis (außerhalb des Repos beim Abruf)")
    ap.add_argument("--sammlung", default=str(REPO_ROOT / "data/forward_collection.json"))
    ap.add_argument("--quelle", default="sammlung", choices=sorted(FALL_QUELLEN))
    ap.add_argument("--ab-datum", default=None, help="nur Fälle mit created_utc ab JJJJ-MM-TT")
    ap.add_argument("--out", default=None, help="Bericht zusätzlich hierhin (außerhalb des Repos)")
    ap.add_argument("--heute", default=None, help="Datum JJJJ-MM-TT statt der echten Uhr (Tests)")
    a = ap.parse_args(argv)

    # H-EDGE-1: --auswerten nur ab dem Stichtag (nie auf Altfällen).
    stichtag_tag = H_EDGE_1["stichtag_utc"][:10]
    if a.auswerten:
        if a.ab_datum is None:
            a.ab_datum = stichtag_tag
        elif a.ab_datum != stichtag_tag:
            print(f"[edge_r_zufall] VERWEIGERT: --auswerten nur mit --ab-datum "
                  f"{stichtag_tag} (H-EDGE-1), nicht {a.ab_datum}.", file=sys.stderr)
            return 2

    for name, pfad in (("--out", a.out), ("--kurse", a.kurse if a.kurse_holen else None)):
        if pfad and pfad_verboten(Path(pfad)):
            print(f"[edge_r_zufall] VERWEIGERT: {name} zeigt ins Repo ({pfad}).", file=sys.stderr)
            return 2

    if a.kurse_holen:
        p = kurse_holen(Path(a.kurse))
        print(f"Kursbasis: {len(p['kurse'])} Ticker mit Kursen, "
              f"{len(p['ticker_ohne_kurse'])} ohne.")
        return 3 if not p["kurse"] else 0

    kurse = json.loads(Path(a.kurse).read_text(encoding="utf-8"))
    coll = json.loads(Path(a.sammlung).read_text(encoding="utf-8"))
    faelle = FALL_QUELLEN[a.quelle](coll, a.ab_datum)
    if a.abdeckung:
        text = json.dumps(abdeckung(faelle, kurse), ensure_ascii=False, indent=1)
    else:
        ok = [r for r in (berechne_fall(f, kurse) for f in faelle) if r["status"] == "ok"]
        heute = a.heute or _dt.date.today().isoformat()
        if len(ok) < H_EDGE_1["n_min"] and heute < H_EDGE_1["spaetestens"]:
            # Keine Zwischenblicke: vor n_min und vor dem Stichtag nur zählen.
            text = json.dumps({"n_rechenbar": len(ok), "hinweis":
                               f"Auswertung erst ab n >= {H_EDGE_1['n_min']} "
                               f"oder am {H_EDGE_1['spaetestens']} (H-EDGE-1)"},
                              ensure_ascii=False, indent=1)
        elif len(ok) < H_EDGE_1["n_min"]:
            # Stichtag erreicht, aber zu wenige Fälle: nur Anzahl + Urteil.
            text = json.dumps({"n_rechenbar": len(ok),
                               "verdikt_h_edge_1": "nicht entscheidbar"},
                              ensure_ascii=False, indent=1)
        else:
            k = kennzahlen(ok)
            k["verdikt_h_edge_1"] = verdikt_h_edge_1(k)
            text = json.dumps(k, ensure_ascii=False, indent=1)
    print(text)
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
