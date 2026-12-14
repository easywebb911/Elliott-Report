"""Edge in R gegen Zufalls-Einstieg (scripts/edge_r_zufall.py, 13.12.2026).

NUR synthetische Kurse, jedes R von Hand nachgerechnet (Rechnung im
Docstring/Kommentar je Test). Auf echten Daten wird nichts ausgewertet.
"""
from __future__ import annotations

import datetime as dt
import math
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import edge_r_zufall as er  # noqa: E402
import forward_collection as fc  # noqa: E402

WF = (ROOT / ".github/workflows/edge_r_kurse.yml").read_text(encoding="utf-8")


def _werktage(start: str, anzahl: int, ohne=()):
    d = dt.date.fromisoformat(start)
    out = []
    while len(out) < anzahl:
        if d.weekday() < 5 and d.isoformat() not in ohne:
            out.append(d.isoformat())
        d += dt.timedelta(days=1)
    return out


def _reihe(markt, dates, opens, closes):
    return {"markt": markt, "dates": dates, "opens": opens,
            "highs": list(closes), "lows": list(closes), "closes": closes}


def _fall(ticker="S", markt="US", created="2026-03-02T22:00:00Z",
          e=100.0, s=90.0, z=120.0):
    return {"ticker": ticker, "markt": markt, "created_utc": created,
            "plan_einstieg": e, "stopp": s, "ziel": z, "quelle": "test"}


# Basisreihe US: 02.03. (Anlagetag) + 11 Folgetage. Einstieg = 03.03. (Tag 1).
TAGE = _werktage("2026-03-02", 12)


def _kurse_us(opens_ab_tag1, closes_ab_tag1, extra=None):
    opens = [99.0] + list(opens_ab_tag1)
    closes = [99.0] + list(closes_ab_tag1)
    k = {"kurse": {"S": _reihe("US", TAGE, opens, closes)}}
    if extra:
        k["kurse"].update(extra)
    return k


def _r(fall, kurse):
    i = er.erster_einstiegs_index(kurse["kurse"][fall["ticker"]]["dates"],
                                  fall["created_utc"], fall["markt"])
    k = kurse["kurse"][fall["ticker"]]
    e, a, grund = er.simuliere(k["opens"], k["closes"], i, fall["stopp"], fall["ziel"])
    return er.r_wert(e, a, fall["stopp"], fall["markt"],
                     fall["plan_einstieg"] - fall["stopp"]), grund, k["dates"][i]


FLACH = [100.0] * 11


# ---------------------------------------------------------------------------
# Golden-Fälle (Kosten US 0,10 % → bei Einstieg 100 sind das 0,1)
# ---------------------------------------------------------------------------
def test_normalverlauf_ausstieg_tag_10_nicht_tag_11():
    """Einstieg 100 (Open 03.03.), Stopp 90, Ziel 120. Tag 10 schließt 105,
    Tag 11 schließt 200 (darf NICHT zählen). R = (105 − 100 − 0,1) / 10 = 0,49."""
    closes = [101, 102, 103, 104, 103, 102, 104, 106, 104, 105, 200]
    r, grund, tag = _r(_fall(), _kurse_us(FLACH, closes))
    assert tag == "2026-03-03" and grund == "horizont"
    assert r == pytest.approx(0.49)


def test_ziel_getroffen_ausstieg_zum_schlusskurs():
    """Tag 3 schließt 121 ≥ 120 → Ausstieg 121. R = (121 − 100 − 0,1)/10 = 2,09."""
    closes = [101, 110, 121, 100, 100, 100, 100, 100, 100, 100, 100]
    r, grund, _ = _r(_fall(), _kurse_us(FLACH, closes))
    assert grund == "ziel" and r == pytest.approx(2.09)


def test_invalidierung_zum_schlusskurs_nicht_minus_eins():
    """Tag 4 schließt 88 ≤ 90 → Ausstieg 88, NICHT −1 R.
    R = (88 − 100 − 0,1)/10 = −1,21."""
    closes = [99, 95, 92, 88, 130, 100, 100, 100, 100, 100, 100]
    r, grund, _ = _r(_fall(), _kurse_us(FLACH, closes))
    assert grund == "invalidiert" and r == pytest.approx(-1.21)


def test_stopp_genau_getroffen_zaehlt_als_invalidierung():
    """Schluss = Stopp (90) ist Invalidierung wie in der Sammlung (≤).
    R = (90 − 100 − 0,1)/10 = −1,01."""
    closes = [99, 90] + [100] * 9
    r, grund, _ = _r(_fall(), _kurse_us(FLACH, closes))
    assert grund == "invalidiert" and r == pytest.approx(-1.01)


def test_luecke_unter_stopp_ausstieg_zur_eroeffnung():
    """Open 85 < Stopp 90 → Ausstieg 85. Nenner 85 − 90 ≤ 0 → Plan-Risiko
    100 − 90 = 10. Kosten 0,1 % von 85 = 0,085. R = (85 − 85 − 0,085)/10 = −0,0085."""
    opens = [85.0] + [100.0] * 10
    r, grund, _ = _r(_fall(), _kurse_us(opens, [80.0] * 11))
    assert grund == "luecke_stopp" and r == pytest.approx(-0.0085)


def test_eroeffnung_ueber_ziel_ausstieg_zur_eroeffnung():
    """Open 125 ≥ Ziel 120 → Ausstieg 125. Risiko 125 − 90 = 35, Kosten 0,125.
    R = −0,125 / 35."""
    opens = [125.0] + [100.0] * 10
    r, grund, _ = _r(_fall(), _kurse_us(opens, [130.0] * 11))
    assert grund == "luecke_ziel" and r == pytest.approx(-0.125 / 35)


def test_de_kosten():
    """DE, Kosten 0,30 %. Einstieg 50, Stopp 45, Ziel 60, Tag 10 schließt 52.
    Kosten 0,15. R = (52 − 50 − 0,15)/5 = 0,37."""
    tage = _werktage("2026-03-02", 12)
    k = {"kurse": {"D": _reihe("DE", tage, [49.0] + [50.0] * 11,
                               [49.0] + [51.0] * 9 + [52.0, 99.0])}}
    f = _fall("D", "DE", "2026-03-02T17:00:00Z", 50.0, 45.0, 60.0)
    r, grund, tag = _r(f, k)
    assert tag == "2026-03-03" and grund == "horizont"
    assert r == pytest.approx(0.37)


def test_us_kosten_wirken():
    closes = [100.0] * 11
    r, _, _ = _r(_fall(), _kurse_us(FLACH, closes))
    assert r == pytest.approx(-0.01), "flacher Verlauf: nur die Kosten (0,1/10)"


# ---------------------------------------------------------------------------
# Regel 1 — erste Sitzung nach Anlage über die Kursreihe
# ---------------------------------------------------------------------------
def test_anlage_am_wochenende_montag_eroeffnung():
    tage = _werktage("2026-03-05", 6)       # Do 05.03. … Do 12.03.
    i = er.erster_einstiegs_index(tage, "2026-03-07T12:00:00Z", "US")
    assert tage[i] == "2026-03-09"


def test_us_thanksgiving_wird_uebersprungen():
    """Anlage Mi 25.11.2026 nach US-Schluss; 26.11. hat keinen Kurs → Fr 27.11."""
    tage = _werktage("2026-11-24", 6, ohne=("2026-11-26",))
    i = er.erster_einstiegs_index(tage, "2026-11-25T22:00:00Z", "US")
    assert tage[i] == "2026-11-27"


def test_xetra_heiligabend_wird_uebersprungen():
    """Anlage Mi 23.12.2026 18:00 Berlin (nach Schluss); 24./25.12. ohne Kurs
    → Mo 28.12."""
    tage = _werktage("2026-12-22", 5, ohne=("2026-12-24", "2026-12-25"))
    i = er.erster_einstiegs_index(tage, "2026-12-23T17:00:00Z", "DE")
    assert tage[i] == "2026-12-28"


def test_anlage_vor_eroeffnung_nimmt_denselben_tag():
    """DE-Anlage 04:00 UTC (05:00 Berlin, vor 09:00) → Eröffnung desselben Tags."""
    tage = _werktage("2026-03-02", 5)
    i = er.erster_einstiegs_index(tage, "2026-03-03T04:00:00Z", "DE")
    assert tage[i] == "2026-03-03"


def test_anlage_waehrend_sitzung_nimmt_folgetag():
    tage = _werktage("2026-03-02", 5)
    i = er.erster_einstiegs_index(tage, "2026-03-03T11:00:00Z", "DE")
    assert tage[i] == "2026-03-04"


# ---------------------------------------------------------------------------
# Regel 5/6 — Zufall
# ---------------------------------------------------------------------------
def _zwei_aktien():
    # X: Open 200 am 03.03., gleiche relative Abstände wie S (−10 %/+20 %):
    # Stopp 180, Ziel 240. Tag 10 schließt 220. Kosten 0,2.
    # R_X = (220 − 200 − 0,2)/20 = 0,99.
    x = _reihe("US", TAGE, [199.0] + [200.0] * 11, [199.0] + [210.0] * 9 + [220.0, 1.0])
    closes_s = [101, 102, 103, 104, 103, 102, 104, 106, 104, 105, 200]
    return _kurse_us(FLACH, closes_s, extra={"X": x})


def test_zufall_nimmt_andere_aktie_und_rechnet_von_hand():
    """Setup-R 0,49, einziger Kandidat X mit R 0,99 → Differenz −0,5."""
    res = er.berechne_fall(_fall(), _zwei_aktien(), ziehungen=50)
    assert res["status"] == "ok" and res["kandidaten"] == 1
    assert res["setup_r"] == pytest.approx(0.49)
    assert res["zufall_r"] == pytest.approx(0.99)
    assert res["diff"] == pytest.approx(-0.5)


def test_zufall_deterministisch_gleicher_seed():
    k = _zwei_aktien()
    k["kurse"]["Y"] = _reihe("US", TAGE, [99.0] + [50.0] * 11, [99.0] + [48.0] * 11)
    a = er.berechne_fall(_fall(), k, seed=7)
    b = er.berechne_fall(_fall(), k, seed=7)
    c = er.berechne_fall(_fall(), k, seed=8)
    assert a["zufall_r"] == b["zufall_r"]
    assert a["zufall_r"] != c["zufall_r"]


def test_zufall_nur_derselbe_markt():
    k = _zwei_aktien()
    k["kurse"]["D"] = _reihe("DE", TAGE, [1.0] * 12, [1.0] * 12)
    assert er._kandidaten(k, "US", "2026-03-03", "S") == ["X"]


# ---------------------------------------------------------------------------
# Statistik
# ---------------------------------------------------------------------------
def test_kennzahlen_von_hand():
    """diff 1, 2, 3 (drei Ticker): Mittel 2, sd 1, t = 2/(1/√3) = 3,4641."""
    ok = [{"ticker": t, "diff": d} for t, d in (("A", 1.0), ("B", 2.0), ("C", 3.0))]
    k = er.kennzahlen(ok)
    assert k["mittel_diff"] == pytest.approx(2.0)
    assert k["t"] == pytest.approx(2 * math.sqrt(3))
    assert 1.0 <= k["untergrenze_ticker_block"] <= 2.0


def test_holm_wiederverwendet():
    h = er.holm({"edge": 0.01, "vergleich": 0.04})
    assert h["edge"]["signifikant"] is True and h["vergleich"]["signifikant"] is True


def test_horizont_wie_sammlung():
    assert er.HORIZONT_TAGE == fc.HORIZON_DAYS


def test_kosten_zentral():
    assert er.KOSTEN_PROZENT == {"US": 0.10, "DE": 0.30}


# ---------------------------------------------------------------------------
# Abdeckung: keine Ergebnis-Kennzahl
# ---------------------------------------------------------------------------
def test_abdeckung_enthaelt_keine_ergebnisse():
    a = er.abdeckung([_fall()], _zwei_aktien())
    text = repr(a)
    for verboten in ("setup_r", "zufall_r", "diff", "mittel", "'t'", "treffer"):
        assert verboten not in text
    assert a["status"] == {"ok": 1}
    assert a["zufalls_kandidaten_je_tag"]["max"] == 1


# ---------------------------------------------------------------------------
# Schreibschutz
# ---------------------------------------------------------------------------
@pytest.mark.parametrize("rel", ["x.json", "data/x.json", "docs/x.json", "scripts/x.json"])
def test_schreibschutz_im_repo(rel):
    assert er.pfad_verboten(ROOT / rel)


def test_schreibschutz_erlaubt_ausserhalb(tmp_path):
    assert not er.pfad_verboten(tmp_path / "bericht.json")


def _kein_schreiben(monkeypatch, gemeldet):
    """Fängt jeden Schreibversuch ab, bevor er die Platte erreicht — damit
    auch eine Mutation (Schutz entfernt) nie eine echte Repo-Datei anlegt
    oder Kurse aus dem Netz holt."""
    echt = Path.write_text

    def _write_text(self, *a, **k):
        if er.pfad_verboten(self) or str(self).startswith(str(ROOT)):
            gemeldet.append(str(self))
            return 0
        return echt(self, *a, **k)

    monkeypatch.setattr(Path, "write_text", _write_text)
    monkeypatch.setattr(er, "kurse_holen", lambda ziel, jahre=2: (
        gemeldet.append(f"abruf:{ziel}") or {"kurse": {}, "ticker_ohne_kurse": []}))


def test_main_verweigert_out_im_repo(tmp_path, monkeypatch):
    kurse = tmp_path / "k.json"
    kurse.write_text('{"kurse": {}}', encoding="utf-8")
    gemeldet = []
    _kein_schreiben(monkeypatch, gemeldet)
    rc = er.main(["--abdeckung", "--kurse", str(kurse),
                  "--out", str(ROOT / "bericht_test_darf_nicht_entstehen.json")])
    assert rc == 2 and not gemeldet


def test_main_verweigert_kursabruf_ins_repo(monkeypatch):
    gemeldet = []
    _kein_schreiben(monkeypatch, gemeldet)
    rc = er.main(["--kurse-holen", "--kurse", str(ROOT / "data" / "x.json")])
    assert rc == 2 and not gemeldet


# ---------------------------------------------------------------------------
# Workflow — nur ausgeführter Inhalt
# ---------------------------------------------------------------------------
def _code(text):
    return "\n".join(z for z in text.splitlines() if not z.lstrip().startswith("#"))


WF_CODE = _code(WF)


def test_workflow_nur_manuell():
    trigger = WF_CODE[WF_CODE.index("\non:"):WF_CODE.index("\npermissions:")]
    assert "workflow_dispatch" in trigger
    for verboten in ("schedule", "push", "workflow_run", "pull_request"):
        assert verboten not in trigger


def test_workflow_nur_lesend():
    perm = WF_CODE[WF_CODE.index("\npermissions:"):WF_CODE.index("\nconcurrency:")]
    zeilen = [z.strip() for z in perm.splitlines()
              if z.strip() and z.strip() != "permissions:"]
    assert zeilen == ["contents: read"]


def test_workflow_pruefschritt_vorhanden():
    b = WF_CODE[WF_CODE.index("- name: Beweis — nichts ins Repo geschrieben"):]
    assert "if: always()" in b and "git status --porcelain" in b and "exit 1" in b


def test_workflow_schreibt_nie_und_wertet_nie_aus():
    for verboten in ("git commit", "git push", "git add", "--auswerten",
                     "continue-on-error", "contents: write", "pull-requests"):
        assert verboten not in WF_CODE
    aufrufe = [z for z in WF_CODE.splitlines() if "edge_r_zufall.py" in z]
    assert aufrufe and all(("--kurse-holen" in z) or ("--abdeckung" in z) for z in aufrufe)
    assert all("$RUNNER_TEMP" in z for z in aufrufe)


# ---------------------------------------------------------------------------
# Kursabruf — MultiIndex-Spalten (Lehre aus evaluate._close_spalte), offline
# ---------------------------------------------------------------------------
def test_kurse_holen_multiindex_und_nan_zeile(tmp_path, monkeypatch):
    """yfinance liefert Spalten als MultiIndex (Feld, Ticker). Erwartet:
    Open/Close je Tag richtig zugeordnet, Zeile mit NaN-Schluss verworfen,
    fehlender Open als None, Ticker ohne Daten in ticker_ohne_kurse."""
    import types
    import pandas as pd
    import config

    idx = pd.to_datetime(["2026-03-02", "2026-03-03", "2026-03-04"])

    def _download(t, **kw):
        if t == "LEER":
            return pd.DataFrame()
        spalten = pd.MultiIndex.from_tuples(
            [(f, t) for f in ("Close", "High", "Low", "Open", "Volume")])
        werte = [[10.0, 11.0, 9.0, 9.5, 100],
                 [float("nan"), 12.0, 10.0, 10.5, 100],
                 [12.0, 13.0, 11.0, float("nan"), 100]]
        return pd.DataFrame(werte, index=idx, columns=spalten)

    monkeypatch.setitem(sys.modules, "yfinance", types.SimpleNamespace(download=_download))
    monkeypatch.setattr(config, "MARKETS", {"US": {"label": "x", "universe": ["AAA", "LEER"]}})
    ziel = tmp_path / "k.json"
    p = er.kurse_holen(ziel)
    k = p["kurse"]["AAA"]
    assert k["markt"] == "US"
    assert k["dates"] == ["2026-03-02", "2026-03-04"]
    assert k["closes"] == [10.0, 12.0]
    assert k["opens"] == [9.5, None]
    assert p["ticker_ohne_kurse"] == ["LEER"]
    assert ziel.exists()


def test_zu_junger_fall_mit_luecke_ist_nicht_reif():
    """Guardian N1: Kurslücke unter den Stopp, aber nur 3 Kurstage ab
    Einstieg → nicht rechenbar (nie Auswahl nach Ausgang)."""
    tage = _werktage("2026-03-02", 4)
    k = {"kurse": {"S": _reihe("US", tage, [99.0, 85.0, 85.0, 85.0], [99.0, 80.0, 80.0, 80.0])}}
    res = er.berechne_fall(_fall(), k, ziehungen=1)
    assert res["status"] == "nicht_reif"


def test_open_fehlt_ist_fester_ausschluss():
    """Easy-Entscheid 14.12.2026: fehlt der Eröffnungskurs am Einstiegstag,
    wird der Fall ausgeschlossen (nie mit einem anderen Kurs gerechnet)."""
    opens = [None] + [100.0] * 10
    res = er.berechne_fall(_fall(), _kurse_us(opens, [100.0] * 11), ziehungen=1)
    assert res["status"] == "open_fehlt"


def test_zufall_nicht_rechenbar_ist_fester_ausschluss(monkeypatch):
    """Easy-Entscheid 14.12.2026: liefert keine Zufallsziehung ein R, wird
    der Fall ausgeschlossen (kein Zufalls-Mittel aus 0 Werten)."""
    k = _zwei_aktien()
    echt = er.simuliere
    monkeypatch.setattr(er, "simuliere", lambda o, c, j, s, z: (
        echt(o, c, j, s, z) if o is k["kurse"]["S"]["opens"] else None))
    res = er.berechne_fall(_fall(), k, ziehungen=5)
    assert res["status"] == "zufall_nicht_rechenbar"
