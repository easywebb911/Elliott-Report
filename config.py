"""Zentrale Konfiguration für Elliott-Report.

Universum + alle Parameter an EINER Stelle, damit die Pipeline deterministisch
und leicht nachvollziehbar bleibt. Alles hier ist bewusst statisch (kein
Scraping) und als Startpunkt gedacht — siehe Kommentare.
"""

# ---------------------------------------------------------------------------
# UNIVERSUM (STARTLISTEN — statisch, kein Scraping)
# ---------------------------------------------------------------------------
# US: ~240 liquide S&P-500-Titel (Large/Mega Caps, sektorbreit). Statisch und
# deterministisch — KEIN Screener, keine dynamischen Quellen. Quelle: S&P-500-
# Konstituenten nach Marktkapitalisierung (Stand: 23.07.2026, Wissensbasis
# Jan 2026). Dual-Class bewusst nur EINMAL: GOOGL (nicht GOOG), FOXA (nicht
# FOX), NWSA (nicht NWS) — die liquidere/stimmberechtigte Klasse.
US_UNIVERSE = [
    "AAPL", "MSFT", "NVDA", "AVGO", "ORCL", "CRM",
    "ADBE", "AMD", "ACN", "CSCO", "INTC", "TXN",
    "QCOM", "IBM", "NOW", "INTU", "AMAT", "MU",
    "LRCX", "KLAC", "ADI", "SNPS", "CDNS", "PANW",
    "CRWD", "FTNT", "ANET", "MSI", "ROP", "MCHP",
    "NXPI", "ADSK", "MPWR", "FICO", "IT", "HPQ",
    "DELL", "KEYS", "GLW", "ON", "GOOGL", "META",
    "NFLX", "DIS", "CMCSA", "T", "VZ", "TMUS",
    "CHTR", "EA", "TTWO", "WBD", "OMC", "FOXA",
    "NWSA", "AMZN", "TSLA", "HD", "MCD", "NKE",
    "LOW", "SBUX", "BKNG", "TJX", "ORLY", "AZO",
    "MAR", "HLT", "GM", "F", "CMG", "ROST",
    "YUM", "LULU", "DHI", "LEN", "EBAY", "APTV",
    "GRMN", "DRI", "WMT", "PG", "COST", "KO",
    "PEP", "PM", "MO", "MDLZ", "CL", "TGT",
    "KMB", "GIS", "KHC", "SYY", "KR", "STZ",
    "KVUE", "HSY", "MNST", "ADM", "UNH", "JNJ",
    "LLY", "ABBV", "MRK", "TMO", "ABT", "PFE",
    "DHR", "AMGN", "ISRG", "MDT", "BMY", "SYK",
    "VRTX", "GILD", "CI", "REGN", "BSX", "ELV",
    "ZTS", "CVS", "MCK", "BDX", "HCA", "EW",
    "HUM", "IDXX", "A", "IQV", "DXCM", "GEHC",
    "BRK-B", "JPM", "V", "MA", "BAC", "WFC",
    "GS", "MS", "C", "AXP", "SCHW", "BLK",
    "SPGI", "PGR", "CB", "PNC", "USB",
    "AON", "ICE", "CME", "MCO", "TFC", "COF",
    "BX", "KKR", "PYPL", "AJG", "AFL", "TRV",
    "ALL", "MET", "AIG", "PRU", "FIS",
    "GE", "CAT", "RTX", "HON", "UNP", "BA",
    "ETN", "DE", "LMT", "UPS", "GD", "NOC",
    "MMM", "CSX", "FDX", "EMR", "NSC", "ITW",
    "PH", "TDG", "GEV", "CTAS", "PCAR", "CMI",
    "WM", "CARR", "OTIS", "JCI", "UBER", "XOM",
    "CVX", "COP", "SLB", "EOG", "MPC", "PSX",
    "WMB", "OXY", "VLO", "KMI", "LIN",
    "SHW", "APD", "ECL", "FCX", "NEM", "NUE",
    "DOW", "DD", "PPG", "NEE", "DUK", "SO",
    "D", "AEP", "SRE", "EXC", "XEL", "ED",
    "PEG", "PLD", "AMT", "EQIX", "WELL", "SPG",
    "PSA", "O", "CCI", "DLR", "CBRE",
]

# DE: DAX 40 + Auswahl MDAX + SDAX (.DE / Xetra-Konvention bei yfinance).
# Statisch, Stand: 23.07.2026 (Wissensbasis Jan 2026). Einzelne .DE-Ticker
# können bei yfinance zeitweise ohne Daten sein — fail-soft fängt das ab, und
# der Diag-Log benennt tote Symbole namentlich (Listen-Hygiene).
DE_UNIVERSE = [
    "SAP.DE", "SIE.DE", "ALV.DE", "DTE.DE", "AIR.DE", "MBG.DE",
    "BMW.DE", "BAS.DE", "BAYN.DE", "ADS.DE", "DBK.DE", "DB1.DE",
    "MUV2.DE", "IFX.DE", "VOW3.DE", "RWE.DE", "EOAN.DE", "MRK.DE",
    "HEN3.DE", "FRE.DE", "HEI.DE", "CON.DE", "DHL.DE", "PAH3.DE",
    "P911.DE", "QIA.DE", "SHL.DE", "SY1.DE", "VNA.DE", "ZAL.DE",
    "BEI.DE", "MTX.DE", "RHM.DE", "CBK.DE", "SRT3.DE",
    "ENR.DE", "HNR1.DE", "FME.DE", "BNR.DE", "AFX.DE", "LHA.DE",
    "SDF.DE", "EVK.DE", "FRA.DE", "G1A.DE", "HFG.DE", "KGX.DE",
    "LEG.DE", "NDA.DE", "PUM.DE", "SZG.DE", "TEG.DE", "WCH.DE",
    "AT1.DE", "BOSS.DE", "DUE.DE", "FNTN.DE", "GXI.DE",
    "JUN3.DE", "KRN.DE", "LXS.DE", "NEM.DE", "RAA.DE", "TLX.DE",
    "WAF.DE", "AIXA.DE", "COK.DE", "EVT.DE", "KCO.DE",
    "PSM.DE", "SAX.DE", "TMV.DE", "BC8.DE", "UTDI.DE",
    "G24.DE", "DHER.DE", "NDX1.DE", "RDC.DE", "TKA.DE", "FPE3.DE",
    "KBX.DE", "HAG.DE", "GBF.DE", "DWNI.DE", "8TRA.DE", "1U1.DE",
    "HOT.DE", "R3NK.DE", "S92.DE", "DRW3.DE", "GFT.DE",
    "HAB.DE", "INH.DE", "KWS.DE", "PFV.DE", "SFQ.DE", "VBK.DE",
    "WUW.DE", "ADN1.DE", "BFSA.DE", "DEQ.DE", "ELG.DE", "GYC.DE",
    "HYQ.DE", "JEN.DE", "KTN.DE", "NOEJ.DE", "PBB.DE", "SMHN.DE",
    "SIX2.DE", "STM.DE", "TPE.DE", "VOS.DE", "WAC.DE", "AOF.DE",
    "SGL.DE", "DBAN.DE",
]

# Markt-Metadaten. Reihenfolge = Anzeige-Reihenfolge im Frontend.
MARKETS = {
    "US": {"label": "USA", "universe": US_UNIVERSE},
    "DE": {"label": "Deutschland", "universe": DE_UNIVERSE},
}

# ---------------------------------------------------------------------------
# KURSDATEN
# ---------------------------------------------------------------------------
DATA_PERIOD = "2y"       # 2 Jahre Historie
DATA_INTERVAL = "1d"     # Tageskerzen
MIN_BARS = 60            # Ticker mit weniger Kerzen werden übersprungen

# Großer Wellengrad (zweite Zählung, Wochen-Ebene) — NUR für die finalen Top-5
# je Markt, damit die Extra-Fetches bei ~10 Tickern bleiben (nicht ganzes
# Universum). Lange Historie, damit die großen Züge sichtbar werden.
DATA_PERIOD_WEEKLY = "10y"
DATA_INTERVAL_WEEKLY = "1wk"

# Monatsgrad (dritte Zählung, NUR für Watchlist-Titel — Easys gezielte
# Studienobjekte). Zeigt die ganz großen, mehrjährigen Wellen. "max" holt die
# volle verfügbare Historie (Monatskerzen sind billig: wenige hundert Werte
# selbst über Jahrzehnte). NICHT für die Markt-Top-5 (die bleiben Tag+Woche).
DATA_PERIOD_MONTHLY = "max"
DATA_INTERVAL_MONTHLY = "1mo"
# Mindest-Datenlage für einen Monats-Count: 60 Monatskerzen = 5 Jahre. Begründung:
# der Monatsgrad SOLL mehrjährige Wellen zeigen — mit < 5 Jahren Historie gibt es
# schlicht keine große Struktur zu zählen, und ZigZag (Fenster 5) braucht links/
# rechts Raum für bestätigte Pivots. Darunter fail-soft KEIN Monats-Count (null),
# statt eine Struktur aus zu wenig Kerzen zu erzwingen.
MIN_BARS_MONTHLY = 60

# ---------------------------------------------------------------------------
# TWELVE-DATA-FALLBACK (Notfall, NUR US-Ticker — s. Diagnose #132/#133)
# ---------------------------------------------------------------------------
# Springt NUR ein, wenn yfinance für EINEN EINZELNEN US-Ticker (kein
# .DE-Suffix) fehlschlägt/leer bleibt UND das Secret TWELVE_DATA_API_KEY
# gesetzt ist — sonst bleibt das Verhalten exakt wie vorher (fail-soft,
# Ticker wird übersprungen). DE bleibt ausgeschlossen (Bezahlschranke bei
# Twelve Data, Diagnose #132). Details: scripts/elliott_pipeline.py,
# fetch_twelvedata / _make_yfinance_with_td_fallback.
TWELVE_DATA_OUTPUTSIZE = 500        # ~2 Jahre Handelstage, spiegelt DATA_PERIOD
# Obergrenze an Fallback-CALLS pro Pipeline-Lauf (Tag; Wochen-/Monatsgrad
# nutzen den Fallback nicht mit). Schützt gegen einen yfinance-Totalausfall,
# der sonst das GANZE Universum gegen Twelve Data würfe (Free-Tier: 800
# Requests/Tag, 8/Minute) statt nur einzelne fehlgeschlagene Ticker.
TWELVE_DATA_MAX_FALLBACK_CALLS = 20

# ---------------------------------------------------------------------------
# ALPHA-VANTAGE-FALLBACK (Notfall, NUR DE-Ticker — s. Diagnose #132/#134/#135)
# ---------------------------------------------------------------------------
# Springt NUR ein, wenn yfinance für EINEN EINZELNEN DE-Ticker (.DE-Suffix)
# fehlschlägt/leer bleibt UND das Secret ALPHA_VANTAGE_API_KEY gesetzt ist
# — sonst bleibt das Verhalten exakt wie vorher (fail-soft, Ticker wird
# übersprungen). Ergänzt den Twelve-Data-Fallback (US, oben): Twelve Data
# scheitert bei DE an einer Bezahlschranke (Diagnose #132), Alpha Vantage
# deckt DE laut Diagnose #135 ab. Details: scripts/elliott_pipeline.py,
# fetch_alphavantage / _make_yfinance_with_av_fallback.
# Obergrenze an Fallback-CALLS pro Pipeline-Lauf (Tag; Wochen-/Monatsgrad
# nutzen den Fallback nicht mit). Schützt gegen einen yfinance-Totalausfall,
# der sonst das GANZE Universum gegen Alpha Vantage würfe (Free-Tier: 500
# Requests/Tag) statt nur einzelne fehlgeschlagene Ticker. Niedriger als
# TWELVE_DATA_MAX_FALLBACK_CALLS, weil jeder DE-Ticker bis zu 3 Symbol-
# Kandidaten probieren kann (s. _alphavantage_candidates) — bei vollem
# Ausschöpfen also bis zu 3x so viele Requests je Fallback-Ticker.
ALPHA_VANTAGE_MAX_FALLBACK_CALLS = 15

# ---------------------------------------------------------------------------
# ZIGZAG / PIVOT-ENGINE
# ---------------------------------------------------------------------------
# Symmetrisches Bestätigungs-Fenster: ein Bar i ist erst dann ein bestätigter
# Pivot, wenn er das Extremum in [i-WINDOW, i+WINDOW] ist. Größeres Fenster =
# gröbere, robustere Pivots; kleineres = mehr, feinere Pivots.
# DEFAULT = 5 (Handelswoche links + rechts). Bewusst konservativ.
ZIGZAG_WINDOW = 5

# ---------------------------------------------------------------------------
# SCORE (v0) — HEURISTISCH, KEINE Wahrscheinlichkeit.
# ---------------------------------------------------------------------------
# Der Score ist eine bewusst simple, transparente Heuristik zur Sortierung.
# Er ist KEINE Wahrscheinlichkeits- oder Trefferquoten-Aussage. Deshalb heißt
# das Ausgabefeld ausdrücklich "score_heuristic" und jede Karte trägt den
# Status "heuristisch · unvalidiert".
#
# Zusammensetzung (Summe der drei Komponenten, Gewichte hier zentral):
#   1) Setup-Basis  : validierter Impuls + Kandidat am Ende W2 / W4 / Korr.-C
#   2) Fibonacci-Nähe: weicher Bonus, wenn Retracement nahe an Schlüssel-Fib
#   3) Invalidierungs-Abstand: Abstand des aktuellen Kurses zum K.o.-Level
SCORE_WEIGHTS = {
    "setup_base": 1.0,        # Multiplikator für die Setup-Basispunkte
    "fib_proximity": 1.0,     # Multiplikator für den Fibonacci-Bonus
    "invalidation_distance": 1.0,  # Multiplikator für den Abstands-Bonus
}

# Basispunkte je Setup-Typ (heuristische Rangordnung, kein Erwartungswert).
SETUP_BASE_POINTS = {
    "end_of_w2": 45.0,   # nach W1 + W2-Retracement, W3 erwartet
    "end_of_w4": 55.0,   # nach W1–W4, W5 erwartet (mehr Struktur bestätigt)
    "end_of_c": 40.0,    # nach A-B-C-Korrektur, Trendfortsetzung erwartet
}

# Schlüssel-Fibonacci-Level je Wellen-Typ (für den Nähe-Bonus).
FIB_TARGETS = {
    "w2_retrace": [0.5, 0.618],     # typische W2-Retracements
    "w4_retrace": [0.382, 0.5],     # typische W4-Retracements
    "c_retrace": [0.618, 1.0],      # typische C-Retracements
}
FIB_PROXIMITY_MAX_BONUS = 20.0      # max. Bonus bei perfekter Fib-Nähe
FIB_PROXIMITY_TOLERANCE = 0.15      # Retracement-Toleranz (±) für den Bonus

# Invalidierungs-Abstand: moderater Abstand = handelbares Risiko.
# Bonus skaliert linear bis INVALIDATION_DISTANCE_CAP (in %), danach flach.
INVALIDATION_DISTANCE_MAX_BONUS = 15.0
INVALIDATION_DISTANCE_CAP = 10.0    # % Abstand, ab dem der Bonus maximal ist

# SCHATTEN-Variante (Easy-Entscheid 23.10.2026, PR 3 von 4, Diagnose-
# Folgeauftrag) — NUR mitgeschrieben (forward_collection._new_record,
# Feld `score_shadow_inval_cap20`), NICHT im Live-Score/Ranking. Genau EINE
# Variante: derselbe Deckel-Mechanismus, nur auf 20 % Abstand verdoppelt,
# bei GLEICHER STEIGUNG (MAX_BONUS/CAP = 15/10 = 30/20 = 1,5 Punkte je %
# Abstand) — Fälle unter 10 % Abstand behalten dadurch exakt ihre
# Live-Punkte, der Höchstbonus verdoppelt sich. s. docs/validation_registry.md,
# 23.10.2026. Live INVALIDATION_DISTANCE_CAP/_MAX_BONUS oben UNVERÄNDERT.
INVALIDATION_DISTANCE_SHADOW_MAX_BONUS = 30.0
INVALIDATION_DISTANCE_SHADOW_CAP = 20.0

# Fibonacci-Extensions für Zielzonen (auf W1-Länge bezogen).
TARGET_EXTENSIONS = {
    "w3": [1.0, 1.618],   # Zielzone W3 = P2 + [1.0 .. 1.618] * len(W1)
    "w5": [0.618, 1.0],   # Zielzone W5 = P4 + [0.618 .. 1.0] * len(W1)
    "c_resume": [0.618, 1.0],
    # Ambitioniertere EXTENSION-Zielzonen (additiv, nur Anzeige — kein Einfluss
    # auf Score/Ranking). W3-Ext bezieht sich weiter auf die W1-Länge; W5-Ext
    # bewusst auf die NETTO-Strecke P0->P3 (nicht auf W1), damit das Ziel nicht
    # an einer kleinen W1 klebt.
    "w3_ext": [1.618, 2.618],  # Zielzone-Ext W3 = P2 + [1.618 .. 2.618] * len(W1)
    "w5_ext": [0.382, 0.618],  # Zielzone-Ext W5 = P4 + [0.382 .. 0.618] * |P3-P0|
}

# ---------------------------------------------------------------------------
# KONFLUENZ-MARKEN (Lit-Check-Punkt a) — REINE ANZEIGE + MESSUNG.
# ---------------------------------------------------------------------------
# Hintergrund: breit beachtete „Crowd-Marken" wirken über Beachtung, nicht über
# Ratio-Magie (Self-fulfilling). Fällt eine solche Marke mit unserer Zielzone
# oder Invalidierung zusammen, ist das ein Hinweis — aber KEIN Score-/Ranking-
# Faktor (Registry-Vorbehalt: Score-Wirkung erst nach Validierungsbefund). Alle
# Marken werden aus den BEREITS geladenen Tagesschlusskursen berechnet (KEINE
# neuen Fetches).
CONFLUENCE_TOLERANCE_PCT = 1.0     # Marke gilt als konfluent innerhalb ±1 %
CONFLUENCE_52W_LOOKBACK = 252      # Handelstage ~ 52 Wochen (52-Wochen-Hoch)
CONFLUENCE_SMA_WINDOW = 200        # 200-Tage-Linie (breit beachtet)
# Runde-Zahl-Stufen je Preisklasse: (Preis-Obergrenze exkl., Schrittweite).
# Begründung — Trader beziffern runde Marken größenabhängig: bei Penny-/Cent-
# Titeln zählen ganze Einheiten (1er), im zweistelligen Bereich die „5er/0er",
# dreistellig die Zehner, bei sehr teuren Titeln die 50er. So bleibt die Marke
# gleich „grob" wie die menschliche Wahrnehmung (≈ eine Stufe je Größenordnung).
CONFLUENCE_ROUND_STEPS = [(20.0, 1.0), (100.0, 5.0), (500.0, 10.0)]
CONFLUENCE_ROUND_STEP_LARGE = 50.0  # ab 500

# ---------------------------------------------------------------------------
# OUTPUT
# ---------------------------------------------------------------------------
TOP_N = 5                       # Sichtbare Top-N Kandidaten je Markt (episode-fähig,
                                 # großer Grad/Wochen-Fetch) — UNVERÄNDERT.
# „Ersatzbank" (Auftrag 23.09.2026, Nachrücker-Funktion, #118-Folge): Platz
# 6-8 werden ZUSÄTZLICH gespeichert (dieselben, bereits berechneten
# Kandidaten — kein neuer Datenabruf), aber NICHT standardmäßig angezeigt und
# NICHT episode-fähig (forward_collection.update_forward_collection liest
# weiterhin nur die ersten TOP_N). Deckt mehrfaches Ausscheiden am selben Tag
# ab, wenn das Frontend live erkennt, dass ein sichtbarer Top-5-Kandidat
# Zone/Invalidierung bereits erreicht hat (Nachrücker-Vorschau) — die echte
# Episode entsteht dafür erst beim nächsten regulären Lauf, wenn er dann
# selbst in den sichtbaren TOP_N steht.
TOP_N_STORED = 8
SCHEMA_VERSION = 1              # additiv erweiterbar; bei Breaking-Change +1
CARD_STATUS = "heuristisch · unvalidiert"

# Kanonischer Report + veröffentlichte Kopie im Pages-Root (/docs).
# Siehe README/PR: GitHub Pages aus /docs sieht Dateien AUSSERHALB /docs nicht,
# darum wird der Report zusätzlich nach docs/data/ gespiegelt.
REPORT_PATH = "data/report.json"
REPORT_PATH_PUBLISHED = "docs/data/report.json"

# Persönliche Watchlist (Squeeze-Muster): committete Datei im Repo-Root, aus dem
# Browser via GitHub-Contents-API gepflegt. Die Pipeline liest sie und läuft die
# Ticker durch die VOLLE Analyse — unabhängig vom Top-5-Ranking der Märkte.
# Fail-soft: fehlt/kaputt -> leere Watchlist. Watchlist-Einträge fließen NIE in
# die Forward-Sammlung (Populations-Schutz, siehe docs/validation_registry.md).
WATCHLIST_PATH = "watchlist_personal.json"
WATCHLIST_MAX = 30              # harte Obergrenze (Schutz gegen Fetch-Flut)

# Kuratierte Ticker-Metadaten (Klartext-Name + Sektor). Bewusst als committete
# Mapping-Datei statt yfinance .info je Ticker (teuer/ratelimit-anfällig).
# Fail-soft: fehlt die Datei oder ein Ticker, wird auf den Ticker
# zurückgefallen (Name = Ticker, Sektor = "").
TICKER_META_PATH = "data/ticker_meta.json"

# ---------------------------------------------------------------------------
# DATEN-ABDECKUNGS-WÄCHTER (24.10.2026, Auftrag 1 von 6, Easy-Entscheid)
# ---------------------------------------------------------------------------
# Je Lauf/Quelle persistierte Zahlen (data/source_coverage.json, Ringpuffer).
# Siehe scripts/source_coverage.py für die volle Begründung.
SOURCE_COVERAGE_RING_MAX = 500
# Fenster je Quelle — Kurse liefern an jedem Handelstag praktisch IMMER,
# ein Ausfall soll binnen 24 h auffallen. KI-Kommentare hängen vom Secret/
# Tagesbudget ab, ein leerer Tag ist dort normaler -> 7-Tage-Fenster.
SOURCE_COVERAGE_WINDOW_HOURS = {"kurse_us": 24, "kurse_de": 24}
SOURCE_COVERAGE_WINDOW_DAYS = {"ki_kommentare": 7}

# ---------------------------------------------------------------------------
# STALENESS
# ---------------------------------------------------------------------------
# Alters-Untergrenze für den sichtbaren Frontend-Staleness-Hinweis. Die
# EIGENTLICHE Staleness-Entscheidung (Banner UND Push-Wächter) ist zusätzlich
# KALENDERBEWUSST (scripts/market_calendar.py): kein Wochenend-/Feiertags-
# Fehlalarm — es wird gegen den letzten ERWARTETEN Werktags-Lauf gerechnet.
STALENESS_HOURS = 30

# ---------------------------------------------------------------------------
# PUSH / SELBSTÜBERWACHUNG (Stufe 1 — bewusst fast stumm, siehe scripts/notify.py)
# ---------------------------------------------------------------------------
# ntfy-Topic kommt aus der Umgebung (NTFY_TOPIC, als Repo-Secret gesetzt); leer
# -> kein Push (graceful). NIE hardcoden.
#
# Score-Status-Review-Wecker: Datum, bis zu dem eine Validierungs-Auswertung
# fällig ist (grob projiziert, wenn n>=100 gereifte Setups erreicht sind). NACH
# der Auswertung MENSCHLICH neu setzen (Datum in die Zukunft) oder auf None.
# Automatisiert wird NUR das ERINNERN — nie der Status-Wechsel. Auch in
# docs/validation_registry.md dokumentiert (dort die menschliche Kopie).
SCORE_REVIEW_BY = "2027-06-30"   # ISO-Datum oder None (Easy 14.12.2026: = spätester Auswertungstag H-EDGE-1)
STATUS_REVIEW_WEEKDAY = 0        # 0 = Montag; Drossel ~1x/Woche (Daily läuft 1x/Tag)

# Score-Alert: EINMALIGER Push, wenn ein Kandidat in SEINER Episode NEU die
# Schwelle SEINES Setup-TYPS erreicht (Flanke, nicht Zustand — siehe
# forward_collection.score_alert_edges). Watchlist-Karten sind ausgenommen
# (eigene Auswahl, nicht Teil der gerankten Population). Bewusst ein
# Aufmerksamkeits-Hinweis, KEIN Signal.
#
# BERICHTIGUNG 31.07.2026 — die alte feste Schwelle 90 war KONSTRUKTIV TOT.
# Der Score ist die Summe dreier gedeckelter Komponenten; das erreichbare
# Maximum ist SETUP_BASE_POINTS[typ] + FIB_PROXIMITY_MAX_BONUS +
# INVALIDATION_DISTANCE_MAX_BONUS — für den besten Typ (end_of_w4) also exakt
# 90.00, und der Vergleich lautete `> 90`. Über 53 committete Report-Stände
# (500 Einzel-Scores) lag der Höchststand bei 89.84. Der frühere Kommentar hier
# las das als „bewusst fast stumm"; richtig war „unmöglich". Die Stille vom
# 22.07. bis 31.07. ist deshalb KEINE Aussage über die Lage.
#
# Jetzt wird die Schwelle ZUR LAUFZEIT aus denselben Konstanten berechnet, je
# Setup-Typ. Ändert jemand einen Deckel, wandert die Schwelle mit — es gibt
# keine zweite Zahl, die still veralten kann. Der Anteil ist die EINZIGE neue
# Konstante.
SCORE_ALERT_FRACTION = 0.98      # Anteil des erreichbaren Typ-Maximums (>= löst aus)


def score_max(setup_type: str) -> float:
    """Erreichbares Maximum des Scores für diesen Setup-Typ.

    Summe der drei gedeckelten Komponenten. Bewusst hier und nicht in der
    Pipeline: die Schwelle und die Deckel sollen aus DERSELBEN Datei kommen.
    """
    return (SETUP_BASE_POINTS[setup_type] + FIB_PROXIMITY_MAX_BONUS
            + INVALIDATION_DISTANCE_MAX_BONUS)


def score_alert_threshold(setup_type: str) -> float:
    """Alarm-Schwelle dieses Typs — ausgelöst wird ab ``score >= threshold``."""
    return SCORE_ALERT_FRACTION * score_max(setup_type)


def score_alert_threshold_max() -> float:
    """Die STRENGSTE Schwelle über alle Typen.

    Rückfall, wenn der Setup-Typ eines Kandidaten nicht bestimmbar ist (z. B.
    ein Report aus einer älteren Fassung). Bewusst nicht „dann kein Alarm":
    genau daran ist der Alarm schon einmal still gestorben. Konservativ heißt
    hier: es feuert weiterhin, nur erst ganz oben.
    """
    return max(score_alert_threshold(t) for t in SETUP_BASE_POINTS)


# Woran der Setup-Typ im `count_label` eines Report-Kandidaten wiedererkannt
# wird. Der Report führt den Typ NICHT als eigenes Feld — und bekommt hier auch
# keins: eine Alarm-Justierung darf den Report nicht verändern. Ein
# LAUFZEIT-Test schickt echte `classify_setup`-Ausgaben durch diese Zuordnung,
# damit Beschriftung und Marker nicht auseinanderlaufen können.
SETUP_LABEL_MARKER = {
    "end_of_w4": "Ende W4",
    "end_of_w2": "Ende W2",
    "end_of_c": "Ende C",
}

# ---------------------------------------------------------------------------
# HEALTH-CHECK STUFE 2 (ab 27.07.2026, siehe scripts/health_check.py)
# ---------------------------------------------------------------------------
# Stufe 1 meldet ABSTURZ und AUSFALL. Stufe 2 schließt die Lücke „Lauf war
# technisch erfolgreich, liefert aber Unsinn" — Plausibilitäts-Regeln am Ende
# des Laufs, gebündelt in EINEN flankengetriggerten Push.
#
# WICHTIG (Registry-Abgrenzung): Alle Schwellen hier sind **Betriebs-Parameter**
# der Selbstüberwachung — sie steuern, wann sich das System MELDET. Sie sind
# ausdrücklich KEINE Auswertungs-Definitionen (kein Score, kein Erfolgsmaß,
# keine Populations-Regel) und dürfen deshalb ohne neue Registry-Version
# justiert werden. Die Registry führt sie nur nachvollziehbar auf.
HEALTH_MIN_CANDIDATES = 3        # < N Top-Einträge je Markt trotz Kandidaten -> warn
HEALTH_MAX_FETCH_ERROR_PCT = 10.0  # (empty_data+fetch_error)/Universum -> warn
HEALTH_MAX_DEAD_DELTA = 3        # Anstieg toter Ticker ggü. Vorlauf -> warn
HEALTH_AGENT_MIN_OK = 5          # < N von 10 Karten mit KI-Kommentar -> warn
HEALTH_WARN_REPEAT_RUNS = 3      # warn wiederholt sich frühestens nach N Läufen
HEALTH_BAR_LAG_CRIT = 2          # ab so vielen Handelstagen Kurs-Rückstand -> crit
                                 # (1 = der bekannte Ein-Tag-Versatz -> warn)
# Flanken-Marker der Health-Pushes (wie die Sammlung von daily.yml committet).
HEALTH_STATE_PATH = "data/health_state.json"

# ---------------------------------------------------------------------------
# HEARTBEAT-PUSH (ab 28.07.2026, siehe scripts/health_check.py)
# ---------------------------------------------------------------------------
# Bisher meldete sich das Tool NUR bei Problemen. Der OK-Push hat zwei Zwecke:
# die positive Rückmeldung — und vor allem einen HERZSCHLAG. Bleibt er aus, ist
# der Lauf ausgefallen. Das ist unabhängig vom Staleness-Wächter, der selbst am
# GitHub-Scheduler hängt: am 27.07. fiel der Werktags-Cron aus, ohne dass etwas
# meldete (der Wächter läuft in einem eigenen Cron — fällt der Scheduler aus,
# schweigen beide). Ein AUSBLEIBENDER Herzschlag ist deshalb das ehrlichere
# Signal als ein Wächter, der dieselbe Infrastruktur braucht.
HEARTBEAT_ENABLED = True
# "daily" = nach jedem erfolgreichen Werktags-Lauf; "weekly" = nur am
# HEARTBEAT_WEEKDAY. Umstellen ändert NUR die Melde-Frequenz, nie eine Prüfung.
HEARTBEAT_FREQUENCY = "daily"    # "daily" | "weekly"
HEARTBEAT_WEEKDAY = 0            # 0 = Montag, nur bei FREQUENCY == "weekly"
# Runde Meilensteine der Sammlung: bei jedem Überschreiten eines Vielfachen
# dieser Schrittweite trägt der Herzschlag einen Hinweis. 25 passt zur
# n>=100-Auswertungsschwelle (4 Etappen) ohne zu plaudern.
HEARTBEAT_MILESTONE_STEP = 25
