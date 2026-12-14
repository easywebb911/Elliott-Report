"""H-EDGE-2 „starke Aktie + kurzer Rücksetzer" (14.12.2026) — synthetisch.

Alle Fälle von Hand konstruiert: Schlusskurse so gewählt, dass Rendite und
Abstand zum 20-Tage-Hoch exakt auf den Grenzen liegen. Highs/Lows = Schluss
± 1, damit ATR(14) von Hand rechenbar ist.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import edge_r_zufall as er  # noqa: E402

J = 140                         # Index des Signaltags


def _tage(anzahl, ohne=()):
    d = dt.date(2026, 3, 2)
    out = []
    while len(out) < anzahl:
        if d.weekday() < 5 and d.isoformat() not in ohne:
            out.append(d.isoformat())
        d += dt.timedelta(days=1)
    return out


def _reihe(markt, dates, closes):
    return {"markt": markt, "dates": list(dates), "opens": list(closes),
            "highs": [c + 1 for c in closes], "lows": [c - 1 for c in closes],
            "closes": list(closes)}


def _signal(basis, hoch, schluss, laenge=J + 1, danach=None):
    """Kurse bis J: basis … (J−20 … J−1 = hoch), J = schluss; danach optional."""
    c = [basis] * (J - 19) + [hoch] * 19 + [schluss]
    if danach is not None:
        c += [danach] * (laenge - len(c))
    return c


def _markt(spec, markt="US", dates=None, laenge=J + 1):
    """spec: {ticker: closes}; Füller ohne Rücksetzer kommen extra."""
    dates = dates or _tage(laenge)
    return {t: _reihe(markt, dates[:len(c)], c) for t, c in spec.items()}


def _fuell(n, markt="US", dates=None):
    dates = dates or _tage(J + 1)
    return {f"F{i:02d}": _reihe(markt, dates, [100.0] * (J + 1)) for i in range(n)}


def _lauf(reihen, universum):
    dates = sorted({d for r in reihen.values() for d in r["dates"]})
    return er.h_edge_2_signale({"kurse": reihen}, dates[J], universum)


# ---------------------------------------------------------------------------
# Grenzen 3 % / 8 % (Hoch 200: 194 → genau 3 %, 184 → genau 8 %)
# ---------------------------------------------------------------------------
def test_abstand_grenzen_3_und_8_prozent_gehoeren_dazu():
    spec = {"A_299": _signal(50, 200, 194.02),   # 2,99 % → nein
            "B_300": _signal(50, 200, 194.0),    # 3,00 % → ja
            "C_800": _signal(50, 200, 184.0),    # 8,00 % → ja
            "D_801": _signal(50, 200, 183.98)}   # 8,01 % → nein
    reihen = {**_markt(spec), **_fuell(8)}       # N = 12 → oberes Drittel = 4
    faelle, _ = _lauf(reihen, {"US": sorted(reihen), "DE": []})
    assert sorted(f["ticker"] for f in faelle) == ["B_300", "C_800"]


# ---------------------------------------------------------------------------
# Oberes Drittel: N = 9 → Ränge 0, 1, 2 (k·3 < 9), Rang 3 nicht
# ---------------------------------------------------------------------------
def test_oberes_drittel_grenze():
    spec = {"R1": _signal(10, 200, 190), "R2": _signal(20, 200, 190),
            "R3": _signal(30, 200, 190), "R4": _signal(40, 200, 190)}
    reihen = {**_markt(spec), **_fuell(5)}       # N = 9
    faelle, _ = _lauf(reihen, {"US": sorted(reihen), "DE": []})
    assert [f["ticker"] for f in faelle] == ["R1", "R2", "R3"]


# ---------------------------------------------------------------------------
# Top 5: N = 18 → 6 im Drittel, alle Kandidaten → nur die 5 stärksten
# ---------------------------------------------------------------------------
def test_top_5_je_markt_und_tag():
    spec = {f"T{i}": _signal(10 + i, 200, 190) for i in range(6)}
    reihen = {**_markt(spec), **_fuell(12)}      # N = 18
    faelle, stats = _lauf(reihen, {"US": sorted(reihen), "DE": []})
    assert [f["ticker"] for f in faelle] == ["T0", "T1", "T2", "T3", "T4"]
    assert stats["kandidaten_je_tag"]["max"] == 6


# ---------------------------------------------------------------------------
# Stopp / Ziel / Einstieg von Hand
# ---------------------------------------------------------------------------
def test_stopp_ziel_von_hand():
    """Hoch 200, Schluss 194. TR der letzten 14 Tage: 13 × 2 (Hoch 201, Tief
    199, Vortag 200) und am Signaltag max(2, |195 − 200|, |193 − 200|) = 7.
    ATR = 33/14 = 2,3571 (gerundet). Stopp = 194 − 2 × 2,3571 = 189,2858."""
    reihen = {**_markt({"S": _signal(50, 200, 194.0)}), **_fuell(2)}
    faelle, _ = _lauf(reihen, {"US": sorted(reihen), "DE": []})
    f = faelle[0]
    assert f["plan_einstieg"] == 194.0 and f["ziel"] == 200.0
    assert f["stopp"] == pytest.approx(194.0 - 2 * 2.3571)


def test_einstieg_eroeffnung_am_folgetag():
    tage = _tage(J + 12)
    c = _signal(50, 200, 194.0, laenge=J + 12, danach=195.0)
    reihen = {"S": _reihe("US", tage, c), **_fuell(2, dates=tage[:J + 1])}
    faelle, _ = _lauf(reihen, {"US": sorted(reihen), "DE": []})
    res = er.berechne_fall(faelle[0], {"kurse": reihen}, ziehungen=1)
    # Einstieg = Open des Folgetags (195), Ausstieg Tag 10 = 195 → nur Kosten.
    assert res["status"] in ("ok", "keine_zufalls_kandidaten")
    k = reihen["S"]
    i = next(j for j, d in enumerate(k["dates"]) if d > faelle[0]["signal_datum"])
    assert k["dates"][i] == tage[J + 1]


# ---------------------------------------------------------------------------
# Sperre: höchstens ein offener Fall je Ticker
# ---------------------------------------------------------------------------
def test_ein_offener_fall_je_ticker():
    """S bleibt jeden Tag Kandidat (Schluss 194, Hoch 200 im Fenster). Fall am
    Signaltag J, Einstieg J+1, Ausstieg Tag 10 = J+10 (flach 194: weder Stopp
    noch Ziel). Nächster Fall erst an J+11."""
    tage = _tage(J + 12)
    c = _signal(50, 200, 194.0, laenge=J + 12, danach=194.0)
    reihen = {"S": _reihe("US", tage, c),
              **{f"F{i}": _reihe("US", tage, [100.0] * (J + 12)) for i in range(2)}}
    faelle, _ = er.h_edge_2_signale({"kurse": reihen}, tage[J],
                                    {"US": sorted(reihen), "DE": []})
    assert [f["signal_datum"] for f in faelle if f["ticker"] == "S"] == [tage[J], tage[J + 11]]


# ---------------------------------------------------------------------------
# Feiertag nur eines Markts: DE hat den Tag nicht → kein DE-Signal an dem Tag
# ---------------------------------------------------------------------------
def test_feiertag_nur_eines_markts():
    us_tage = _tage(J + 1)
    loch = us_tage[J]                              # Signaltag fehlt in DE
    de_tage = _tage(J + 1, ohne=(loch,))
    reihen = {"U": _reihe("US", us_tage, _signal(50, 200, 194.0)),
              "UF1": _reihe("US", us_tage, [100.0] * (J + 1)),
              "UF2": _reihe("US", us_tage, [100.0] * (J + 1)),
              "D": _reihe("DE", de_tage, _signal(50, 200, 194.0)),
              "DF1": _reihe("DE", de_tage, [100.0] * (J + 1)),
              "DF2": _reihe("DE", de_tage, [100.0] * (J + 1))}
    faelle, _ = er.h_edge_2_signale({"kurse": reihen}, loch,
                                    {"US": ["U", "UF1", "UF2"], "DE": ["D", "DF1", "DF2"]})
    assert [(f["markt"], f["signal_datum"]) for f in faelle if f["markt"] == "US"] == [("US", loch)]
    assert all(f["signal_datum"] != loch for f in faelle if f["markt"] == "DE")


# ---------------------------------------------------------------------------
# Kursabruf: config UND eingefrorene Liste
# ---------------------------------------------------------------------------
def test_kurse_holen_ruft_config_und_eingefrorene_liste(tmp_path, monkeypatch):
    import types
    import pandas as pd
    import config

    geholt = []
    idx = pd.to_datetime(["2026-03-02"])

    def _download(t, **kw):
        geholt.append(t)
        return pd.DataFrame({"Open": [1.0], "High": [1.0], "Low": [1.0],
                             "Close": [1.0], "Volume": [1]}, index=idx)

    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(download=_download))
    monkeypatch.setattr(config, "MARKETS", {"US": {"label": "x", "universe": ["C1", "GEMEINSAM"]},
                                            "DE": {"label": "y", "universe": ["CD"]}})
    monkeypatch.setattr(er, "universum_h_edge_2",
                        lambda root=None: {"US": ["GEMEINSAM", "F1"], "DE": ["FD"]})
    p = er.kurse_holen(tmp_path / "k.json")
    assert sorted(geholt) == ["C1", "CD", "F1", "FD", "GEMEINSAM"]
    assert p["kurse"]["F1"]["markt"] == "US" and p["kurse"]["FD"]["markt"] == "DE"


# ---------------------------------------------------------------------------
# Sperren in --auswerten (Quelle h_edge_2)
# ---------------------------------------------------------------------------
def _dateien(tmp_path):
    kurse = tmp_path / "k.json"
    kurse.write_text(json.dumps({"kurse": {}}), encoding="utf-8")
    s = tmp_path / "s.json"
    s.write_text(json.dumps({"records": []}), encoding="utf-8")
    return kurse, s


def test_auswerten_h_edge_2_nur_mit_eigenem_stichtag(tmp_path):
    kurse, s = _dateien(tmp_path)
    rc = er.main(["--auswerten", "--quelle", "h_edge_2", "--kurse", str(kurse),
                  "--sammlung", str(s), "--ab-datum", "2026-12-15"])
    assert rc == 2


def test_auswerten_h_edge_2_wartet_auf_h_edge_1(tmp_path, capsys):
    kurse, s = _dateien(tmp_path)
    rc = er.main(["--auswerten", "--quelle", "h_edge_2", "--kurse", str(kurse),
                  "--sammlung", str(s), "--heute", "2027-02-01"])
    aus = json.loads(capsys.readouterr().out)
    assert rc == 0 and set(aus) == {"n_rechenbar_h_edge_2", "n_rechenbar_h_edge_1", "hinweis"}


def test_auswerten_h_edge_2_am_stichtag_zu_wenig(tmp_path, capsys):
    kurse, s = _dateien(tmp_path)
    er.main(["--auswerten", "--quelle", "h_edge_2", "--kurse", str(kurse),
             "--sammlung", str(s), "--heute", "2027-06-30"])
    aus = json.loads(capsys.readouterr().out)
    assert aus == {"n_rechenbar": 0, "verdikt_h_edge_2": "nicht entscheidbar"}


def test_verdikt_h_edge_2_kriterien():
    k = {"n": 150, "mittel_diff": 0.3, "t": 3.01, "untergrenze_ticker_block": 0.01}
    assert er.verdikt_h_edge_2(k) == "bestanden"
    assert er.verdikt_h_edge_2({**k, "n": 149}) == "nicht entscheidbar"
    assert er.verdikt_h_edge_2({**k, "t": 3.0}) == "nicht bestanden"


# ---------------------------------------------------------------------------
# Sperre endet am Ausstiegstag — auch bei Stopp und Ziel (Guardian-Nit 1)
# ---------------------------------------------------------------------------
def _sperre_lauf(nach_signal):
    """Kurse ab J+1 laut ``nach_signal``, danach flach 194 bis J+25."""
    tage = _tage(J + 26)
    c = _signal(50, 200, 194.0)
    c += list(nach_signal)
    c += [194.0] * (J + 26 - len(c))
    reihen = {"S": _reihe("US", tage, c),
              **{f"F{i}": _reihe("US", tage, [100.0] * (J + 26)) for i in range(2)}}
    faelle, _ = er.h_edge_2_signale({"kurse": reihen}, tage[J],
                                    {"US": sorted(reihen), "DE": []})
    return tage, [f["signal_datum"] for f in faelle if f["ticker"] == "S"]


def test_sperre_endet_nach_stopp_ausstieg():
    """Einstieg J+1 (194), J+2 194, J+3 Schluss 180 ≤ Stopp 189,29 → Ausstieg
    J+3. J+4 wieder 194 (Abstand 3 %) → neuer Fall an J+4, nicht schon J+2."""
    tage, signale = _sperre_lauf([194.0, 194.0, 180.0, 194.0])
    assert signale[:2] == [tage[J], tage[J + 4]]


def test_sperre_endet_nach_ziel_ausstieg():
    """Einstieg J+1 (194), J+2 194, J+3 Schluss 201 ≥ Ziel 200 → Ausstieg J+3.
    J+4 194 (Abstand zu neuem Hoch 201 = 3,48 %) → neuer Fall an J+4."""
    tage, signale = _sperre_lauf([194.0, 194.0, 201.0, 194.0])
    assert signale[:2] == [tage[J], tage[J + 4]]
