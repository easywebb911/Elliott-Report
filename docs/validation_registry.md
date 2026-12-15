# Validierungs-Register — Score-Validierung (Forward-Sammlung)

**Registriert am 22.07.2026 — VOR der ersten gesammelten Zahl.**
Diese Erfolgs-Definition ist vorab festgeschrieben (Präregistrierung). Sie darf
nicht nachträglich zugunsten eines gewünschten Ergebnisses geändert werden.

> **Der Score ist bis auf Weiteres `heuristisch · unvalidiert`.** Dieses Register
> legt fest, was „validiert" überhaupt bedeuten würde — und dass ein
> Punktschätzer allein das nie belegt.

## Was gesammelt wird (forward-only, je Kandidat ab Karten-Erscheinen)

Ab dem Tag, an dem ein Kandidat auf einer Karte erscheint, werden über einen
Horizont von **10 Handelstagen** ausschließlich vorwärts (forward-only)
gesammelt:

- **`target_hit`** — Basis-Beobachtungszone erreicht **VOR** der Invalidierung (binär).
- **`ext_hit`** — Extension-Zone erreicht **VOR** der Invalidierung (binär).

> **Entry-Regel (Prinzip, festgeschrieben 23.07.2026 — PRU-Befund).** Ein Kandidat
> ist nur **auswertbar**, wenn bei Record-Anlage der Schlusskurs **UNTER
> `target_zone.low`** liegt — die Zone darf erst **nach** der Anlage erreicht
> werden, sonst ist der „Treffer" ein Look-ahead-Artefakt und keine Vorhersage.
> Analog für `ext_hit` mit `extension.low`. **Hintergrund:** die stillschweigenden
> Annahmen der Backtest-Literatur (ein Signal wird zum Signalzeitpunkt eröffnet,
> die Zone liegt noch voraus) müssen hier als **explizite Regeln** stehen — der
> PRU-Befund vom 23.07. zeigte, dass sie sonst still verletzt werden. Umsetzung:
> Guard in `mature_record` ab 23.07. (s. u. „Änderungs-Log").
- **`invalidated`** — Invalidierung zuerst gerissen (binär).
- **`max_gain_10d`** — maximaler Gewinn im Horizont (relativ zum Einstiegskurs).
- **`max_drawdown_10d`** — maximaler Rückgang im Horizont (relativ).
- **`r_multiple`** — max. Gewinn ÷ Abstand Kurs→Invalidierung (Reward in R).

## Wann Erfolg als BELEGT gilt

Erfolg gilt **NUR** als belegt, wenn **BEIDES** zutrifft:

1. Die **Trefferquote** schlägt einen **Zufalls-Benchmark** (gleiche Aktien,
   zufällige Einstiegstage, gleiche relative Zonen-/Stop-Distanzen)
   **Holm-korrigiert signifikant**, UND
2. die **Bootstrap-CI-Untergrenze der AUC** (Score vs. `target_hit`) liegt
   **> 0,5**.

## Regeln (nicht verhandelbar)

- Auswertung **erst ab n ≥ 100 AUSWERTBAREN Setups** (gereift **und nicht**
  vom PRU-Guard ausgeschlossen — siehe nächster Punkt). „Gereift" allein reicht
  nicht; die n-Schwelle zählt `eval_counts(...)[2]` (auswertbar).
- **PRU-Guard / „Kurs schon bei Anlage über der Zone" (ab 23.07.2026, s. u.):**
  War der Schlusskurs am Anlage-Tag bereits **≥ Zonen-Unterkante**, ist ein
  späterer „Treffer" ein **Look-ahead-Artefakt** (die Zone war zum Anlage-
  Zeitpunkt schon erreicht, keine Vorhersage). Solche Records reifen **normal**
  aus (Invalidierung, `max_gain/drawdown/r_multiple` voll gültig), aber
  `target_hit`/`ext_hit` sind **gesperrt** (auf 0, nie 1) und `pre_reached_target`
  / `pre_reached_ext` markieren sie. Records mit `pre_reached_*` **oder**
  `pre_guard_contaminated` sind aus **Trefferquote UND AUC** ausgeschlossen —
  sie zählen NICHT zur n ≥ 100-Population. Die Invalidierungs-Statistik bleibt
  von ihnen unberührt gültig.
- Das **Marktregime** wird je Record mitprotokolliert (z. B. SPY/DAX über/unter
  der 200-Tage-Linie).
- Forward-Daten werden **NIE mit Backfill gepoolt**.
- **Persönliche Watchlist-Ticker gehören NICHT zur Population.** Sie sind eine
  eigene Selektion, keine Tool-Auswahl; sie einzumischen würde die Auswahl-
  Verzerrung messen statt den Score. Der Schutz ist **baulich**: die Sammlung
  liest ausschließlich die Markt-Top-5 (`markets[].candidates`); die Watchlist
  lebt im separaten Feld `watchlist` und wird nie gesammelt. Ein Watchlist-Ticker
  zählt nur, wenn er **unabhängig** einen Top-5-Platz verdient.
- **Der Stichtag berichtet ZWEI Rechnungen, nicht eine** (festgelegt 08.08.2026,
  ausführlich im Änderungs-Log unten): eine **Primärauswertung** über **alle**
  auswertbaren Records und eine **Sensitivitätsauswertung** über dieselben
  Records **ohne jeden**, der mindestens einen der Qualitäts-Marker trägt.
  Beide werden **nebeneinander** berichtet; weichen sie im Verdikt ab, wird das
  ausgewiesen und **nicht** nachträglich zugunsten einer Seite entschieden.
  **Keine weiteren Varianten post hoc.**
- Ein **Punktschätzer allein ist nie Bestätigung**.
- **Cluster-Sensitivität der AUC ab der nächsten offiziellen Auswertung**
  (festgelegt 08.10.2026, Diagnose-Quelle: `SESSION_HANDOVER.md`, Eintrag
  „03.10.2026 — Robustheits-Hinweis, explorativ, keine Änderung der
  Primärauswertung" (#164)). **ANLASS:** die Bootstrap-CI-Untergrenze der
  AUC hängt an der Resampling-Einheit — primär (fallweise, n=101,
  `data/evaluation/ergebnis.json`) **0,5138**; Tag-Block-Bootstrap (Block =
  Entry-Kalendertag, 23 Blöcke) **0,5192–0,5216** (über 0,5, über fünf
  Seeds); Ticker-Block-Bootstrap (Block = Ticker, 71 Cluster) fällt in
  **allen fünf** geprüften Seeds **unter 0,5** (**0,4928–0,4964**). Die
  Signifikanz der AUC hängt also an der Gruppierung, nicht nur am
  Punktschätzer.

  **TRANSPARENZ zur Regel selbst:** diese Regel wurde in Kenntnis der
  Ergebnisse auf den ersten 101 Fällen (#121, 06.09.2026) aufgestellt, und
  die nächste offizielle Auswertung wird diese 101 Fälle voraussichtlich
  erneut enthalten (die Population wächst additiv, nichts fällt heraus).
  Sie kann die nächste Auswertung deshalb nur **erschweren** — weitere,
  strengere Untergrenzen, die auch unter 0,5 fallen können — niemals
  **erleichtern**. Sie ist kein nachträglicher Versuch, ein günstigeres
  Ergebnis zu erzeugen.

  **Regel:** Ab der nächsten offiziellen Auswertung **nach** dem
  06.09.2026 (#121) wird die Bootstrap-CI der AUC für die
  **Primärrechnung, Population (a)** (alle auswertbaren Fälle) zusätzlich
  in zwei weiteren, fest definierten Varianten berechnet — **NUR für
  Population (a)**, NICHT für die Sensitivitätsauswertung, Population
  (b) (s. Regel „ZWEI Rechnungen" oben):
  - **Tag-Block-Bootstrap** (Population (a)) — Block = Entry-Kalendertag
    (`first_seen_date`).
  - **Ticker-Block-Bootstrap** (Population (a)) — Block = Ticker.

  Beide fest mit: **10.000 Ziehungen**, **CI-Niveau 0,975**, **fünf feste
  Seeds** (ausgeschrieben, Reihenfolge wie in der Diagnose vom 03.10.2026):
  **20260728, 1, 42, 7, 999**.

  Berichtet werden damit genau **vier** AUC-Untergrenzen, einzeln benannt:
  **primär (a)**, **Tag-Block (a)**, **Ticker-Block (a)**, **primär (b)**
  — für Population (b) wird ausschließlich die bestehende, fallweise
  Primärrechnung berichtet, keine Cluster-Varianten. Weicht eine
  Untergrenze (≤ 0,5) von einer anderen (> 0,5) ab, wird das
  **ausgewiesen, nicht entschieden** — keine Post-hoc-Varianten darüber
  hinaus.

  **Die Erfolgsdefinition oben ("Wann Erfolg als BELEGT gilt") bleibt
  UNVERÄNDERT:** sie bezieht sich weiterhin ausschließlich auf die
  primäre (fallweise) Bootstrap-CI der AUC. Diese Regel fügt zusätzliche
  Berichterstattung hinzu, ersetzt und entscheidet nichts. Das Verdikt vom
  06.09.2026 (#121, NICHT BESTANDEN wegen Trefferquote, p=0,38) bleibt
  unberührt.

  **Nicht festgelegt (Vormerkung):** eine gleichzeitige Gruppierung nach
  Ticker UND Tag (zweidimensionales Clustering) wurde nicht geprüft und
  ist nicht Teil dieser Regel.

  **Umsetzung:** als eigenes Skript (NICHT in `evaluate.py`), mit einem
  Test, der diese Zusage festnagelt — eigener Folgeauftrag, muss **vor**
  der nächsten offiziellen Auswertung fertig sein (Wiedervorlage s.
  `SESSION_HANDOVER.md`). Im Auswertungsbericht dieses Skripts wird die
  **Cluster-Anzahl jeder Rechnung direkt neben ihrer Untergrenze**
  ausgewiesen (z. B. „Tag-Block (a), 23 Blöcke: Untergrenze …"), und die
  **AUC-Zahlen werden deutlich von den Trefferquote-Zahlen getrennt**
  dargestellt — keine gemeinsame Tabelle/Liste, in der beide Kriterien
  vermischt erscheinen.

  **Hinweis auf mögliche Spannung zur vorstehenden Regel** (gemeldet,
  nicht einseitig entschieden): die Regel „Der Stichtag berichtet ZWEI
  Rechnungen, nicht eine" (oben, 08.08.2026, #83/#84) schließt „weitere
  Varianten post hoc" aus. Gemeint war dort die post-hoc-Auswahl
  eingeschlossener Records (Primär vs. Sensitivität), nicht die
  Resampling-Methodik der AUC — diese Regel hier ist vorab, datiert und
  methodisch fest definiert für eine künftige Auswertung, keine
  nachträgliche, ergebnisabhängige Variante. Dennoch: zwei zusätzliche
  Untergrenzen neben Primär und Sensitivität erweitern die Berichterstattung
  faktisch von „zwei Rechnungen" auf vier Zahlen allein für die AUC — Easy
  sollte das bewusst zur Kenntnis nehmen.

  **Nachtrag 08.10.2026 — Umsetzung:** `scripts/
  evaluate_cluster_sensitivity.py`, #167. Reproduziert die Zahlen aus
  dem Handover-Eintrag #164 bei Seed 20260728 exakt (Tag-Block (a)
  [0,5216; 0,7576], Ticker-Block (a) [0,4963; 0,7860], n=101, Commit
  `dd79b31`) — keine Abweichung.

- **10./11.10.2026 — Sekundäre Erfolgsregel „nicht invalidiert"
  (Easy-Entscheid, Variante B).** Zusätzlich zur Primärwertung eine
  zweite, explorative Zeile: Beobachtungszone erreicht, Extension erreicht UND
  gereift-neutral (Zeitablauf ohne Invalidierung) zählen hier POSITIV;
  nur „invalidiert" zählt NEGATIV — eine weichere Latte als `target_hit`.

  **TRANSPARENZ-KLAUSEL (wie #166):** diese Regel entstand NACHTRÄGLICH,
  in Kenntnis des Primärverdikts vom 06.09.2026 (#121, NICHT BESTANDEN)
  und der seither gesammelten Fälle — sie kann die wahrgenommene
  Erfolgsquote nur verbessern, nie verschlechtern (per Konstruktion
  ⊇ `target_hit`). Das ist explizit festgehalten, nicht verschleiert.

  **Die Erfolgsdefinition oben („Wann Erfolg als BELEGT gilt") bleibt
  UNVERÄNDERT** — ausschließlich `target_hit` gegen die Zufalls-Baseline,
  Holm-korrigiert über die Primär-Familie (Trefferquote, AUC). Diese
  Regel ersetzt und entscheidet nichts; das Verdikt vom 06.09.2026 bleibt
  unberührt.

  **Umsetzung:** eigenes Skript (NICHT `evaluate.py`),
  `scripts/evaluate_nicht_invalidiert.py`. Population identisch zur
  Primärauswertung (`evaluate.build_population`, keine zweite
  Definition). Pflicht-Stratifizierung Setup-Typ (Ende W2/Ende W4, wie
  von PR #170 für künftige Sekundär-Rahmen verlangt). Zellen unter
  `SECONDARY_MIN_N = 30` bleiben unausgewertet („zu wenige Fälle").
  Zusammensetzung der Positiven (echte Beobachtungszonen-Treffer vs.
  gereift-neutral) wird separat ausgewiesen, OHNE eigenen p-Wert — eine
  Quote „neutral vs. Zufall" wäre tautologisch (neutral ist per
  Konstruktion eine Teilmenge der Positiven). **Korrektur:**
  Benjamini-Hochberg (FDR, alpha=0,10 — eigene Wahl dieses Skripts, kein
  Repo-Präzedenzwert) NUR über die tatsächlich gerechneten
  Baseline-Vergleichszellen dieser sekundären Familie; die
  Primärkriterien bleiben unverändert bei Holm.

  **Zufalls-Baseline:** dieselbe Momentaufnahme-Methodik wie
  `evaluate.benchmark_test` (gleicher Ticker, zufälliger Einstiegstag,
  gleiche relative Abstände, gleicher Horizont) — braucht aber eine neue,
  parallele Simulationsfunktion (`simulate_nicht_invalidiert`), weil
  `evaluate.simulate_hit` nur das Zieltreffer-Bit zurückgibt und die
  Information, ob ein Nicht-Treffer an einer Invalidierung oder an
  bloßem Zeitablauf lag, dabei verwirft. `evaluate.py` bleibt dabei
  unverändert (SHA-gepinnter Test).

  **Erster Lauf (11.10.2026, n=157, Kursbasis `data/eval_prices.json`
  nicht vorhanden — Zufalls-Baseline „nicht durchführbar", nur die rohen
  Quoten):** gesamt 79,0 % (124/157), Ende W4 76,6 % (49/64), Ende W2
  80,6 % (75/93); davon 61 echte Beobachtungszonen-Treffer, 63 gereift-neutral.

  **KORREKTUR 11.10.2026 (nicht still überschrieben, sondern als eigener
  Nachtrag sichtbar — Easy hat auf eine missverständliche Nebeneinander-
  Stellung hingewiesen):** Der ursprüngliche Satz „Zum Vergleich,
  unverändert: Primär-Trefferquote 44,6 %" direkt neben der
  61/157-Angabe konnte wie ein Vergleich auf **derselben Fallbasis**
  wirken. Das stimmt nicht: 44,55 % ist die **eingefrorene offizielle
  Auswertung vom 06.09.2026** (#121, n=101) — sie wird **nicht**
  automatisch nachgerechnet, wenn neue Episoden reifen („Auswertung v1"
  ist per Moduldoc eingefroren). Richtig gegenübergestellt: Primärzahl
  44,6 % bei n=101 (06.09.2026) **versus** die heutige Trefferquote nach
  derselben Primärregel (`target_hit`) bei der gewachsenen Population,
  61/157 = 38,9 % — **andere Fallbasis, kein Vergleich, kein Verdikt**.
  Das Skript gibt seitdem beide Zahlen so beschriftet aus.

  **VERLUSTBILD (Easy-Entscheid, Variante A, 11.10.2026, #177):**
  zusätzlich zur Quote die Kehrseite — explorativ, NACHTRÄGLICH definiert,
  dieselbe Kopfzeile wie oben.
  - **Gesamt-Verlustbild:** 67 von 157 (42,7 %) sind invalidiert ODER
    gereift-neutral im Minus am Tag 10 (invalidiert 33, neutral-im-Minus
    34) — direkt neben die 79,0-%-Quote gestellt.
  - **Neutrale Fälle (n=63):** `r_erreicht_basis` (= `neutral_r` aus
    `forward_collection.mature_record`, WIEDERVERWENDET) zeigt **34 von
    63 (54 %) im Minus** am Tag 10, Median −0,044 R. Nach Setup-Typ: Ende
    W4 (n=17) **unter `SECONDARY_MIN_N`, nicht interpretieren**; Ende W2
    (n=46) Median 0,000 R.
  - **61 Beobachtungszonen-Treffer:** 13 davon liegen am Tag 10 trotzdem
    unter dem Einstieg — nur ausgewiesen, nicht in eine Quote gemischt.
  - **Gap-Messung bei 33 Invalidierten** (Close-basiert, NICHT Intraday):
    alle 33 rutschen unter die Marke durch (0 exakt auf der Marke),
    Median −1,77 %, größter Durchrutsch −48,98 %; in R (`risiko_abstand`,
    WIEDERVERWENDET, 25 Fälle mit gültigem Risiko) Median −1,192 —
    schlechter als die angenommene glatte −1R.
  - **Stopp-gerissen-Quote (21,0 %) als Baseline-Komplement:** keine neue
    Simulation — derselbe p-Wert wie „nicht invalidiert" (gesamt),
    nur gespiegelt; „nicht durchführbar" ohne Kursbasis, wie oben.

  **Fragile Annahme geprüft, nicht angenommen:** „`r_erreicht_basis < 0`
  heißt Verlust am Tag 10" stimmt, weil das Feld exakt
  `(Tag-10-Close − Entry) / Risiko` ist (`forward_collection.py` Zeile 328)
  — keine Mehrdeutigkeit.

  **WIEDERVORLAGE:** Score-Review 07.12.2026.

- **11.10.2026 — Cluster-Sensitivität für die sekundäre Erfolgsregel
  (Easy-Entscheid, Variante A).** Anlass: Stopp-gerissen-Quote 21,0 %
  gegen Zufalls-Mittel 15,2 % (Lauf 38149306463); 24 von 33
  Invalidierungen teilen sich einen Kalendertag, 32 von 33 eine
  ISO-Woche; 38 von 103 Tickern haben mehrere Kandidaten — die Fälle
  sind NICHT unabhängig.

  **TRANSPARENZ-KLAUSEL:** diese Regel entstand NACHTRÄGLICH, in
  Kenntnis des Laufs 38149306463 und der darin beobachteten
  Clusterung — sie wurde gezielt gewählt, um diese bereits bekannte
  Beobachtung zu prüfen, nicht blind vorab festgelegt. Das ist explizit
  festgehalten, nicht verschleiert.

  **Methode (analog #166/#167, Block-Bootstrap nach Tag und nach
  Ticker):** `evaluate_cluster_sensitivity._bloecke` WIEDERVERWENDET für
  die Blockbildung; die Bootstrap-Statistik selbst ist NEU
  (`scripts/evaluate_nicht_invalidiert.cluster_sensitivitaet_nicht_invalidiert`),
  weil #166/#167 eine AUC auf Scores/Labels resampeln, hier aber eine
  Differenz „beobachtete Quote minus Zufalls-Quote" gefragt ist —
  beides setzt dieselbe Blockbildung ein, aber eine andere Statistik
  je Ziehung. Punktschätzung EINMAL auf den echten Fällen (Zufalls-Seite
  als Pool-Mittelwert); die Bootstrap-Verteilung bestimmt NUR das
  Konfidenzintervall. NUR Zelle „gesamt" (Umfangsbegrenzung wie
  #166/#167). 5 feste Seeds (20260728, 1, 42, 7, 999), je 10.000
  Ziehungen, Konfidenzniveau 0,975 — identische Konstanten wie
  `evaluate_cluster_sensitivity`. Stopp-gerissen-Variante: keine zweite
  Bootstrap-Rechnung, Differenz × −1, CI-Grenzen vertauscht und
  gespiegelt (wie `stopp_baseline`, #177).

  **Keine neue Aussage, nur eine neue Sicht:** das Verfahren entscheidet
  nichts und ersetzt nichts — es zeigt zusätzlich zu Punktschätzung und
  p-Wert, wie breit das Konfidenzintervall der Differenz wird, wenn man
  Tage bzw. Ticker statt einzelner Fälle als Resampling-Einheit nimmt.
  Ob ein Intervall die 0 einschließt, wird ausgewiesen — ohne
  Verdikt-Sprache.

  **`scripts/evaluate.py` unverändert** (SHA-gepinnter Test), keine
  Workflow-Änderung — die Rechnung läuft im selben
  `evaluate_nicht_invalidiert.py`-Aufruf wie bisher; Laufzeit-Prüfung
  dieses PRs: 2 Blockarten × 5 Seeds × 10.000 Ziehungen bei n=157 ca.
  13 Sekunden — weit innerhalb des 25-Minuten-Timeouts von
  `eval_nicht_invalidiert.yml`.

  **WIEDERVORLAGE:** 07.12.2026 (zusammen mit dem Score-Review oben).

## Score-Status & Review-Wecker (`review_by`)

**Status:** `heuristisch · unvalidiert` — bleibt so, **bis** die obige
Erfolgs-Definition BELEGT ist. Der Status-Wechsel ist **rein menschlich**; nichts
automatisiert ihn.

**`review_by` (menschliche Kopie):** aktuell **2027-06-30** (Easy-Entscheid
14.12.2026: spätester Auswertungstag von H-EDGE-1; vorher 2026-12-07, grob
projiziert, wann n ≥ 100 gereift erreicht sein könnte). Die maschinenlesbare Quelle liegt in
`config.SCORE_REVIEW_BY`; **beide bei einer Änderung zusammen pflegen.** Ein
schlanker Wecker (`scripts/notify.py`) erinnert ~1×/Woche per ntfy, wenn das Datum
überschritten ist — er **ändert nichts**, weckt nur. Nach einer Auswertung wird
`review_by` **menschlich** neu gesetzt (Datum in die Zukunft) oder auf `None`
(abgeschaltet). Der Meilenstein-Push (n ≥ 100 tatsächlich gereift) feuert
zusätzlich datengetrieben genau einmal.

## Sammel-Mechanik (Kurzfassung)

- Ein Record **pro Ticker-Episode**. Kein Doppel-Record, wenn derselbe Ticker am
  Folgetag wieder in den Top-5 ist. **Wiederauftauchen nach Verschwinden = neue
  Episode.**
- Ein aus den Top-5 gefallener Ticker ändert **nichts** an offenen Records — die
  Episode reift trotzdem aus (kein Survivorship-Bias).
- Gesammelt wird in `data/forward_collection.json` (separat von
  `report.json`, additiv, revertierbar via `scripts/purge_forward_collection.py`).
- Fail-soft: ein Sammel-Fehler darf den Report nie brechen.

## Zusätzlich mitprotokollierte Felder (nur Anzeige/Backtesting)

Rein für die Review-Ansicht (Hamburger-Menü → „Validierung / Backtesting"),
**ohne** Einfluss auf die obige Erfolgs-Definition oder auf Score/Ranking:

- **`count_label`, `chart_points`, `count_wave_labels`** — die Auszählung zum
  **Anlage-Zeitpunkt** (Pivots Datum/Kurs/Art + Wellen-Ziffern). **Point-in-time
  eingefroren:** werden bei späteren Läufen nie geändert, damit die damalige
  Zählung exakt verortbar bleibt.
- **`price_path`** — die Folgetags-Schlusskurse (max. `HORIZON_DAYS`), je Lauf
  deterministisch aus der vollen Historie neu aufgebaut.
- **`confluence`** (ab 23.07.2026 gesammelt) — **reines Mess-Feld**: welche breit
  beachteten Crowd-Marken (52-Wochen-Hoch, 200-Tage-Linie, nächste runde Zahl)
  innerhalb ±1 % mit Beobachtungszone bzw. Invalidierung zusammenfallen (`{target, invalidation}`).
  **Point-in-time zum Anlage-Zeitpunkt eingefroren** (nie nachträglich geändert).
  **KEINE Score-/Ranking-Wirkung** (Registry-Vorbehalt). Zweck: die spätere
  n ≥ 100-Auswertung kann als **eigene Dimension** testen, ob Konfluenz-Zonen öfter
  treffen — eine etwaige Score-Wirkung käme **erst nach** einem Validierungsbefund.
- **`a_correction_observed`, `a_retrace_pct`, `a_observe_until`** (W5→A-Nachprüfung,
  **ab 24.07.2026 gemessen**) — **reines Mess-Feld**: folgt nach einem erfüllten
  **Ende-W4-Treffer** (`target_hit`, gereift, **nicht** PRU-ausgeschlossen) die
  theorie-gemäße Korrektur A? Nach dem Episoden-Hoch werden **`A_OBSERVE_DAYS = 10`**
  weitere Handelstage beobachtet; `a_correction_observed = true`, sobald der Kurs
  **≥ `A_RETRACE_MIN = 38,2 %`** (Fibonacci-Minimum) der W5-Strecke (P4→Hoch)
  zurückläuft, `false` bei vollem Fenster ohne Rücklauf, `null` solange das Fenster
  offen ist bzw. keine Messung greift. **Angehängtes Beobachtungsfenster** — es
  **verlängert oder ändert die bestehende Reifung nicht** (separater Durchgang,
  Reifungs-Zahlen byte-identisch). **Guard-Konsistenz:** `pre_reached`/`pre_guard`-
  Records bekommen **keine** Messung (ihr „Hoch" ist nicht interpretierbar → `null`).
  **KEINE Score-/Ranking-/Filter-Wirkung** (Registry-Vorbehalt); **Auswertung
  gemeinsam mit der n ≥ 100-Population**, dann als eigene Dimension „stimmt auch das
  Nachspiel?".

Diese Felder sind reine Anzeige-/Mess-Daten; die Auswertungs-Sperre (kein Aggregat
vor n ≥ 100) gilt unverändert.

## Änderungs-Log der Population

- **23.07.2026 — Universum erweitert von 99 auf 361 Ticker** (US ~50 → 239
  S&P-500-Titel; DE ~49 → 122 DAX/MDAX/SDAX). Statische Listen, kein Screener.
  **Wirkung auf die Validierung:** die Population (Kandidaten-Grundgesamtheit)
  wächst — die **Zählweise** ändert sich NICHT. Episoden-Definition,
  `appearance_count` (Episoden, nicht Tage) und die n ≥ 100-Sperre bleiben
  unverändert. Ab jetzt gesammelte Episoden entstammen dem größeren Universum;
  das ist transparent zu halten, wenn später ausgewertet wird (der Score-Test
  misst weiterhin den Score, nicht die Universums-Auswahl).
- **23.07.2026 — PRU-Guard: „Kurs schon bei Anlage über der Zone" von der
  Trefferquote ausgeschlossen.** Befund (Read-only-Diagnose 23.07.): PRU (Lauf
  2026-07-23) stand mit Kurs 117,4 **über** Zielzone 112,4–116,2 (Ende-W4), rankte
  aber mit Score 84 auf Platz 3 — und die Reifung zählte solche Fälle als
  `target_hit` **an Tag 1** (das Ziel war bei Anlage schon erreicht). Empirisch
  betroffen im Bestand: **MET, D, PRU** (`entry_close ≥ Zonen-Low`, `target_hit=1`
  nach 1 Bar). **Maßnahme (forward-only, nichts gelöscht):** (1) Guard in
  `mature_record` — `target_hit`/`ext_hit` nur, wenn `entry_close < Zonen-Low`
  (sonst gesperrt + `pre_reached_*`); (2) die 3 Alt-Records mit
  `pre_guard_contaminated: true` **ausgewiesen** (bleiben im Datenbestand,
  reifen weiter, zählen aber nicht in Trefferquote/AUC); (3) n ≥ 100 zählt ab
  jetzt **auswertbare** Records (`eval_counts`). **Bewusst NICHT geändert:** Score,
  Ranking, Filterung der Kandidaten. Ein **Filter** (verbrauchte Setups gar nicht
  erst ranken, Skip-Grund `target_exceeded`) ist eine **separate, spätere Produkt-
  Entscheidung** (offen), kein Teil dieses Registry-Eintrags. Score-Malus verworfen.
- **23.07.2026 — Filter `target_exceeded` aktiv (Populations-Änderung).** Easys
  Produktentscheidung auf Basis der PRU-Diagnose: ein Setup, dessen Lauf-
  Schlusskurs die Zielzone bereits erreicht hat (**`close ≥ target_zone.low`** =
  „Zielzone erreicht" = nicht mehr handelbar), wird **VOR dem Ranking** aus den
  **Markt-Top-5** verworfen (Skip-Grund `target_exceeded`, eigener Diag-Zähler);
  Rang 6+ rückt nach. **Wirkung auf die Population:** ab jetzt entstehen forward-
  Episoden **nur noch für handelbare** (nicht-verbrauchte) Top-5 — die Grundgesamt-
  heit verengt sich bewusst auf einsteigbare Setups. Die **Watchlist** ist
  ausgenommen (zeigt alles, Badge markiert den Zustand) und war ohnehin nie Teil
  der Population. **Verteidigung in der Tiefe:** der Filter verhindert die Neuanlage
  über Zone, der **#28-Guard bleibt** als zweites Netz (schützt die Messung, falls
  doch je eine Episode über Zone durchkommt — `pre_reached_*`/Ausschluss).
  Schwelle **identisch** zur Guard-/Entry-Regel (`target_zone.low`). Score/Ranking-
  Formel **unverändert**; nur die Kandidaten-Grundgesamtheit ändert sich (transparent
  zu halten, wenn ausgewertet wird — der Score-Test misst weiter den Score).
- **24.07.2026 — W5→A-Nachprüfung (Lit-Check b) als Mess-Feld ergänzt.** Für gereifte
  **Ende-W4-Treffer** wird ab jetzt mitprotokolliert, ob nach dem Episoden-Hoch die
  theorie-gemäße Korrektur A einsetzt (`a_correction_observed`/`a_retrace_pct`/
  `a_observe_until`, s. Feld-Beschreibung oben; benannte Konstanten
  `A_OBSERVE_DAYS = 10`, `A_RETRACE_MIN = 0.382` in `scripts/forward_collection.py`).
  **Reines Mess-Feld, angehängtes Beobachtungsfenster** — die bestehende Reifung
  bleibt **byte-identisch** (separater Durchgang), `pre_reached`/`pre_guard`-Records
  werden **nicht** gemessen. **Bewusst NICHT geändert:** Score, Ranking, Filterung,
  `report.json`-Markt-Payload, Erfolgs-Definition. **Auswertung erst gemeinsam mit
  der n ≥ 100-Population** (dann als eigene Dimension). Revertierbar (additive Felder).
- **25.07.2026 — Universum-Hygiene: 8 Symbole entfernt** (US 239 → 236, DE 122 → 117;
  Gesamt 361 → 353). Grundlage: `market.diag.dead_tickers` aus dem committeten
  `report.json` (Lauf 2026-07-25T13:35Z), alle Grund `empty_data` (yfinance liefert
  keine Kursreihe). Entfernt aus `config.py`-Listen **und** `data/ticker_meta.json`:
  **US (3):** `MMC`, `FI`, `HES`; **DE (5):** `1COV.DE`, `CTS.DE`, `UN01.DE`,
  `SHA.DE`, `COP.DE`. **Keine Ersatz-Ticker erfunden** — das Universum schrumpft
  minimal (ehrlicher als geratene Ersetzungen). Deckt sich exakt mit den
  `empty_data`-Zählern (DE 5 / US 3); gesunde Namensvettern **erhalten** (`COP`≠`COP.DE`,
  `FI`≠`FIS`, `NEM`/`NEM.DE`). **Wirkung auf die Validierung:** die Population
  schrumpft um tote Symbole, die ohnehin nie Kandidaten wurden — **Zählweise, Score,
  Ranking, Filter unverändert**. Erwartung Folge-Lauf: `empty_data → 0` je Markt.
  Revert = die 8 Symbole in `config.py` + `ticker_meta.json` wieder eintragen.
- **25.07.2026 — Messfelder v1 (Lit-Check P2): drei literaturgestützte MESS-Felder
  point-in-time eingefroren.** REINE MESSUNG — **Score, Ranking, Filter, Population
  und die bestehende Reifung bleiben byte-identisch** (belegt: Report-Diff nur
  additive `vol_*`-Keys, gleiche Kandidaten/Reihenfolge/Scores; Reifungs-Test grün).
  Volumen steckt im **selben** yfinance-Download (kein Extra-Call), additiv aus
  `parse_download_df` als `FetchOutcome.volumes`. **STEHENDE REGEL (nicht
  verhandelbar):** eine Definition wird **nie umdefiniert** — eine Änderung erzeugt
  neue, datierte Felder (`…_v2`), damit die n≥100-Auswertung stabile Zeitreihen hat.
  Definitionen v1 (Konstanten in `scripts/forward_collection.py`):
  - **(A) Volumen-Profil** (bei Anlage, `build_candidate`): `vol_profile` = Ø-Tages­
    volumen je Welle über das Pivot-Segment **inklusive** beider Pivot-Bars
    (`end_of_w2`: W1,W2 · `end_of_w4`: W1–W4). Abgeleitet: `vol_ratio_w3_w1`,
    `vol_ratio_w4_w3` (end_of_w4) bzw. `vol_ratio_w2_w1` (end_of_w2). Division-
    Guards: fehlendes/0-Volumen → betroffenes Feld `null`. **Guideline:** Volumen
    trägt in W1/3/5, **W3 am höchsten** — `vol_ratio_w3_w1 < 1` ist der
    Zählfehler-Verdacht (einziges sichtbares Element: dezenter Chip „W3-Volumen
    schwach", kein Score-Einfluss).
  - **(B) Alternation** (bei Anlage, **nur `end_of_w4`**; `end_of_w2` → alle `null`):
    Rohwerte `w2_retrace_pct` (von W1), `w4_retrace_pct` (von W3), `w2_bars`,
    `w4_bars` aus den eingefrorenen Pivots. Flag `alternation_observed` =
    `|w2_retrace − w4_retrace| ≥ ALTERNATION_MIN_DIFF_PP (20 pp)` **ODER**
    Dauer-Verhältnis `max/min ≥ ALTERNATION_DURATION_RATIO (2×)`. Die **Rohwerte**
    machen die Auswertung definitions-unabhängig (das Flag ist nur eine mögliche
    Operationalisierung).
  - **(C) W5-Momentum-Divergenz** (bei **Reifung**, **nur `end_of_w4` + `target_hit`**,
    nicht ausgeschlossen): Momentum-Proxy = `MOMENTUM_ROC_BARS`-Tage-Rate-of-Change
    der Schlusskurse (reines Python, keine Dependency). `w5_momentum_divergence` =
    Episoden-Hoch **> W3-Hoch** **und** ROC am Episoden-Hoch **<** ROC am W3-Hoch
    (W3-Hoch per **Datum** aus den Pivots gesucht — 2-J-Fenster wandert). Roh-
    Momentum `w5_mom_w3`/`w5_mom_high` mit eingefroren. Nicht bestimmbar (zu wenig
    Bars / `pre_reached` / kein P3) → `null`. **Angehängter** Schritt wie die
    W5→A-Nachprüfung — die Reifung (Schritt 2) bleibt byte-identisch.
  Alt-Records unberührt (Felder fehlen = `null`, forward-only, **kein Backfill**).
  Revert = die additiven Felder + `volumes`-Pfad + der eine Frontend-Chip raus.
- **25.07.2026 — Ambiguität v1 (Lit-Check P3): Ambiguitäts-Ausweis.** Fach-Konsens
  ist Multi-Count (fast immer > eine valide Zählung); der Haupt-Kritikpunkt an
  Elliott ist Subjektivität — dieser Ausweis macht sie **sichtbar UND messbar**.
  **`ambiguity v1` misst Mehrdeutigkeit INNERHALB des heutigen Zähl-Vokabulars
  (2 Fenster: Ende-W4/Ende-W2), nicht den vollen Elliott-Interpretationsraum.
  Erweitert sich das Vokabular später (z. B. ABC-Erkennung aus P4), entsteht ein
  NEUES datiertes Feld (`ambiguity v2`) — v1 wird nie umdefiniert.** REINE ANZEIGE/
  MESSUNG: **Score, Ranking, Filter, `target_exceeded`, Reifung byte-identisch**
  (belegt: Report-Diff rekursiv nur additive `valid_count_total`/`alt_count`-Keys,
  gleiche Top-5/Scores/Reihenfolge; `SCHEMA_VERSION` = 1). **Befund/Zuschnitt:**
  `classify_setup` (`scripts/elliott_pipeline.py`) ist **first-fit** über genau diese
  zwei festen End-Fenster; der Ausweis **zählt beide** (statt nur den ersten) — kein
  neuer Suchraum, keine Enumeration über variable Fenster (die wäre mit den zwei
  fixen Validatoren nicht sauber abgrenzbar → bewusst NICHT gebaut). Definitionen v1:
  - **`valid_count_total`** (int, 1..2): Anzahl regelkonformer **LONG**-Counts unter
    {Ende-W4 auf den letzten 5 Pivots, Ende-W2 auf den letzten 3}. Short-Counts
    zählen **nicht** mit (Long-only, konsistent zum Board). Auf jeder erzeugten
    Zählung (Markt-Kandidat + Watchlist + alle Zeitebenen `timeframes`/`higher_degree`).
  - **`alt_count`** (nur wenn `total ≥ 2`, sonst `null`): kompakte **zweitbeste** —
    `{count_label, invalidation_price, target_zone, score_heuristic}`, geordnet nach
    **exakt derselben** `score_setup`-Formel (kein neues Ranking-Kriterium). Die
    Primär-Zählung (`counts[0]`) ist byte-identisch zu `classify_setup`.
  - **`ambiguity_n`** (Sammlung, bei **Anlage** eingefroren = `valid_count_total`):
    Auswertungs-Dimension für n≥100 — treffen **eindeutige** Zählungen (N=1) öfter
    als **mehrdeutige** (N=2)? Alt-Records `null`, forward-only, kein Backfill.
  **UI (dezent):** am Count-Label „Zählung 1 von N" **nur bei N ≥ 2** (Maximum
  **„1 von 2"**); darunter aufklappbar die Alternative (Label · Inval · Ziel · Score
  gedämpft). N = 1 zeigt nichts (Eindeutigkeit ist der Normal-Idealfall). Laufzeit-
  Impact vernachlässigbar (1 zusätzlicher fixer 5-/3-Punkt-Check je Zählung, O(1);
  synthetic-Vollreport 353 Ticker ≈ 64 ms). Revert = additive Felder + `_eval_*`/
  `enumerate_long_counts`/`ambiguity_fields` + Frontend-Block raus; `classify_setup`
  bleibt (die Helfer-Auslagerung ist verhaltensgleich).
- **25.07.2026 — Struktur-Vokabular v2 + ambiguity v2 (Lit-Check P4a): ABC-Korrektur-
  Erkennung.** Das Zähl-Vokabular wird um einfache **Zigzag-Korrekturen (A-B-C)**
  erweitert — AUSSCHLIESSLICH für (1) den Watchlist-Struktur-Befund, (2) `ambiguity
  v2` und (3) die W5→A-Strukturmessung. **HARTE SCOPE-GRENZE (Populations-Schutz):
  KEIN neuer Markt-Setup-Typ — Top-5, Score, Ranking, Filter, Episoden-Anlage
  byte-identisch** (belegt: rekursiver Report-Diff nur additive
  `valid_count_total_v2`/`alt_count_v2`-Keys; v1-Felder byte-identisch). Ein
  „Ende-ABC = Long-Einstieg" wäre eine SPÄTERE, datierte Produktentscheidung.
  Definitionen v2 (`_detect_correction`/`_corr_from` in `scripts/elliott_pipeline.py`,
  Konstanten `_ABC_IMPULSE_PIVOTS=6`, `_ABC_MAX_CORR_PIVOTS=3`):
  - **ABC-Erkennung** (nur auf BESTÄTIGTEN ZigZag-Pivots — die Pivot-Bestätigung IST
    der Signifikanzfilter, der Rest strikte Preis-Ungleichungen): nach einem per
    `validate_impulse` **validen 5er-Impuls** (6 Pivots) gilt, richtungs-normalisiert:
    **A** gegen die Impulsrichtung (`d·A < d·P5`), **B** retraced A ohne den
    Impuls-Endpunkt zu überschreiten (`d·A < d·B < d·P5`), **C** jenseits des A-Endes
    (`d·C < d·A`). **Longest-first** (A-B-C vor A-B vor A) → deterministisch.
  - **Neue `structure_state`-Kategorien** (Watchlist): `correction_running` (A oder
    A-B bestätigt; Marke = Invalidierung der Korrektur-Lesart: bei A das
    **W5-Extrem** — darüber ist die Korrektur-Lesart hinfällig —, bei A-B das
    **B-Hoch/B-Tief** — darüber/darunter wäre B kein Korrektur-Hoch mehr) und
    `correction_complete` (A-B-C komplett; Marke = **C-Tief/C-Hoch** — jenseits
    läuft die Korrektur weiter, „neuer Impuls möglich" ist Ehrlichkeits-Sprache,
    KEIN Setup-Versprechen). **Präzedenz:** eine bestätigte Korrektur-Lesart
    beschreibt die Lage vollständiger als das erneute Impuls-Lesen der letzten
    6/5/3 Pivots → sie **gewinnt** gegen die bestehenden 5 Kategorien; greift NUR
    bei ≥7 Pivots mit validem Impuls + erfüllten Ungleichungen, sonst unverändert.
  - **`valid_count_total_v2`/`alt_count_v2`** (Kandidat + alle Zeitebenen):
    Lesarten im erweiterten Vokabular = valide Impuls-Fenster (wie v1) **+ 1**,
    falls eine Korrektur-Lesart bestätigt ist. Primär bleibt die Impuls-Zählung;
    `alt_count_v2` bevorzugt die zweitbeste Impuls-Lesart (nach `score_setup`),
    sonst die Korrektur-Lesart (`kind`='correction', ohne Zielzone/Score). Die
    **Anzeige** („Zählung 1 von N") nutzt ab jetzt v2 (fail-soft-Fallback v1).
  - **`ambiguity_n_v2`** (Sammlung, bei Anlage): ZUSÄTZLICH eingefroren; **`ambiguity_n`
    (v1) wird UNVERÄNDERT weiter befüllt** (Vergleichbarkeit der Alt-Daten).
  - **W5→A strukturell** (`observe_w5_structure`, bei Reifung, nur end_of_w4 +
    target_hit): `a_structure_observed` = True, sobald nach dem Episoden-Hoch
    mindestens **ein bestätigter ZigZag-Gegen-Pivot** vorliegt (dieselbe Engine wie
    der Count); False erst nach voll beobachtetem `A_OBSERVE_DAYS`-Fenster ohne
    Gegen-Pivot; sonst null. `c_target_pct` = Tiefe des tiefsten bestätigten
    Korrektur-Pivots in % der W5-Strecke (P4→Hoch). **Angehängter Schritt** —
    Reifung + bestehende W5→A-Felder byte-identisch.
  Alt-Records: Felder fehlen = null, forward-only, kein Backfill. **v1-Felder werden
  nie umdefiniert.** Revert = `_detect_correction`/`_corr_from` + Präzedenz-Zweig +
  v2-Felder + `observe_w5_structure` + Frontend (2 CSS-States, v2-Badge-Switch,
  Methodik-Absatz) raus.
- **26.07.2026 — Agent-Kommentar v1 (KI-Entscheidung Easy): nächtlicher LLM-Kommentar
  je Markt-Top-5-Karte.** REINE KOMMENTAR-EBENE — **kein Score-/Ranking-/Filter-
  Effekt** (belegt: der Schritt läuft in `main()` NACH `build_report`, also nach
  Sortierung, Top-N-Schnitt und allen Filtern, und schreibt ausschließlich das
  additive Feld `agent_comment`; Test `test_ranking_and_scores_byte_identical`).
  Adaption der Squeeze-KI unter Elliott-Disziplin. **Bewusst NICHT übernommen:**
  Agent-Boost ins Ranking (Squeeze-Re-Test: kein Edge), KI-Score, Stunden-Ticks.
  **NEU gegenüber Squeeze:** das Urteil wird **messbar eingefroren**.
  - **Umfang:** nur die FINALEN Markt-Top-5 (~10 Aufrufe/Lauf), **Watchlist
    ausgenommen**. Ein Aufruf je Kandidat.
  - **Konstanten** (`scripts/agent_comment.py`): `AGENT_MODEL =
    "claude-haiku-4-5-20251001"`, `AGENT_TEMPERATURE = 0.0`, `AGENT_MAX_TOKENS = 500`,
    `AGENT_TIMEOUT_S = 30`, `AGENT_PARSE_RETRIES = 1`, `ANTHROPIC_VERSION = "2023-06-01"`.
  - **Input:** ausschließlich eigene Pipeline-Felder des Kandidaten (`count_label`,
    Zonen, Invalidierung, Score, `valid_count_total_v2` + Alternative, `vol_ratio_*`,
    Alternation-Rohwerte, `confluence`, `appearance_count`, `change_pct`) — **keine
    externen Fetches in v1**, keine Nachrichten/Fundamentaldaten.
  - **Output** (strukturiert erzwungen): `{lesart, gegenargument, concern_level}` mit
    `concern_level ∈ {none, low, high}`; Parse-Fehler → 1 Retry → sonst `null`.
  - **Inhalts-Netz (Guardian-Nit, 26.07.):** der Prompt verbietet Wahrscheinlichkeits-/
    Empfehlungs-Sprache, ein LLM ist aber nicht bindbar — deshalb prüft `_parse_reply`
    den Freitext zusätzlich gegen `BANNED_PHRASES` (`wahrscheinlich`, `probability`,
    `confidence`, `trefferquote`, `kaufempfehlung`, `verkaufsempfehlung`,
    `anlageberatung`; dieselben Wörter wie das Report-Sicherheitsnetz). Treffer wird
    wie ein Parse-Fehler behandelt (Retry → sonst `null`) — verbotene Sprache kann
    also **nie** in `report.json` oder die UI gelangen (Test auf Report-Ebene).
    Gespeichert als `agent_comment = {lesart, gegenargument, concern_level, model,
    generated_at}` oder `null`.
  - **Fail-soft total:** fehlendes `ANTHROPIC_API_KEY` → no-op (Feld gar nicht
    gesetzt) + Log-Zeile; jeder API-/Parse-Fehler → `null`, der Lauf läuft weiter.
    Der Key wird **nie** geloggt (Test `test_key_never_logged`). Kosten-Log je Lauf
    (Tokens in/out).
  - **Messung:** bei Episoden-ANLAGE werden `agent_concern_level` und `agent_model`
    **point-in-time eingefroren**. Begründung: **LLM-Output ist nicht
    deterministisch** — `temperature 0` mildert das, garantiert es nicht; deshalb
    muss der Wert ZUM ANLAGE-ZEITPUNKT verortbar bleiben. Alt-Records `null`,
    forward-only, kein Backfill. **Auswertungs-Frage (n≥100):** trifft
    `concern_level = "high"` seltener als `none`/`low`?
  - **Der Prompt ist Teil dieser datierten Definition** (Änderung ⇒ neue Version,
    v1 wird nie umdefiniert). System-Prompt wörtlich:

    > Du bist ein nüchterner Elliott-Wellen-Analyst und kommentierst eine bereits
    > fertig berechnete Zählung. Du bewertest NICHT neu und vergibst KEINE Punkte —
    > du erklärst und widersprichst. Sprich Klartext auf Deutsch, ohne Werbe- oder
    > Empfehlungssprache, ohne Wahrscheinlichkeits- oder Trefferquoten-Behauptungen,
    > ohne Kauf-/Verkaufsempfehlung. Nutze AUSSCHLIESSLICH die gelieferten Zahlen;
    > erfinde keine Kurse, Nachrichten oder Fundamentaldaten. Antworte NUR mit einem
    > JSON-Objekt, ohne Markdown-Codefence, mit exakt den Schlüsseln: lesart (2-3
    > Sätze: was diese Zählung im Klartext behauptet), gegenargument (1-2 Sätze: der
    > stärkste Einwand, der sich AUS DEN DATEN ergibt — z. B. Mehrdeutigkeit,
    > schwaches W3-Volumen, weite Invalidierung, fehlende Alternation),
    > concern_level (genau einer der Werte "none", "low", "high" — wie stark die
    > Daten der Zählung widersprechen).

    User-Nachricht: `Kommentiere diese Elliott-Zählung. Alle Angaben stammen aus
    unserer eigenen Pipeline (heuristisch, unvalidiert):\n\n{facts-als-JSON}`.
  - **Anzeige:** dezente Karten-Sektion „KI-Kommentar" (Lesart + Gegenargument,
    grauer „heuristisch"-Badge, Modellname klein). `concern_level` bewusst als
    **neutraler Text**, NICHT als Ampel-Farbe (das wäre Score-Optik). Fehlt das
    Feld → Sektion fehlt.
  Revert = `scripts/agent_comment.py` + der `try`-Block in `main()` + die 2
  Freeze-Felder in `_new_record` + `agentBlock`/CSS + das `env:`-Secret raus.

- **27.07.2026 — Health-Check Stufe 2 (Plausibilitäts-Regeln mit Push).**
  Keine Populations-, Score- oder Auswertungs-Änderung — dieser Eintrag steht
  hier ausschließlich der Nachvollziehbarkeit halber. Stufe 1 (`notify.py`)
  meldet **Absturz** und **Ausfall**; Stufe 2 (`scripts/health_check.py`)
  schließt die verbleibende Lücke: **ein Lauf kann technisch erfolgreich sein
  und trotzdem Unsinn liefern.**
  **Anlass:** Lehre aus dem Schwester-Repo (easywebb911/Aktien-Update, PR #485,
  27.07.) — dort erzeugte ein Fetch-Pfad **NaN statt None**; NaN passierte alle
  `is not None`-Guards und jeden Vergleich (`nan <= 0` ist False), der
  Provider-Check verbuchte „Erfolg", der Fehler lief zwei Tage still weiter und
  ließ am Ende einen Trigger falsch feuern. Elliott rechnet ebenfalls Ratios aus
  Kursreihen — dieselbe Klasse ist strukturell möglich, mit **anderem
  Schadensbild**: `json.dump` schreibt `float('nan')` als literales `NaN`, das
  ist **kein gültiges JSON**; Python liest es klaglos, `JSON.parse` im Browser
  **wirft** → die PWA lädt gar nicht mehr (empirisch geprüft, nicht angenommen).
  **Sechs Regeln** am Lauf-Ende: (1) **Nicht-finit** — rekursiv über den
  fertigen Report **und** die Sammlung, geprüft mit `math.isfinite` (nicht mit
  `is not None`) und **vor** beiden Serialisierungen → `crit`; (2)
  **Vollständigkeit** — 0 Top-Einträge in einem Markt `crit`, weniger als
  `HEALTH_MIN_CANDIDATES` `warn`; (3) **Fetch-Qualität** — Fehlanteil über
  `HEALTH_MAX_FETCH_ERROR_PCT`, tote Ticker um mehr als `HEALTH_MAX_DEAD_DELTA`
  gegenüber dem Vorlauf gestiegen → `warn`; (4) **Sammlung** — Top-5 vorhanden,
  aber die Forward-Sammlung weder gewachsen noch verlängert → `warn` (fängt
  Persistenz-Regressionen wie #21 wieder ein); (5) **Agent** — weniger als
  `HEALTH_AGENT_MIN_OK` von 10 Karten mit Kommentar trotz gesetztem Secret →
  `warn` (ohne Secret: kein Befund); (6) **Push-Disziplin** — alle Befunde
  gebündelt in **einen** ntfy-Push, nur auf der **Flanke** (neu oder
  verschlechtert), `warn` frühestens nach `HEALTH_WARN_REPEAT_RUNS` Läufen
  erneut, Marker in `data/health_state.json`, Wochenend-/Feiertags-Gate.
  **Transparenz:** additiver Block `report["health"]`, sichtbar in der
  Lauf-Status-Ansicht — der Zustand ist auch **ohne** gesetztes `NTFY_TOPIC`
  nachlesbar.
  **SCHWELLEN SIND BETRIEBS-PARAMETER, KEINE AUSWERTUNGS-DEFINITIONEN.** Sie
  steuern, wann sich die Selbstüberwachung **meldet** — sie definieren nichts,
  was gemessen oder ausgewertet wird (kein Score, kein Erfolgsmaß, keine
  Populations-Regel). Sie dürfen deshalb **ohne neue Registry-Version** justiert
  werden; hier stehen sie nur, damit der damalige Melde-Stand verortbar bleibt:
  `HEALTH_MIN_CANDIDATES = 3`, `HEALTH_MAX_FETCH_ERROR_PCT = 10.0`,
  `HEALTH_MAX_DEAD_DELTA = 3`, `HEALTH_AGENT_MIN_OK = 5`,
  `HEALTH_WARN_REPEAT_RUNS = 3` (alle in `config.py`).
  **Harte Grenzen:** der Health-Check **ändert nie Daten**, **bricht den Lauf
  nie ab** (der Report wird geschrieben, der Befund gemeldet) und berührt
  **Score/Ranking/Filter/Reifung nicht** (bewiesen: der Report ist mit und ohne
  Health-Check identisch bis auf den additiven `health`-Schlüssel).
  Revert = `scripts/health_check.py` + die drei `try`-Blöcke in `main()` + der
  `HEALTH_*`-Block in `config.py` + `.health-box`-CSS/Renderer + die zwei
  `daily.yml`-Zeilen raus.

- **27.07.2026 — Nicht-finit-Härtung: Bars mit nicht-finiten Werten werden VOR
  der Zählung verworfen.** Ursachen-Fix zum Health-Check (#51); dieser Eintrag
  ist datiert, weil er die **Zähl-Definition berührt** — v1-Felder werden
  dadurch **nicht umdefiniert**.
  **Regel ab heute:** Eine Kurszeile ohne endlichen Schlusskurs (`NaN`/`±Inf`)
  ist **kein Bar**. Sie wird direkt beim Parsen verworfen — **bevor** Pivots,
  Zählungen, Zielzonen, Score oder Ratios entstehen — und je Ticker gezählt
  (`market.diag.dropped_bars`, sichtbar im Lauf-Status). Eine Zeile mit
  gültigem Kurs, aber unbrauchbarem **Volumen**, bleibt erhalten; nur ihr
  Volumen wird `null` (`invalid_volume_bars`). Begründung: das Volumen ist ein
  rein additives Messfeld ohne Score-Wirkung — die Zählung darf nicht von der
  Volumen-Verfügbarkeit abhängen.
  **Was vorher galt (und was daran still falsch war):** `df["Close"].dropna()`
  entfernte NaN-Zeilen, aber die Datumsliste wurde nur **vorne** abgeschnitten.
  Saß die Lücke in der **Mitte**, bekam jeder Kurs danach das Datum seines
  Vorgängers — das verschob Pivot-Daten, `chart_points`, die Sparkline-Achsen
  und die **point-in-time eingefrorenen** Pivots in der Sammlung. Zusätzlich
  entfernte `dropna` **kein ±Inf**, und die Volumen stammten aus dem
  **ungefilterten** Frame (zweiter Versatz). Alles drei lief ohne Fehlermeldung.
  **Reifung (`mature_record`):** ein nicht endlicher Close ist ab jetzt ein
  **fehlender Bar**, kein „kein Treffer". Vorher verlor er jeden Vergleich
  (`nan <= inval` ist False) und zählte trotzdem als abgelaufener Handelstag —
  er konnte also eine **Invalidierung verschlucken** und die Reifung
  gleichzeitig vorantreiben. Jetzt: solche Bars werden übersprungen und in
  `skipped_bars` ausgewiesen; gereift wird über **10 gültige** Bars (der
  Fehlbar verzögert um einen Handelstag, er blockiert nicht — ein Record bleibt
  nie still ewig offen). Alt-Records mit nicht endlichem Anlage-Wert werden mit
  `unmeasurable: true` markiert statt weitergerechnet.
  **POPULATIONS-VERGLEICH (Pflicht, belegt):** die Reifung wurde mit ALTEM und
  NEUEM Code über **25 committete Sammlungs-Stände** (23.–27.07.) und
  **341 Reifungs-Läufe** gerechnet und Feld für Feld verglichen —
  `target_hit`, `invalidated`, `ext_hit`, `matured`, `bars_elapsed`,
  `max_gain_10d`, `max_drawdown_10d`, `r_multiple`, `pre_reached_*`:
  **0 Abweichungen.** Ebenso 0 Abweichungen bei Alternation (27 Records mit
  eingefrorenen Pivots) und beim Invalidierungs-Bonus (10 Kandidaten des
  aktuellen Laufs). **Die Population ändert sich durch diese Härtung nicht** —
  die committeten Stände enthalten keinen einzigen nicht-finiten Wert. Die
  Härtung wirkt also ausschließlich in die Zukunft, falls die Kursquelle je
  löchrig liefert.
  **Bewusst NICHT geändert:** Score-Formel, Gewichte, Ranking, Filter,
  Erfolgs-Definition, `SCHEMA_VERSION` (bleibt 1 — alle neuen Felder additiv).
  Revert = `scripts/numeric.py` + die `finite(...)`-Guards + `_extract_bars` +
  der `skipped_bars`/`unmeasurable`-Zweig + die Diag-Felder raus.

- **28.07.2026 — AUSWERTUNG v1: das Auswertungs-Programm (`scripts/evaluate.py`)
  als datierte Definition festgeschrieben.** **BLIND GEBAUT bei 0 gereiften
  Fällen** — genau das ist der Zweck: wer die Auswertung erst schreibt, wenn er
  die Ergebnisse kennt, biegt sie unbewusst zurecht. Das Programm **setzt dieses
  Register um und definiert nichts neu**; wo es etwas operationalisieren musste,
  steht das unten ausdrücklich.
  **Harte Grenzen:** läuft **nie** im Tageslauf (kein Aufruf in
  `.github/workflows/`, kein Import aus `elliott_pipeline`/`notify`/
  `health_check` — per Test abgesichert), sendet **keinen** Push, schreibt
  **nie** in `forward_collection.json` oder `report.json`. Reines Lesen + eine
  Ergebnis-Datei.
  - **Population:** gereift UND nicht per PRU-Guard ausgeschlossen. Das Prädikat
    ist `forward_collection.is_excluded`, die Grösse wird gegen
    `eval_counts(...)[2]` **geprüft** — Abweichung = Abbruch der Auswertung
    (keine still abweichende Grundgesamtheit). Ausgeschlossene werden nach
    Grund getrennt ausgewiesen, nie weggelassen.
  - **Nur eingefrorene Felder** (`FROZEN_FIELDS`): der Ausgang kommt aus dem bei
    der Reifung eingefrorenen `target_hit`, **nie** aus einer neuen Rechnung mit
    heutigen Kursen. Ein Test protokolliert jeden Feldzugriff und schlägt fehl,
    sobald ein Feld ausserhalb der Liste angefasst wird.
  - **Sperre:** unter `EVAL_MIN_N` **auswertbaren** Fällen verweigert das
    Programm das offizielle Ergebnis; es läuft dann nur mit `--vorschau`, und
    jede Ausgabe trägt „VORSCHAU — NICHT GÜLTIG".
  - **Primär-Familie** (vorregistriert, Reihenfolge fest):
    (a) **Trefferquote gegen Zufalls-Benchmark** — je echtem Fall wird im
    **selben Ticker** über den **selben Zeitraum** (frühestes bis spätestes
    `first_seen_date` der Population) ein zufälliger Einstiegstag gezogen und
    mit **denselben relativen** Abständen zu Zielzonen-Unterkante und
    Ungültigkeitsmarke, **demselben Horizont** (`HORIZON_DAYS`) und **derselben
    Treffer-Definition** gerechnet (Gleichstand am selben Tag = Ungültigkeit,
    nie Treffer). `BENCH_DRAWS` Ziehungen ergeben die Null-Verteilung;
    p = (1 + #{Ziehungen ≥ beobachtet}) / (Ziehungen + 1) — die Add-One-Form,
    damit nie p = 0 behauptet wird.
    (b) **Score-Trennschärfe** — AUC (Rang-Form, Gleichstände 0,5) mit
    Perzentil-Bootstrap-Intervall; Kriterium ist die **Untergrenze > 0,5**.
    Beide Tests werden **Holm-korrigiert** über die Familie.
  - **Konstanten (Teil dieser Version):** `EVAL_SEED = 20260728` (fest, im
    Ergebnis dokumentiert), `EVAL_ALPHA = 0.05`, `BENCH_DRAWS = 10000`,
    `BOOTSTRAP_DRAWS = 10000`, `PERM_DRAWS = 10000`, `SECONDARY_MIN_N = 30`.
    `HORIZON_DAYS`/`EVAL_MIN_N` werden aus `forward_collection` gelesen
    (Single Source, keine Kopie).
  - **Sekundär (explorativ, NICHT beweisend):** W2 gegen W4, Konfluenz ja/nein,
    Volumen-Verhältnisse, Alternation, Momentum-Divergenz, Ambiguität v1 und v2,
    Agent-Einwand. Je Gruppe wird die **Fallzahl** ausgewiesen; unter
    `SECONDARY_MIN_N` erscheint **„zu wenige Fälle"** statt einer Quote.
    Bewusst **ohne** p-Werte und Intervalle — diese Dimensionen sind nicht
    vorregistriert, und jede Zahl mit Signifikanz-Anstrich wäre eine Einladung
    zum nachträglichen Erzählen.
  - **Ausgabe zweiteilig:** ein Klartext-Fazit in einfacher Sprache (ein Nein
    steht dort so deutlich wie ein Ja: „Der Ansatz hat den Test nicht
    bestanden") und ein Zahlenanhang (Fallzahlen, Quoten, Intervalle, p-Werte,
    Seed, Datum, verwendete Definitionen).
  - **ZWEI OPERATIONALISIERUNGEN, die dieses Register offen liess** (hier
    festgeschrieben, damit sie nicht später still anders ausfallen):
    1. **Kursbasis des Benchmarks.** Das Register verlangt „gleiche Aktien,
       zufällige Einstiegstage", sagt aber nicht, woher deren Kurse kommen — in
       der eingefrorenen Sammlung stehen sie nicht (dort liegen nur die Bars
       NACH dem echten Einstieg). Umsetzung: eine **separate
       Momentaufnahme-Datei**, erzeugt mit `--kurse-holen` (eigener Modus). Die
       Auswertung selbst geht **nie** ins Netz; fehlt oder lückt die Datei, wird
       der Benchmark als „nicht durchführbar" gemeldet und das Ergebnis kann
       **nicht** „belegt" lauten. Die Prüfsumme der verwendeten Kursbasis steht
       im Ergebnis.
    2. **Holm auf ein Intervall-Kriterium.** Für die AUC nennt das Register
       kein p-Kriterium, sondern eine Intervall-Untergrenze. Umsetzung: für die
       AUC wird zusätzlich ein **Permutations-p-Wert** gebildet (Labels
       gemischt), Holm läuft über beide p-Werte, und das Bootstrap-Intervall
       wird auf **demselben Holm-Niveau** gebildet (bei zwei Tests: 97,5 %).
       „Belegt" verlangt **beides**: Holm-Signifikanz **und** Untergrenze > 0,5.
  - **Selbsttests mit bekannter Antwort** (der eigentliche Beleg, dass das
    Programm taugt): reines Rauschen → **kein** Signal; eingebauter starker
    Zusammenhang → Signal erkannt; Punktzahl ohne Trennschärfe → Untergrenze
    unter 0,5; Grenzfall 99/100 an der Sperre. Ein realer Fund dabei: eine
    selbstgeschriebene binäre Suche in der AUC war falsch herum und lieferte
    still **0,5** — der Selbsttest „starker Zusammenhang" fing es, seither
    `bisect` aus der Standardbibliothek.
  **Spätere Änderungen erzeugen eine NEUE datierte Version (`Auswertung v2`);
  v1 bleibt stehen** — dieselbe stehende Regel wie bei den Messfeldern.
  **Bewusst NICHT geändert:** Score, Ranking, Filter, Reifung, Sammlung,
  `report.json`, `SCHEMA_VERSION`. Revert = `scripts/evaluate.py` +
  `tests/test_evaluate.py` + dieser Eintrag raus.

- **29.07.2026 — KLARSTELLUNG (keine Definitionsänderung): „Auswertung v1"
  verwendet den Setup-Typ der Sammlung wieder, statt ihn nachzubauen.**
  `scripts/evaluate.py` trug eine wortgleiche eigene Fassung von
  `_is_end_of_w4` — ausgerechnet in dem Modul, dessen Kernaussage
  „wiederverwenden statt nachbauen" ist. Sie ist jetzt ein Import aus
  `forward_collection`. **Verhalten unverändert:**
  `tests/test_one_count_source.py` stellt die entfernte Fassung nach und prüft
  über alle Rand- und Normalfälle (Ende-W4, Ende-W2, leere/fehlende Label,
  `wave: None`, Mehrfach-Label), dass beide **dieselbe Gruppe** liefern.
  **„Auswertung v1" bleibt inhaltlich unangetastet** — Population,
  Primär-Familie, Konstanten, Seed und Sekundär-Dimensionen sind identisch;
  dieser Eintrag dokumentiert ausschließlich, dass eine Doppelung im Code
  aufgelöst wurde. Kein neuer Versionsstand, keine v2.
  Im selben Zug, ebenfalls ohne Auswertungs-Wirkung: die Aggregate
  (gesammelt/gereift/auswertbar) stehen ab jetzt als additiver Block
  `report["validation"]` im Report und werden **nicht mehr im Frontend
  nachgerechnet** — eine Quelle (`eval_counts`) statt zweier Sprachen. Der
  PRU-Guard `_recExcluded` bleibt im Frontend, weil er JE FALL gebraucht wird
  (Episoden-Status); ein Test hält seine Feldliste mit `is_excluded`
  deckungsgleich. Score, Ranking, Filter, Reifung, Sammlung und
  `SCHEMA_VERSION` unberührt (belegt: rekursiver Report-Diff ALT/NEU über
  einen vollständigen Lauf → **nur** der `validation`-Block kommt hinzu).
  Revert = `report["validation"]` + der Frontend-Zweig + der Import raus.

- **29.07.2026 — KLARSTELLUNG: Abruf-Robustheit und Ehrlichkeit der Ausgabe.
  KEINE Änderung an „Auswertung v1".** Anlass war ein Trockenlauf des
  Programms an der ECHTEN Sammlung (37 Records, 0 gereift) — read-only,
  bevor es etwas zu sehen gibt. Population, Primär-Familie, Treffer-Definition,
  Konstanten, Seed und die Sekundär-**Dimensionen** sind unverändert; belegt
  durch einen Ergebnis-Vergleich an vollständigen Kunstdaten: `primaer`,
  `holm`, `urteil`, `fazit_klartext`, `reproduzierbarkeit` und `definitionen`
  **identisch** vor und nach der Änderung.
  Drei Punkte, alle außerhalb der Auswertungs-Definition:
  1. **Kursbasis-Abruf (`--kurse-holen`) scheitert jetzt sichtbar.** yfinance
     meldet einen Fehlschlag **nicht** als Ausnahme, sondern als leeren
     DataFrame. Der landete als gültig aussehender Eintrag mit 0 Bars in der
     Datei, das Log meldete „Kursbasis geschrieben (4 Ticker)", der
     Rückgabewert war 0 — der Fehler wäre erst bei der Auswertung aufgefallen.
     Jetzt: leere oder in sich versetzte Antworten kommen **gar nicht erst** in
     die Datei, `ticker_ohne_kurse` benennt die Fehlenden, das Log fasst
     zusammen, und der Modus endet mit Rückgabewert **3**, sobald ein Ticker
     fehlt. Die Auswertung selbst war nie gefährdet (unvollständige Kursbasis
     ⇒ „nicht durchführbar" ⇒ nie „belegt") — sichtbar war der Fehler trotzdem
     nicht.
  2. **Jede beauftragte Sekundär-Dimension erscheint**, auch ohne einen
     einzigen Fall (`hinweis: "keine Fälle"`). Vorher fiel eine leere Dimension
     ersatzlos aus der Ausgabe: im Trockenlauf fehlte `momentum_divergenz`
     komplett, weil das Feld bei allen Records `null` war. Wer die Ausgabe las,
     sah nicht, dass die Dimension geprüft wurde. Die Dimensionsliste steht
     jetzt fest in `SECONDARY_DIMS` (10 Einträge). Die Form je Dimension ist
     dabei von „Gruppen-Dict" auf `{faelle_gesamt, gruppen, hinweis}`
     gewechselt — reine Ausgabe-Form des **explorativen** Anhangs, keine
     Messgröße.
  3. **`ausgeschlossen_gruende` sind NENNUNGEN, keine Fälle.** Ein Record kann
     mehrere Gründe tragen (`pre_reached_target` UND `pre_reached_ext`); im
     Trockenlauf standen 13 Nennungen für 5 Fälle. Der neue Schlüssel
     `ausgeschlossen_gruende_hinweis` sagt das ausdrücklich und nennt die Zahl
     der betroffenen Fälle.
  **BEKANNTE EIGENSCHAFT (offen, nicht geändert):** Die Zufallsziehungen des
  Benchmarks stammen aus **demselben Zeitfenster** wie die echten Fälle und
  **überlappen sich zeitlich** — sowohl untereinander als auch mit den echten
  10-Tage-Horizonten. Ob das den Test **strenger oder milder** macht, ist
  **offen**; es ist hier bewusst nicht geraten. Vor der ersten echten
  Auswertung wird das an **Kunstdaten** geprüft (Null-Verteilung mit und ohne
  Überlappung gegeneinander). Die Konstruktion selbst folgt der
  Registry-Vorgabe „gleiche Aktien, zufällige Einstiegstage, **derselbe
  Zeitraum**" und bleibt bis zu diesem Befund **unverändert** — eine etwaige
  Anpassung wäre eine neue datierte Version, nicht eine stille Korrektur an v1.
  Revert = die drei Punkte in `scripts/evaluate.py` zurücknehmen; kein
  Datenstand wird ungültig.

- **30.07.2026 — BEKANNTE EIGENSCHAFT: der letzte Handelstag kann zwischen den
  Märkten um einen Tag abweichen.** Keine Änderung an „Auswertung v1", keine
  Änderung an Population, Zählweise, Score, Ranking, Filter oder Reifung —
  dies ist eine **Notiz**, jetzt festgehalten und nicht erst zur Auswertung.
  - **Was ist der Fall.** Je Lauf hängt es vom **Abrufzeitpunkt** ab, welchen
    letzten Handelstag die Kursquelle je Markt schon geschlossen liefert. Am
    29.07.2026 endete die US-Reihe auf dem 29.07., die DE-Reihe auf dem
    28.07. — die deutsche Schlusszeile des laufenden Tages war zum
    Abrufzeitpunkt noch nicht endlich (`NaN`) und wurde von der Härtung
    verworfen. Es ist **kein fester Versatz**: ein späterer Lauf am selben Tag
    (18:14 UTC) legte `ADS.DE` mit `first_seen_date = 2026-07-29` an, während
    der Lauf um 03:55 UTC genau diese Zeile verworfen hatte.
  - **Warum es zählt.** Der letzte Schlusskurs (`closes[-1]`) geht ein in den
    **Score** (Bonus über die Distanz zur Invalidierung, bis +15), in den
    **`target_exceeded`-Filter**, in die **Anzeige** und in `entry_close` /
    `first_seen_date` neu angelegter Episoden. **Innerhalb** eines Marktes ist
    das konsistent (alle Ticker desselben Marktes werden am gleichen Stand
    gemessen), **zwischen** den Märkten nicht.
  - **Ursache read-only belegt.** Ein Bündel-Abruf ist **ausgeschlossen**:
    `elliott_pipeline.fetch_yfinance` und `evaluate.fetch_prices` holen beide
    **je Ticker**. Der Unterschied lag allein in der fehlenden
    Endlichkeitsprüfung im Kurs-Abruf der Auswertung — offline reproduziert:
    dieselbe Reihe, Pipeline verwirft eine Zeile und endet einen Tag früher,
    der Abruf behielt das `NaN` und schrieb es als literales `NaN` in die
    Datei (ungültiges JSON, das Python still zurücklas).
  - **Bewusst NICHT geändert:** der **Abrufzeitpunkt** und ein Abschneiden der
    **letzten Zeile**. Beides würde die Population verschieben (welche Ticker
    gefunden werden, welche Episoden entstehen) — genau das soll diese Notiz
    vermeiden. Geändert wurde nur: (a) der Kurs-Abruf der Auswertung verwirft
    nicht-endliche Schlusskurse **mit passendem Datum**, benennt die
    betroffenen Ticker in `ticker_mit_luecken` und endet rot (Rückgabewert 3) —
    Abruf-Robustheit, nicht Auswertungs-Definition; (b) `markets[].last_bar_date`
    steht **additiv** im Report und im Lauf-Status („Kurse vom"), damit der
    Stand ablesbar ist statt aus `price_path` rekonstruiert werden zu müssen.
    Belegt durch rekursiven Report-Diff ALT/NEU über einen vollständigen Lauf:
    **nur** `last_bar_date` kommt hinzu.
  - **Für die Auswertung heißt das:** Der Vergleich echter Fälle gegen den
    Benchmark läuft je Fall auf **derselben** Kursreihe wie die Erfassung; ein
    markt-übergreifender Vergleich einzelner Schlusskurse auf denselben
    Kalendertag ist damit **nicht** zulässig. Sollte sich zeigen, dass der
    Versatz die Messung berührt, ist das eine neue **datierte** Version — nicht
    eine stille Korrektur an v1.
  Revert = `last_bar_date` (Pipeline + Frontend) und die Endlichkeitsprüfung in
  `evaluate.fetch_prices` zurücknehmen; kein Datenstand wird ungültig, diese
  Notiz bleibt gültig.

- **31.07.2026 — BEKANNTE EIGENSCHAFT: der Score-Alarm war vom 23.07. bis zum
  31.07.2026 konstruktiv unerreichbar. Die Stille in diesem Zeitraum ist KEINE
  Aussage über die Lage.** Berührt weder Population noch Score, Ranking, Filter
  oder Reifung — der Alarm ist eine reine Benachrichtigungs-Ebene. Hier
  festgehalten, weil ein Schweigen sonst später als Befund gelesen wird.
  - **Was der Fall war.** Der Score ist die Summe von drei **gedeckelten**
    Komponenten: Setup-Basis + Fibonacci-Nähe (max. 20) + Invalidierungs-Abstand
    (max. 15). Das erreichbare Maximum ist damit typabhängig — `end_of_w4`
    **90,00**, `end_of_w2` **80,00**, `end_of_c` **75,00**. Die Alarm-Schwelle
    war eine feste `90` mit dem Vergleich **strikt größer**. Für `end_of_w4` lag
    sie also **exakt auf** dem Maximum, für die anderen Typen **darüber**: der
    Alarm konnte nie auslösen, für keinen Kandidaten, an keinem Tag.
  - **Empirie.** Über 53 committete Report-Stände (500 Einzel-Scores) lag der
    Höchststand bei **89,84** — 0,16 Punkte unter dem Deckel. Kein einziger Wert
    ≥ 90. Die Cluster liegen jeweils **am** Typ-Deckel (`end_of_w4` max. 89,84
    von 90,00; `end_of_w2` max. 79,55 von 80,00), nicht darunter.
  - **Der Denkfehler war dokumentiert, aber falsch gelesen.** Der Kommentar an
    der Konstante nannte die Empirie korrekt („Höchststand 89.84") und schloss
    daraus „bewusst fast stumm". Richtig war „unmöglich". Empirische Stille und
    konstruktive Unmöglichkeit sehen im Log gleich aus — das ist die eigentliche
    Lehre.
  - **Behoben ab 31.07.2026:** die Schwelle wird zur **Laufzeit** aus denselben
    Konstanten berechnet, je Setup-Typ (`SCORE_ALERT_FRACTION = 0,98` × Typ-
    Maximum → **88,20 / 78,40 / 73,50**), und der Vergleich ist `>=`. Ein Test
    erzwingt für **jeden** Typ „Schwelle < Typ-Maximum"; eine künftige
    Konstanten-Änderung, die den Alarm erneut tötet, wird rot.
  - **Nebenbefund für die Score-Überprüfung (`SCORE_REVIEW_BY`, 07.12.2026):**
    der Invalidierungs-Bonus steht bei **55,4 %** aller Kandidaten am Anschlag,
    bei den Spitzenkandidaten praktisch immer. Zwei der drei Komponenten sind
    dort also konstant — die gesamte Streuung an der Spitze kommt allein aus dem
    Fibonacci-Bonus. Der Score diskriminiert oben deutlich schwächer, als drei
    Komponenten vermuten lassen. Das ist **nicht** mit diesem Eintrag geändert
    worden, nur festgehalten.
  - **Ebenfalls nur festgehalten:** `end_of_c` steht in den Konstanten, wird von
    `classify_setup` aber **nie erzeugt** (first-fit über `end_of_w4` und
    `end_of_w2`). Seine Schwelle ist heute rein theoretisch.
  Revert = die typ-relative Schwelle zurücknehmen und die feste `90`
  wiederherstellen — dann ist der Alarm wieder tot, aber **kein Datenstand wird
  ungültig**: Score, Ranking, Filter, Reifung und alle von der Auswertung
  gelesenen Felder (`FROZEN_FIELDS`) sind unberührt; einziges betroffenes Feld
  ist `score_alert_fired`, die Buchführung des Alarms selbst, und die liest die
  Auswertung nicht. Diese Notiz bleibt in jedem Fall gültig.

- **31.07.2026 — BEKANNTE EIGENSCHAFT: ein Lauf führt ab jetzt den AKTUELLEN
  Zweig-Stand aus, nicht den beim Auslösen eingefrorenen Commit.** Berührt weder
  Population noch Score, Ranking, Filter oder Reifung — der Report wird bei
  jedem Lauf ohnehin vollständig neu erzeugt. Hier festgehalten, weil sich damit
  ändert, WELCHER Code einen Datenstand erzeugt hat.
  - **Anlass.** Lauf `30626433741` (11:16 UTC) schlug fehl: zwei Dispatches
    33 Sekunden auseinander. Die `concurrency`-Warteschlange hat korrekt
    serialisiert (der zweite Job wurde **eine Sekunde nach** dem Ende des ersten
    angelegt), aber `actions/checkout` nimmt ohne `ref` den beim Auslösen
    eingefrorenen `github.sha`. Der wartende Lauf rechnete deshalb auf dem
    **alten** Stand, und sein `git pull --rebase` kollidierte in fünf
    Datendateien mit dem Commit des Laufs davor. **Die Analyse selbst war
    fehlerfrei** — nur der Push scheiterte; die Zahlen kamen vier Minuten später
    vollständig aus einem dritten Lauf.
  - **Was sich ändert.** `actions/checkout` bekommt `ref: ${{ github.ref_name }}`.
    Ein wartender Lauf setzt damit auf dem Stand auf, der beim **Start** gilt —
    auch wenn dazwischen ein Feature-PR gemergt wurde. Das ist gewollt und der
    Kern der Behebung, aber es heißt: **der Commit, der einen Lauf auslöst, muss
    nicht der Commit sein, dessen Code läuft.** Wer später einen Datenstand einem
    Code-Stand zuordnet, liest ihn aus `report.json`/der Sammlung und dem
    Lauf-Log, nicht aus dem auslösenden Commit.
  - **Nicht geändert:** Cron-Zeit (`45 21 * * 1-5`), Warteschlange
    (`daily-elliott`, `cancel-in-progress: false` — ein laufender Cron darf
    **nie** von einem Hand-Tap abgebrochen werden), Pipeline, Score, Sammlung,
    Report-Inhalte, Alarm-Logik. Bewusst **keine** Konflikt-Gewinner-Regel
    (`-X ours`): sie würde still entscheiden, welcher Datenstand überlebt.
  - **Nebenbefund, ebenfalls behoben:** die Push-Wiederholungen waren keine.
    Nach dem ersten Konflikt bleibt der Arbeitsbaum mit unmerged files stehen,
    und Versuche 2 und 3 brachen sofort mit „Pulling is not possible because you
    have unmerged files" ab. Ein `git rebase --abort` vor jedem Versuch macht sie
    wieder zu echten Versuchen.
  - **Und der Alarm sagt jetzt, was kaputt war:** scheiterte NUR der Daten-Push
    bei fehlerfreier Analyse, kommt „Daten-Push-Konflikt — Analyse lief
    fehlerfrei, Daten kommen im nächsten Lauf" mit Priorität `default` und ohne
    Sirene. Ein echter Ausfall (Pipeline oder Validierung rot) bleibt
    unverändert `high` mit Sirene. Ein Alarm, der dreimal ohne Anlass kommt, wird
    beim vierten Mal ignoriert — genau dann fehlt er.
  Revert = `ref:` aus dem Checkout-Schritt entfernen (dann gilt wieder der
  eingefrorene Dispatch-SHA und der Konflikt kann wiederkehren), den
  `rebase --abort` und die Fallunterscheidung im Fehlschlag-Push zurücknehmen;
  **kein Datenstand wird ungültig**, diese Notiz bleibt gültig.

- **2026-08-01 — Episoden-Anschluss zählt KALENDERTAGE, nicht Läufe
  (Präzisierung, keine Umdefinition).** Die stehende Regel „konsekutive
  Top-5-Tage verlängern dieselbe Episode" bleibt unverändert gültig. Präzisiert
  wird, was **Tag** heißt: der Kalendertag, unabhängig davon, wie viele Läufe an
  ihm stattfinden.
  - **Was falsch war.** Der Anschluss hing an `coll["last_run_date"]` — dem
    Datum des letzten **Laufs**. Bei einem Lauf pro Tag ist das dasselbe; bei
    mehreren nicht. Der erste Lauf eines Tages setzte das Datum bereits auf
    heute, und ein Record von gestern fand im zweiten Lauf desselben Tages
    keinen Anschluss mehr: er wurde zu einer **zweiten Episode zerschnitten**,
    obwohl der Ticker an zwei konsekutiven Kalendertagen in den Top 5 stand.
  - **Wie oft real.** Ein Replay über die 44 committeten Sammlungs-Stände seit
    dem 23.07.2026 findet **zehn** zerschnittene Records: HAG.DE (24.07.),
    ADS.DE (25.07., 29.07., 30.07.), MTX.DE (28.07., 31.07.), ANET (28.07.),
    EVK.DE (29.07.), KKR und G1A.DE (31.07.). **Alle zehn an
    Mehrfach-Lauf-Tagen** — keine einzige Abweichung an einem ersten Lauf des
    Tages.
  - **Was sich ändert.** `episode_anchor_dates` liefert zwei Anker: das heutige
    Lauf-Datum **und** das jüngste davorliegende Lauf-Datum mit anderem
    Kalenderdatum (neues Sammlungs-Feld `prev_distinct_run_date`, additiv,
    Schema v1). Eine **Unterbrechung bleibt Unterbrechung**: wer am letzten
    Lauf-Kalendertag nicht in den Top 5 war, bekommt weiterhin eine neue
    Episode. Fr→Mo und Feiertags-Brücken tragen unverändert. Dieselben Anker
    benutzt der N×-Zähler `appearance_count`, der sonst am zweiten Lauf eines
    Tages doppelt gezählt hätte (wirkt nur vorwärts; der Zähler wird bei jedem
    Lauf neu in den Report geschrieben, nie gespeichert).
  - **Einfrier-Invariante.** Eine Verlängerung schreibt ausschließlich
    `last_seen_top5_date`. Der **erste** Lauf eines Tages friert die
    Anlage-Felder ein (`entry_close`, `score_heuristic`, Zonen, Pivots,
    Konfluenz); jeder weitere Lauf desselben Tages lässt sie unberührt.
  - **Wirkung auf den Score-Alarm.** Eine korrekt verlängerte Episode erbt
    `score_alert_fired`. Der Weg zum Doppel-Alarm (Flanke gesetzt → Ticker fehlt
    im Zwischenlauf → neuer Record ohne Flanke → zweiter Push) ist damit zu.
  - **Alt-Records: MARKIERT, NIEMALS GEHEILT** (wie MET/D und der PRU-Guard).
    Die zehn zerschnittenen Records werden nicht zusammengeführt, nicht
    gelöscht, kein bestehendes Feld wird geändert. Sie tragen additiv
    `episode_split_suspect` (`marked_date`, `reason`, `run_date`,
    `would_have_extended`). Der Marker hat **jetzt keine Zählwirkung**:
    `evaluate.py` ist als Auswertung v1 eingefroren und wird nicht angefasst
    (Hash im Test gepinnt). Ob und wie die Auswertung markierte Records
    behandelt, ist eine **spätere, datierte Entscheidung vor der ersten echten
    Auswertung** (n≥100) — nicht diese hier.
  - **Ehrlich zur Beweislage.** Die reale Historie enthält **keinen einzigen
    Ein-Lauf-Tag**: jeder der neun Kalendertage seit dem 23.07. trägt zwei bis
    sieben Lauf-Stände. Der Äquivalenz-Beweis „alte vs. neue Regel an
    Ein-Lauf-Tagen" wäre also leer. Geführt wird er stattdessen über die acht
    **ersten Läufe eines Kalendertags** — das ist dieselbe Lage — mit 197
    Ticker-Vergleichen, alle deckungsgleich. Der strukturelle Grund: vor dem
    ersten Lauf eines Tages kann kein Record `last_seen == run_date` tragen, der
    zusätzliche Anker ist dort wirkungslos.
  - **Migration.** Fehlt `prev_distinct_run_date` (Stände von vor dem 01.08.)
    und lief heute bereits ein Lauf, bleibt nur das heutige Datum als Anker —
    exakt das alte Verhalten, keine Verschlechterung. Ab dem ersten Lauf an
    einem neuen Kalendertag ist das Feld gesetzt.
  Revert = die Anschluss-Regel per PR-Revert zurücknehmen (dann gilt wieder
  `last_run_date` und der Schnitt kann wiederkehren); die Marker entfernt
  `python scripts/mark_episode_splits.py --purge --live` byte-identisch.
  **Kein Datenstand wird ungültig**, keine gemessene Zahl ändert sich, diese
  Notiz bleibt gültig.

- **2026-08-01 — zwei Pushes waren still tot: `notify.py` fand `config` beim
  Skript-Start nicht.** `config.py` liegt im **Repo-Root**, `notify.py` legte
  aber nur `REPO_ROOT/"scripts"` auf `sys.path`. Beim Start ALS SKRIPT
  (`python scripts/notify.py --mode daily`, so ruft `daily.yml` es auf) setzt
  Python `sys.path[0]` auf das **Skript-Verzeichnis**, nicht auf das
  Arbeitsverzeichnis — der Repo-Root stand nirgends auf dem Pfad.
  - **Was ausfiel.** `import config` scheiterte, und weil
    `forward_collection` seinerseits `config` importiert, scheiterte auch der.
    Beide Importe sind in `try/except` gekapselt: es war **still**. Folge (a)
    `_evaluable_count` lieferte dauerhaft 0 → der **Meilenstein-Push bei
    n≥EVAL_MIN_N konnte nie feuern**. Folge (b) `SCORE_REVIEW_BY` fiel auf
    `None` zurück → der **Review-Wecker war ebenfalls tot** (`review_due(None,
    …)` ist immer False). Im Actions-Log vom 31.07. steht wörtlich
    `review_by=None`, obwohl in `config.py` der 07.12.2026 steht.
  - **Warum es niemandem auffiel.** Die Pipeline importiert `notify` als
    **Modul** und legt beide Verzeichnisse selbst auf den Pfad — der
    Score-Alarm war deshalb nie betroffen. Und jede lokale Nachstellung über
    `python -c` hat das Arbeitsverzeichnis auf dem Pfad, dort tritt der Fehler
    nicht auf. Die übrigen Rückfallwerte (`REPORT_PATH`, `CARD_STATUS`,
    `EVAL_MIN_N`) stimmten **zufällig** mit den echten überein; nur die zwei
    Werte ohne passenden Rückfall fielen aus.
  - **Was sich ändert.** `notify.py` legt jetzt **beide** Verzeichnisse auf den
    Pfad, genau wie `elliott_pipeline.py`. Die „nicht verfügbar"-Logzeile nennt
    zusätzlich den **Import-Fehler** — fail-soft bleibt fail-soft, aber eine
    stille Fehlstelle darf nicht noch einmal acht Tage unbemerkt bleiben.
  - **Sicherheits-Prüfung (der Fix erweckt zwei Pushes).** Am Stand vom
    01.08.2026: 50 gesammelt, **0 gereift, 0 auswertbar** bei Schwelle 100 →
    `milestone_reached` bleibt False, der **Einmal-Marker
    `data/validation_milestone_fired.flag` existiert nicht und wird nicht
    angelegt** (an einem echten Skript-Lauf nachgemessen). Der Review-Wecker
    ist erst fällig, wenn `review_by` überschritten **und** Montag ist — der
    07.12. ist selbst ein Montag, aber noch nicht „überschritten"; erster
    wirklicher Auslöser ist **Montag, 14.12.2026**.
  - **Score im Alarm-Push jetzt mit EINER Dezimale.** Ganzzahlig gerundet
    ergaben sich Texte, die dem Alarm widersprachen: ein Score von 88,34 wurde
    zu „88" und stand neben „Schwelle 88.2" scheinbar **unter** seiner eigenen
    Schwelle. Das Fenster 88,20–88,49 ist der Bereich direkt über der
    W4-Schwelle, also der **häufigste** Alarm-Fall. Am 31.07. folgenlos, weil
    QIA.DE bei 88,69 lag. Der Vergleich lief immer auf den **Rohwerten**; es
    war ausschließlich ein Anzeige-Widerspruch, keine Fehlauslösung.
  Revert = PR zurücknehmen. Dann sind beide Pushes wieder tot und der
  Alarm-Text wieder ganzzahlig; **kein Datenstand wird ungültig**, keine
  gemessene Zahl ändert sich, diese Notiz bleibt gültig.

- **2026-08-04 — Kurs-Stand-Wächter: der Report darf nicht still auf veralteten
  Kursen rechnen.** Betriebs-Regel der Selbstüberwachung, **keine**
  Auswertungs-Definition — Score, Filter, Sammlung und Reifung sind unberührt.
  - **Der Anlass.** Am 04.08. standen **beide** Märkte auf dem Kursstand vom
    31.07. Die Montags-Zeile (03.08.) kam von der Quelle **nicht-finit** und
    wurde von der Härtung vom 27.07. zu Recht verworfen — ticker-genau belegt:
    `dropped_bar_dates {'2026-08-03': 116}` (DE) bzw. `{'2026-08-03': 236}` (US),
    `dropped_last_row` = alle, `dropped_mid_row` = 0. Danach rechneten Score,
    Filter **und** Anzeige auf Freitags-Kursen; in beiden Märkten fiel je ein
    Ticker aus den Top 5 (DE: NOEJ.DE → TKA.DE, US: COF → KKR), `target_exceeded`
    verschob sich (DE 16→15, US 37→32), und die Sammlung legte **eine Episode
    an** (KKR, `first_seen 2026-07-31`), die es bei aktuellen Kursen nicht gäbe.
    Der Health-Check meldete dabei **`status: ok`**.
  - **Warum es niemand merkte.** Die vorhandenen Regeln prüfen Kandidatenzahl,
    Fetch-Fehlerquote und tote Ticker — **nicht das Bar-Datum**. Und
    `market_calendar.is_stale` misst den **Report-Zeitstempel**, nicht die
    Kurse: ein taufrischer Lauf auf drei Tage alten Kursen galt als frisch.
  - **Die neue Regel** `health_check.check_bar_freshness` vergleicht je Markt
    `diag.last_bar_date` mit dem **letzten Handelstag bis einschließlich des
    Lauf-Datums**. 1 Handelstag Rückstand → `warn` (der bekannte Ein-Tag-Versatz:
    die Quelle liefert die laufende Tageszeile unfertig und reicht sie nach),
    ab `HEALTH_BAR_LAG_CRIT` = 2 → `crit` (ein ganzer Handelstag fehlt). Sie
    läuft im **normalen** Befund-Pfad: Lauf-Status, Report-Block und der übliche
    gebündelte Befund-Push mit **unverändertem Flanken-Verhalten** — kein neuer
    Push-Kanal, kein täglicher Wiederholungs-Push bei gleichbleibendem Rückstand.
  - **Kalender aus EINER Quelle.** `market_calendar.letzter_handelstag` und
    `handelstage_rueckstand` liegen dort, wo schon das Feiertags-Gate und der
    Staleness-Wächter wohnen. Am Wochenende und an gemeinsamen Voll-Schließtagen
    ist der letzte Handelstag der davorliegende Werktag — ein Freitags-Stand am
    Sonntag ergibt **0** Rückstand und damit **keinen Fehlalarm**.
  - **Fail-soft:** fehlt `last_bar_date` oder der Lauf-Zeitstempel, meldet die
    Regel **nichts**. Ein Wächter, der aus Unwissen Alarm schlägt, färbt alte
    Report-Stände und Fixtures grundlos rot.
  - **Additiv im Report:** `diag.expected_bar_date` und
    `diag.bar_lag_trading_days` je Markt, in `build_report` aus derselben
    Kalender-Funktion gerechnet. Das Frontend liest **die fertige Zahl** und
    zeigt an „Kurse vom" einen dezenten Hinweis in `--ora` („⚠ 2 Handelstage
    zurück"), der von selbst verschwindet. Der Handelskalender existiert damit
    **nicht** ein zweites Mal in JavaScript — zwei Kalender laufen beim nächsten
    Feiertag auseinander.
  - **Rückblick über die Historie** (was die Regel gemeldet hätte, vollständig
    nachgerechnet über alle committeten Report-Stände 29.07.–04.08.): 04.08.
    04:46 DE+US `crit` · 03.08. 22:38 DE `crit` (dort stand DE sogar auf
    Donnerstag 30.07. — die Freitags-Zeile fehlte in der Quelle) · 31.07. 22:40
    DE `warn` und 30.07. 22:45 DE `warn` durch den bekannten Ein-Tag-Versatz ·
    **31.07. 11:16 und 11:22 US `warn`** — zwei Hand-Dispatches am Vormittag,
    siehe die zweite bekannte Grenze unten. Die übrigen Läufe still.
    **BERICHTIGUNG (04.08.2026):** hier stand zuerst „die übrigen Läufe still",
    obwohl die beiden Vormittags-Läufe im eigenen Rückblick sichtbar waren —
    ein Zusammenfassungs-Fehler, vom Guardian gefunden. Die Zeile nennt sie
    jetzt vollständig.
  - **Zweite bekannte Grenze — Läufe vor Handelsschluss.** Die Regel liest vom
    Lauf-Zeitstempel nur das **Datum** und ignoriert die Uhrzeit. Ein Lauf am
    Vormittag erwartet damit eine Bar für **heute**, die es zu diesem Zeitpunkt
    nicht geben kann. Real passiert am 31.07. um 11:16 und 11:22 UTC: die NYSE
    öffnet erst 13:30 UTC, US stand folglich auf dem 30.07., und die Regel
    hätte zweimal `US: Kurse 1 Handelstag zurück` gemeldet — kein Datenfehler,
    sondern eine Erwartung, die zur Uhrzeit nicht passt. Betrifft **nur** Läufe
    vor Handelsschluss, also den Recalculate-Knopf und Hand-Dispatches; der
    geplante Cron um 21:45 UTC liegt nach beiden Schlusszeiten und ist nicht
    betroffen. Anders als beim Einzelmarkt-Feiertag heilt sich das **nicht** von
    selbst, sondern wiederholt sich bei jedem Vormittags-Tap. Das Verhalten ist
    in `tests/test_kursstand_waechter.py` festgenagelt. **Offene Entscheidung:**
    die Erwartung auf den letzten Handelstag umzustellen, dessen Sitzung zur
    Lauf-Zeit bereits **beendet** ist (markt-eigene Schlusszeiten). Das würde
    diesen Fehlalarm restlos beseitigen — und zugleich den Dispatch vom 04.08.
    04:46 von `crit` auf `warn` herabstufen, weil um 04:46 auch die
    04.08.-Bar noch nicht existieren kann. Die geplanten Abend-Läufe blieben
    unverändert bewertet. Bewusst **nicht** in diesem PR entschieden.
  - **Bekannte Grenze — Einzelmarkt-Feiertage.** `FULL_CLOSURE` listet nur die
    **gemeinsamen** Voll-Schließtage. Ostermontag und 1. Mai (nur Xetra),
    Thanksgiving und July 4 (nur NYSE) stehen dort nicht, weil der Report an
    diesen Tagen normal läuft und der offene Markt liefert. Der geschlossene
    Markt hat dann aber keine neue Bar → am Abend eines solchen Tages meldet
    der Wächter für ihn ein `warn`. Inhaltlich richtig („die Kurse sind von
    gestern"), nur nicht handlungsbedürftig; am nächsten Handelstag ist es von
    selbst weg. Rund 6–8 Tage im Jahr je Markt, dank Flanken-Logik je ein
    einzelner Push. Der saubere Weg wäre eine **markt-eigene** Schließtags-
    Liste — das ändert die Bedeutung von „erwartet" je Markt und wäre eine
    eigene, datierte Entscheidung. Bis dahin ist das Verhalten in
    `tests/test_kursstand_waechter.py` festgenagelt, damit es sichtbar bleibt.
  - **Bewusst NICHT Teil dieser Notiz:** der Sammlungs-Schutz („keine neue
    Episode bei veraltetem Stand"). Er berührt die **Population** und braucht
    deshalb eine eigene, datierte Entscheidung **vor** dem Bau. Bis dahin legt
    ein Lauf auf veraltetem Stand weiter Episoden an — sichtbar, aber nicht
    verhindert.
  Revert = PR zurücknehmen. Dann meldet der Health-Check den Rückstand wieder
  nicht und der Hinweis verschwindet; die beiden `diag`-Felder bleiben in
  bereits committeten Reports stehen und werden schlicht nicht gelesen.
  **Kein Datenstand wird ungültig**, keine gemessene Zahl ändert sich, diese
  Notiz bleibt gültig.

- **2026-08-05 — Sammlungs-Schutz bei veraltetem Kurs-Stand (Populations-Regel,
  je Markt).** Ab heute gilt: **Steht ein Markt laut Kurs-Stand-Wächter hinter
  dem letzten erwarteten Handelstag zurück, legt der Lauf für diesen Markt
  KEINE NEUEN Episoden an.** Grund: der Quellen-Aussetzer vom 04.08.2026
  erzeugte einen Record aus veraltetem Stand (KKR, `first_seen 2026-07-31`,
  angelegt vom Lauf am 04.08. um 04:46 UTC). Bestehende Episoden dürfen durch
  einen solchen Lauf **weder künstlich abreißen noch falsch verlängert werden**.
  - **Je Markt, nicht global.** Ist US frisch und DE veraltet, sammelt US
    normal weiter. Die Rückstands-Quelle ist **dieselbe Kalender-Kernfunktion**
    wie beim Wächter vom 04.08. (`market_calendar.handelstage_rueckstand`) —
    es gibt weiterhin nur EINE Definition von „letzter Handelstag".
  - **DIE HARTE INVARIANTE.** Ein Lauf auf veraltetem Markt-Stand darf
    bestehende Episoden dieses Markts nicht beschädigen. Naiv umgesetzt tut er
    genau das: der übersprungene Tag schreibt trotzdem `last_run_date` fort,
    und der nächste saubere Lauf findet die Records von vorgestern nicht mehr
    unter seinen Ankern — er zerschneidet die Episoden, die der Schutz schützen
    soll. Nachgestellt und reproduziert (sauber → stale → sauber ergab **zwei**
    Records statt einem).
  - **Die Lösung: markt-bewusste Anker.** Die Sammlung führt additiv
    `last_fresh_run_date` **je Markt**. `episode_anchor_dates` bekommt den Markt
    und ankert auf dessen letzten **frischen** Lauf. Ein stale Tag existiert für
    diesen Markt damit schlicht nicht; der Anker springt über ihn hinweg, die
    Episode bleibt durchgehend. Für Märkte ohne Rückstand ändert sich **nichts**
    — an frischen Tagen ist `last_fresh_run_date` identisch mit dem bisherigen
    Anker (Äquivalenz-Beweis über die reale Historie im PR). Fehlt das Feld
    (Migration alter Stände) oder ist es unbrauchbar, gilt unverändert die
    #68-Regel; ein unbrauchbares Feld wird beim nächsten Schreiben **neu
    aufgebaut**, sonst wäre der Schutz danach lautlos aus.
  - **Eine Unterbrechung bleibt eine Unterbrechung.** Wer an einem echten
    frischen Handelstag nicht in den Top 5 war, bekommt beim Wiedereintritt
    weiterhin eine neue Episode. Der Schutz bügelt keine echten Lücken weg.
  - **`appearance_count` zieht mit.** Der N×-Zähler benutzt dieselben Anker —
    sonst zählte er an einem stale Tag anders als die Sammlung. Wirkt nur
    vorwärts (der Zähler wird je Lauf neu in den Report geschrieben).
  - **Die REIFUNG läuft bewusst weiter, weil sie idempotent aus der Kursreihe
    neu gerechnet wird.** `mature_record` ist kein Akkumulator: es sucht
    `first_seen_date` in den Kursen, sammelt ab dort die ersten
    `HORIZON_DAYS` **gültigen** Bars und baut `price_path`, `bars_elapsed` und
    die Trefferfelder bei **jedem** Lauf komplett neu auf. Nachgewiesen an der
    Sequenz sauber → stale → nachgeliefert: `bars_elapsed` rührt sich am stale
    Tag nicht (die nicht-finite Zeile wird aussortiert und verbraucht keinen
    Slot), kein Datum steht doppelt im `price_path`, und der Endzustand ist in
    **jedem gemessenen Feld identisch** mit dem ohne den stale Zwischenlauf.
    Ein Gate wäre hier nicht nur unnötig, sondern **schädlich**: es würde genau
    die Idempotenz zerstören, die den Record am Folgetag selbst korrigiert.
  - **`skipped_bars` wird nicht mehr klebrig.** Das Feld wurde bisher nur
    gesetzt (`if skipped:`), aber nie gelöscht — nach der Nachlieferung
    behauptete ein Record dauerhaft einen übersprungenen Bar, den es nicht mehr
    gibt. Ab jetzt: setzen, wenn > 0, sonst **entfernen**. Bewusst so und nicht
    „immer setzen": Letzteres hätte allen **56** Records des Standes vom
    04.08.2026 ein `skipped_bars: 0` angehängt, obwohl **kein einziger**
    das Feld trägt — der Daten-Diff dieses PRs bleibt so leer. Reine Diagnose: das Feld steht nicht in
    `evaluate.FROZEN_FIELDS` und wird vom Frontend nirgends gelesen.
  - **LAUT statt still.** Greift das Gate, steht es im Lauf-Status („Markt X:
    keine neuen Episoden — Kurs-Stand veraltet") und im Lauf-Log. **Kein
    eigener Push** — der Kurs-Stand-Wächter meldet die Lage bereits, ein
    zweiter Alarm für dieselbe Ursache wäre ein Doppel-Alarm.
  - **Alt-Records: MARKIERT, NIEMALS GEHEILT** (wie `episode_split_suspect` und
    der PRU-Guard). Ein Replay über die committeten Sammlungs-Stände findet die
    Records, die auf einem Lauf mit veraltetem Markt-Stand NEU angelegt wurden;
    sie bekommen additiv `stale_market_suspect` (Datum, Lauf-Zeitstempel,
    `last_bar_date`-Beleg, Rückstand). Nichts wird zusammengeführt, gelöscht
    oder in einem bestehenden Feld geändert.
  - **Der Marker hat JETZT keine Zählwirkung.** `evaluate.py` bleibt
    byte-identisch (Hash im Test gepinnt). Wie markierte Records behandelt
    werden, wird **gemeinsam mit `episode_split_suspect`** bei der
    Marker-Entscheidung **vor der ersten echten Auswertung** (n≥100)
    festgelegt — zwei Marker auf derselben Population gehören in eine
    Entscheidung, nicht in zwei.
  - **Überlappung der beiden Marker, ausdrücklich festgehalten:** von den vier
    markierten Records tragen **drei** (ADS.DE, MTX.DE, G1A.DE) zusätzlich
    `episode_split_suspect`. Die Marker-Entscheidung muss beide zusammen
    behandeln — sonst würde ein Record je nach Reihenfolge zweimal oder gar
    nicht ausgeschlossen.
  Revert = PR zurücknehmen (dann gilt wieder der alte Anker und ein Lauf auf
  veraltetem Stand legt wieder Episoden an); die Marker entfernt
  `python scripts/mark_stale_market_records.py --purge --live` byte-identisch.
  **Kein Datenstand wird ungültig**, keine gemessene Zahl ändert sich, diese
  Notiz bleibt gültig.

- **2026-08-05 — Sitzungs-Ende als Erwartungs-Anker: NUR für den Wächter, NICHT
  für das Gate.** Zwei Anker auf EINER Kalenderfunktion — ausdrücklich gewollt,
  damit es später nicht als Inkonsistenz „aufgeräumt" wird.
  - **Der Fehlalarm, der den Anlass gibt:** der Kurs-Stand-Wächter (#71) rechnet
    gegen den letzten Handelstag **bis einschließlich des Lauf-Datums**. Ein Lauf
    am Vormittag erwartet damit eine Bar des laufenden Tages, dessen Sitzung noch
    gar nicht beendet ist. Belegt an den Läufen vom **31.07. 11:16 und 11:22**
    (US, `warn` bei Rückstand 1) — zu jener Uhrzeit hatte die NYSE noch nicht
    einmal geöffnet.
  - **NEUE ERWARTUNG (nur Wächter):** der letzte Handelstag, dessen Börsensitzung
    zur **Lauf-Zeit** bereits **beendet** war — je Markt eigen (NYSE 16:00
    America/New_York, Xetra 17:30 Europe/Berlin). Die Schlusszeiten werden über
    echte Zeitzonen (`zoneinfo`) aufgelöst, **nicht** über feste UTC-Abstände:
    USA und EU stellen die Sommerzeit an verschiedenen Terminen um, in den
    Zwischenwochen wäre jeder feste Abstand falsch.
  - **DAS GATE (#72) BLEIBT AM KALENDERTAG-ANKER.** Begründung, weil sie sonst
    verloren geht: Würde das Gate mitgelockert, wären Tages-Läufe wieder
    sammelfähig. Da #68 den **ERSTEN** Lauf eines Kalendertags einfrieren lässt,
    bestimmte dann ein Mittags-Recalculate den `entry_close` statt des
    Abend-Crons — also **ältere Einfrier-Kurse in der Validierungs-Population**.
    Der Wächter darf großzügiger werden (er warnt), die Sammlung nicht (sie
    misst). **Eine Kalenderfunktion, zwei Erwartungs-Anker:**
    Anzeige/Warnung = Sitzungs-Ende · Sammlung = Kalendertag.
  - **KEINE Karenzzeit.** Dass die Quelle nach Sitzungsende noch keine fertige
    Bar liefert, ist ein QUELLEN-Problem und wird weiter als Rückstand gemeldet.
    Eine Karenz würde den `GRACE_HOURS`-Fehler wiederholen: falscher Anker,
    Warnung gedämpft.
  - **DATIERTE GRENZE — verkürzte Handelstage sind NICHT abgebildet.** NYSE
    schließt am Tag nach Thanksgiving und an Heiligabend um 13:00 ET, Xetra am
    24./31.12. früher. Bewusst nicht modelliert, weil die Abweichung **nur in
    eine Richtung** wirkt: die Erwartung ist an diesen Tagen zwischen dem echten
    und dem angenommenen Schluss **zu nachsichtig** (sie verlangt die Tages-Bar
    ein paar Stunden später als nötig) — sie kann dort **keinen** Fehlalarm
    erzeugen. Der Abend-Cron (21:45 UTC = 16:45 ET / 22:45 MEZ) liegt ohnehin
    nach jedem dieser Schlüsse; betroffen wären allein manuelle Läufe in einem
    Drei-Stunden-Fenster an ~4 Tagen im Jahr. Ein Test hält die Richtung fest.
  - **Wirkung auf die Population: KEINE.** Das Gate liest weiterhin
    `diag.bar_lag_trading_days` (Kalendertag-Anker), und dieses Feld ändert sich
    nicht. Ein Replay über die committete Historie belegt **identische**
    Gate-Entscheidungen vor und nach diesem PR. Kein Record, kein `entry_close`,
    keine gemessene Zahl ändert sich.
  Revert = PR zurücknehmen; dann rechnet der Wächter wieder gegen den
  Kalendertag und die Vormittags-Fehlalarme kehren zurück. **Kein Datenstand
  wird ungültig**, diese Notiz bleibt gültig.

- **07.08.2026 — `in_session_creation`: Records aus laufender Sitzung markiert
  (dritter Marker, KEIN Ausschluss).** Read-only-Diagnose vom 07.08.: **34 von
  69** Records entstanden in Läufen, deren Report-Stempel **innerhalb der
  regulären Sitzung des eigenen Markts** lag. Die Quelle liefert dann bereits
  eine Zeile für den laufenden Tag — eine **noch nicht fertige Bar**. Alles, was
  die Anlage einfriert, ist dort ein Zwischenstand: `entry_close`,
  `score_heuristic`, `confluence`, `vol_*`, `ambiguity_n*`,
  `agent_concern_level`.
  - **DEFINITION (Kriterium K2).** Ein Record trägt `in_session_creation: true`
    genau dann, wenn der Report-Stempel des **anlegenden** Laufs im
    Sitzungsfenster seines Markts liegt **UND** der **Ortszeit**-Kalendertag
    dieses Stempels das **Bar-Datum** des eingefrorenen Kurses ist. Fenster:
    **US 09:30–16:00 America/New_York**, **DE 09:00–17:30 Europe/Berlin**,
    Grenzen exklusiv, DST je Datum über `zoneinfo`. Die Schlusszeiten kommen aus
    `market_calendar.MARKET_SESSIONS` — **eine** Kalender-Quelle, kein Nachbau;
    die Eröffnungszeiten standen nicht im Repo und sind hiermit festgelegt.
    Zweites Feld `in_session_creation_marked_utc` datiert die Markierung.
    **`false` wird nie geschrieben** (Abwesenheit = sauber), der Marker wird
    **nie entfernt und nie geheilt** (MET/D/PRU-Prinzip) und ändert **keine
    Berechnung** — er steht nicht in `evaluate.FROZEN_FIELDS`, und Population,
    `eval_counts` und `build_population` sind mit und ohne ihn identisch (Test).
  - **WARUM DIE ZWEITE BEDINGUNG.** Das reine Uhrzeitfenster markierte **35**
    statt 34. Der Überzählige war `ADS.DE @ 2026-07-25T13:35:26Z` — ein Dispatch
    am **Samstag** 15:35 CEST. Die Uhrzeit passt, aber es gab keine Sitzung, und
    eingefroren wurde die **fertige** Freitags-Bar vom 24.07. Belegt: derselbe
    Kurs 173,60 wie im Freitags-Lauf, Abweichung **±0,0000 %**. Nicht über
    `is_trading_day` gelöst, weil das nur ein Näherungsmaß ist: ein Lauf an
    einem Handelstag T, der wegen des Ein-Tag-Versatzes (Notiz vom 30.07.) noch
    die fertige Bar von T−1 einfriert, wäre damit fälschlich markiert.
  - **BEFUNDLAGE (gemessen, nicht geschätzt).** Alle 34 stammen aus
    `workflow_dispatch`, **kein einziger** aus dem geplanten Lauf — der Cron
    `45 21 * * 1-5` liegt außerhalb beider Sitzungsfenster. Von den 34 sind
    **16 belegbar** (`data/in_session_evidence.json`): Median der Abweichung
    zwischen eingefrorenem `entry_close` und echtem Schlusskurs **0,36 %**,
    Maximum **1,58 %** (BAYN.DE), 9 über 0,25 %, 3 über 1 %, **kein
    Vorzeichen-Bias** (10 zu hoch, 5 zu niedrig, 1 exakt). Der eingefrorene
    Score ist deutlich robuster: 11 von 16 exakt gleich, Maximum 0,60 Punkte.
    Kein einziger Auswertbar-Status kippt; die engste Marge ist RWE.DE mit
    0,51 % Abstand zur Ausschluss-Schwelle.
  - **DIE FRAGE „KIPPT EIN VERDIKT?" IST UNBEANTWORTBAR — nicht negativ
    beantwortet.** Alle **9 gereiften** markierten Records (WAC.DE, TKA.DE,
    G1A.DE, HAG.DE, PBB.DE, RTX — alle Bar 23.07.; XEL, NVDA, SPG — Bar 24.07.)
    sind aus Repo-Daten **nicht belegbar**: `diag.last_bar_date` gibt es erst ab
    dem 30.07., und für diese Bars existiert kein späterer Lauf, der den Ticker
    noch in seinen Top-5 führt. Darunter zwei `target_hit=1` (HAG.DE, SPG) und
    ein `invalidated=1` (NVDA). Es gibt in dieser Datenlage **keinen** Record,
    an dem sich prüfen ließe, ob ein Treffer-Verdikt kippt. Das bleibt eine
    offene Lücke, keine Entwarnung.
  - **SELEKTIONSEFFEKT — benannte, rückwirkend NICHT messbare Grenze.** Der
    `target_exceeded`-Filter und das Ranking liefen auf demselben vorläufigen
    Close. **Welche Ticker überhaupt in die Top-5 kamen**, hing damit am
    Abrufzeitpunkt. Das ist kein Wertefehler an einem Feld, sondern eine andere
    Stichprobe — und es ist nachträglich nicht quantifizierbar, weil dafür die
    gesamte Pipeline mit den echten Schlusskursen jener Tage neu gerechnet
    werden müsste und die Kursbasis dafür nicht im Repo liegt. Bei der
    Auswertung ist diese Grenze zu nennen.
  - **BETRIEBSREGEL ab 07.08.2026: keine Hand-Dispatches während der
    Sitzungen.** Alle 34 Fälle sind Hand-Dispatches; der geplante Abend-Cron hat
    **nie** einen erzeugt. Damit ist das Problem für künftige Records ohne
    Code-Änderung, ohne Gate und ohne Populations-Beweis beseitigt. Der Marker
    bleibt trotzdem laufend aktiv — als Nachweis, nicht als Ersatz für die
    Regel.
  - **BEWUSST NICHT GEÄNDERT:** kein Gate, kein Ausschluss, keine Heilung, keine
    Neuberechnung. Der Sammlungs-Schutz aus #72 bleibt am Kalendertag-Anker, der
    Wächter-Anker aus #75 bleibt am Sitzungs-Ende, `mature_record` und
    `evaluate.py` (v1, eingefroren) sind unberührt.
  - **DREI MARKER, EINE ENTSCHEIDUNG.** Die Wiedervorlage „Marker-Entscheidung
    vor der ersten echten Auswertung" umfasst ab jetzt **drei** Marker:
    `episode_split_suspect` (10 Records), `stale_market_suspect` (4) und
    `in_session_creation` (34). Überlappung: genau **ein** Record trägt zwei
    davon — `HAG.DE @ 2026-07-24T14:36:19Z` (`in_session_creation` +
    `episode_split_suspect`); **keiner** trägt drei. Getrennt entschieden würde
    derselbe Record je nach Reihenfolge doppelt oder gar nicht ausgeschlossen.
  Revert = Marker per `python scripts/mark_in_session_creation.py --purge --live`
  entfernen (stellt **Byte-Identität** her, nachgewiesen), Evidence-Datei und
  Skripte löschen. **Kein Datenstand wird ungültig**, keine gemessene Zahl
  ändert sich — die Records selbst waren zu keinem Zeitpunkt verändert.

- **08.08.2026 — Die Marker-Entscheidung ist gefallen: zwei Rechnungen am
  Stichtag, festgelegt VOR jeder Ergebniszahl.** Dieser Eintrag **löst die
  bisherige Wiedervorlage ab** („Marker-Entscheidung vor der ersten echten
  Auswertung", vermerkt am 05.08. und am 07.08.). Er ändert **nicht**, wie
  gerechnet wird, sondern **was berichtet wird**; `evaluate.py` bleibt als v1
  eingefroren, die Rechnung selbst entsteht erst zum Stichtag.
  - **(a) PRIMÄRAUSWERTUNG — über ALLE auswertbaren Records.** Auswertbar heißt
    unverändert: gereift und nicht vom PRU-Guard ausgeschlossen
    (`eval_counts(...)[2]`). Markierte Records sind hier **drin**.
  - **(b) SENSITIVITÄTSAUSWERTUNG — über dieselben auswertbaren Records, aber
    OHNE jeden Record, der mindestens EINEN Qualitäts-Marker trägt.** Die drei
    Marker heute: `episode_split_suspect` (Mehrfach-Läufe am selben
    Kalendertag), `stale_market_suspect` (Anlage auf veraltetem Kurs-Stand),
    `in_session_creation` (Anlage aus laufender Sitzung, also aus einer noch
    unfertigen Bar). **Ein Marker genügt zum Ausschluss aus (b)** — es wird
    nicht nach Marker-Art unterschieden.
  - **BEIDE ERGEBNISSE WERDEN NEBENEINANDER BERICHTET.** Weichen sie im
    **Verdikt** voneinander ab (das eine belegt, das andere nicht), wird genau
    das ausgewiesen. Es wird **nicht** nachträglich entschieden, welche der
    beiden Rechnungen „die richtige" ist. Eine Abweichung ist ein Befund über
    die Datenqualität, kein Auswahlproblem.
  - **KEINE WEITEREN VARIANTEN POST HOC.** Insbesondere: keine nachträgliche
    Auswahl einzelner Marker, keine nachträglichen Teilmengen, keine dritte
    Rechnung „mit nur zwei der drei Marker". Wer nach Sichtbarkeit der Zahlen
    eine weitere Variante rechnet, hat die Präregistrierung verlassen.
  - **WARUM JETZT — das ist der eigentliche Punkt.** Die Entscheidung fällt zum
    **frühestmöglichen** Zeitpunkt: Stand heute **15 von 100** auswertbaren
    Records, es ist **keine einzige Ergebniszahl sichtbar** (die Auswertung ist
    unter n < 100 gesperrt und läuft nur als „nicht gültig" gestempelte
    Vorschau). Damit kann die Regel nicht in Sichtweite der Ergebnisse
    zurechtgelegt werden. Vorbild ist die Praxis klinischer Studien:
    Protokollabweichungen bleiben in der Hauptanalyse, und eine
    Sensitivitätsanalyse ohne sie wird **vorab** festgeschrieben.
  - **ZAHLEN ZUM ZEITPUNKT DER ENTSCHEIDUNG** (Quelle:
    `data/forward_collection.json` auf `main`, Stand `9c3e72d`): **70** Records
    gesammelt, **20** gereift, **15** auswertbar. Mindestens einen Marker
    tragen **44 von 70** (`in_session_creation` 34 · `episode_split_suspect` 10
    · `stale_market_suspect` 4; vier Records tragen zwei davon). Von den **15**
    heute auswertbaren Records sind **7** markiert — die Menge (b) hätte heute
    also **8** Fälle. Das ist kein Randphänomen: **(b) rechnet auf gut der
    Hälfte von (a)**, und beide Mengen wachsen bis zum Stichtag weiter.
  - **KEIN RECORD WIRD ENTFERNT ODER VERÄNDERT** — „markieren, nie heilen"
    gilt unverändert. (b) ist eine **Sicht** auf dieselben Daten, kein Eingriff
    in sie. Die Marker bleiben additiv und zählungs-neutral; keiner steht in
    `evaluate.FROZEN_FIELDS`.
  - **KÜNFTIGE MARKER FALLEN AUTOMATISCH UNTER DIESE REGEL.** Kommt später ein
    weiterer Qualitäts-Marker derselben Klasse hinzu (ein Record ist unter
    fragwürdigen Bedingungen entstanden), gehört er **ohne neue Entscheidung**
    in die Ohne-Marker-Menge (b). Es braucht dafür keine weitere Wiedervorlage
    — genau das war die Schwäche der alten Formulierung, die bei jedem neuen
    Marker neu verhandelt worden wäre.
  - **NACHTRAG vom 08.08.2026 — zwei Lücken des obigen Textes geschlossen.**
    Die Formulierung oben ließ zwei Fragen offen, die zum Stichtag wieder eine
    Wahlmöglichkeit eröffnet hätten. Beide sind hiermit entschieden; am Text
    darüber ändert sich nichts.
    - **WAS „VERDIKT" HEISST — beide Teilbedingungen einzeln.** Die
      Erfolgs-Definition ist zweiteilig (siehe „Wann Erfolg als BELEGT gilt"):
      die **Trefferquote** muss den **Zufalls-Benchmark Holm-korrigiert
      signifikant** schlagen, **und** die **Bootstrap-CI-Untergrenze der AUC**
      (Score vs. `target_hit`) muss **> 0,5** liegen. Zum Stichtag werden
      **beide Teilbedingungen für BEIDE Rechnungen EINZELN berichtet** — also
      vier Aussagen, nicht zwei Gesamturteile. Dazu je Rechnung die Fallzahl.
      **Eine Abweichung liegt bereits vor, wenn EINE Teilbedingung zwischen
      Primär- und Sensitivitätsrechnung verschieden ausfällt** — nicht erst,
      wenn das zusammengefasste Urteil kippt. Auch diese Abweichung wird
      **ausgewiesen** und **nicht** nachträglich zugunsten einer Seite
      entschieden.
      **Zur Vermeidung einer Verwechslung:** die Primär-Familie weiter unten
      nummeriert ihre beiden Tests ebenfalls mit (a) und (b). In diesem Eintrag
      meinen **(a)/(b) immer die zwei Rechnungen** — Primär und Sensitivität.
      Die beiden Teilbedingungen werden hier deshalb ausgeschrieben statt
      nummeriert.
    - **FALLZAHL — die n-Schwelle gilt für die Primärrechnung.** Die
      präregistrierte Sperre „Auswertung erst ab **n ≥ 100 auswertbaren**
      Setups" (`EVAL_MIN_N`, gezählt über `eval_counts(...)[2]`) bezieht sich
      auf die **Primärrechnung (a)**. Die **Sensitivitätsrechnung (b) wird
      OHNE eigene Mindest-Fallzahl berichtet** — sie wäre sonst je nach
      Marker-Anteil beliebig lange gar nicht zu haben. Dafür gilt:
      **ihre tatsächliche Fallzahl steht ausdrücklich dabei**, und sie ist als
      **Stützrechnung ohne eigenständige Beweiskraft** gekennzeichnet. Sie
      beantwortet genau eine Frage — **kippen die markierten Records das
      Bild?** — und ist **keine zweite Hauptprüfung**. Ein Beleg für den Score
      kann **ausschließlich** über (a) entstehen; (b) kann ihn nie ersetzen und
      nie allein herstellen.
    Auch dieser Nachtrag fällt **vor** jede sichtbare Ergebniszahl (Stand
    unverändert 15 von 100 auswertbaren Records) und ändert **nicht**, wie
    gerechnet wird — `evaluate.py` bleibt als v1 eingefroren.
  Revert = diesen Eintrag und den zugehörigen Punkt unter „Regeln" entfernen;
  es hängt kein Code und kein Datenstand daran, und keine gemessene Zahl
  ändert sich.

- **22.08.2026 — Beschriftung „Zielzone"/„Kursziel" → „Beobachtungszone"
  (REINE Anzeige, keine Definitionsänderung).** Fibonacci-Retracement-/
  Extension-Level zeigen in rigoros getesteten Studien (Batchelor & Ramyar
  2006; Tsinaslanidis, Guijarro & Voukelatos 2022) keine über den Zufall
  hinausgehende Trefferquote — die alte Bezeichnung suggerierte mehr
  Vorhersagekraft, als die Evidenzlage hergibt. Betroffen: `docs/index.html`
  (Karten-Metrik, Zonen-Badge, Zeitebenen-Hinweis, Konfluenz-Chip, Methodik-
  Legende, Validierungs-Übersicht, Trade-Journal, Lauf-Status) sowie die
  aktuell gültigen Abschnitte dieses Registers oben (`target_hit`-Definition,
  Entry-Regel, Zufalls-Benchmark, PRU-Guard-Regel, `confluence`-Feld).
  **Bewusst NICHT angepasst:** die datierten Einträge in diesem
  Änderungs-Log (23.07.–08.08.2026) behalten ihren damaligen Wortlaut —
  sie sind ein Verlaufsprotokoll dessen, was zum jeweiligen Zeitpunkt
  entschieden/beobachtet wurde, kein lebendes Glossar; dieselbe Regel gilt
  hier bereits für Feld-*Definitionen* („v1 wird nie umdefiniert") und wird
  für die Wortwahl der Historie konsequent fortgeführt. Das interne Feld
  `target_zone` (Report-JSON, `config.py`, `elliott_pipeline.py`) sowie der
  Skip-Grund-Code `target_exceeded` bleiben unverändert — es ändert sich
  ausschließlich, wie das Ergebnis dieser Felder BESCHRIFTET wird, nicht der
  Wert, die Berechnung, der Score oder die Filterung.
  **Ebenfalls NICHT geändert** (bewusst außerhalb des Auftrags, kein
  Fibonacci-Bezug): „A-Ziel-Region" (`docs/index.html`, `tfPanel` — die
  projizierte Marke nach einem kompletten Impuls ist das rohe W4-Extrem,
  keine Fibonacci-Ratio) und „Tap-Ziel"/„Poller-Ziele" (UI-/Tech-Jargon,
  keine Kurszone).
  Revert = die Beschriftungen in `docs/index.html` und die sechs oben
  genannten Registry-Zeilen auf „Zielzone"/„Ziel"/„Kursziel" zurücksetzen;
  kein Code, kein Datenstand, keine gemessene Zahl hängt daran.

- **22.08.2026 — Tageslauf-Cron 21:45 UTC → 22:45 UTC (PR #98, Commit
  `fce0942`, gemergt als `a839268`): DATUMSANKER für die Population, keine
  Definitions- oder Auswertungsänderung.** `.github/workflows/daily.yml`
  läuft ab sofort eine Stunde später — Anlass war ein wiederkehrendes
  Datenqualitätsproblem, keine Score-/Ranking-Entscheidung. Dieser Eintrag
  setzt um, was `SESSION_HANDOVER.md` (Abschnitt 4, „P1 — messen, nicht
  bauen") vorab festgeschrieben hatte, **wörtlich zitiert**:
  > Ergebnis ist die Entscheidungsgrundlage für eine Verschiebung der
  > Tageslauf-Cron; **erst danach** darf jemand an `45 21 * * 1-5` rühren,
  > und *das* gehört dann in die Registry, nicht die Messung selbst.

  **Beleg 1 — Sonden-Rohdaten** (`data/source_timing_probe.jsonl`, befristete
  Wegwerf-Messung, s. u. „Aufräumen"): **110 Datenpunkte über 11 Handelstage**
  (07., 10., 11., 12., 13., 14., 17., 18., 19., 20., 21.08.2026 — Sa/So
  ausgenommen), je 5 Messungen/Tag für DE **und** US (55 + 55). **DE zeigt an
  5 der 11 Tage** (07., 10., 11., 12., 13.08.) einen Rückzug — `last_bar_date`
  fällt beim 5. Tageslauf desselben Tages (~22:09–22:22 UTC) hinter den Stand
  des 4. Laufs (~20:04–20:06 UTC) zurück, weil die Quelle die eben gelieferte
  DE-Tagesbar wieder zurückzieht/korrigiert. **US zeigt diesen Rückzug an
  KEINEM der 55 US-Datenpunkte.** Der ERSTE Lauf mit vollständiger
  Tagesbar (10/10 Ticker, aktuelles Datum) je Handelstag liegt zwischen
  **19:35 UTC (Min., 21.08.) und 20:04 UTC (Max., 11./12.08.)**, Median
  **19:54 UTC** — eine Stunde Verschiebung (22:45 statt 21:45 UTC) liegt also
  selbst mit dem größten in dieser Datei gemessenen Startverzug (Woche 1 bis
  ~54 Min., s. PR #98) sicher hinter dem spätesten beobachteten
  Rückzugsfenster.
  **Redaktionelle Korrektur gegenüber PR #98s Text (keine neue Erkenntnis,
  nur nachgezählt):** PR #98 selbst nannte „100 Datenpunkte/10 Tage/5 von
  10 Tagen" — zu dem Zeitpunkt war der 21.08. bereits in der Datei
  committet (letzte `source_timing_probe`-Zeile `2026-08-21T21:55:32Z`,
  **vor** dem PR-98-Commit `fce0942` vom 22.08. 15:48 UTC), wurde im PR-Text
  aber nicht neu ausgezählt. Dieser Eintrag verwendet die tatsächliche,
  frisch nachgerechnete Datei (110/11/5-von-11/0-von-55) — die Schlussfolgerung
  ändert sich dadurch nicht, nur die Nachkommastelle der Beleglage.
  **Aufräumen weiterhin offen** (SESSION_HANDOVER.md, P1, Punkt 2): die
  Sonde hat sich am 21.08.2026 planmäßig selbst abgeschaltet
  (No-op, read-only bestätigt in PR #97); `scripts/source_timing_probe.py`,
  dessen Workflow-Datei und `data/source_timing_probe.jsonl` sind seither
  totes Gewicht, deren Löschung ist ein separater, noch offener Schritt —
  nicht Teil dieses Eintrags.

  **Beleg 2 — Live-Vorfall in der Produktion** (Nacht 21./22.08.2026):
  health_check-Warnung „DE: Kurse 1 Handelstag zurück — erwartet
  2026-08-20, tatsächlich 2026-08-19" — dieselbe Rückzugs-Signatur wie in
  Beleg 1, diesmal im echten Tageslauf statt in der Sonde. Quelle: PR #98
  (dort als „Produktions-Log dieser Nacht" dokumentiert). Diese Sitzung
  konnte den exakten Lauf/Commit dahinter nicht ein zweites Mal
  nachschlagen — der hiesige Checkout ist ein flacher Klon
  (`git rev-parse --is-shallow-repository` → `true`, bekanntes
  Sandbox-Artefakt, s. PRs #96/#97/#98), dessen `report.json`-Historie erst
  bei `2026-08-21T22:00:27Z` endet; PR #98 bleibt daher die Quelle für
  dieses Zitat, nicht ein selbst nachgeprüfter Commit.

  **Konsequenz für die Registry-Auswertung (der eigentliche Zweck dieses
  Eintrags):** Episoden aus Tagesläufen **bis einschließlich Freitag,
  21.08.2026** (letzter Lauf unter der ALTEN Zeit, `run_timestamp_utc`
  `2026-08-21T21:57:38Z`, committet `173865b`) entstanden unter dem
  21:45-UTC-Cron. `daily.yml` checkt bei jedem Lauf den aktuellen
  Zweig-Stand aus (`ref: github.ref_name`, nicht den auslösenden SHA), daher
  ist der Merge-Zeitpunkt der scharfe Schnitt: `a839268` landete am
  22.08.2026 um 16:04:51 UTC auf `main`. Der 22.08./23.08. ist Sa/So (kein
  Lauf); **der erste Tageslauf unter der NEUEN 22:45-UTC-Zeit ist damit
  Montag, 24.08.2026** (vorbehaltlich keines gemeinsamen Feiertags an diesem
  Datum — keiner gelistet). **Für eine spätere Auswertung:** Episoden mit
  `first_seen_date <= 2026-08-21` liegen vor dem Schnitt, Episoden mit
  `first_seen_date >= 2026-08-24` danach — falls sich Verteilungseigenschaften
  (z. B. `entry_close`-Präzision, Konfluenz-Treffer, `vol_ratio_*`) vor/nach
  diesem Datum unterscheiden sollten, ist dieser Anker die Stelle, um das
  nachzuvollziehen. Dieselbe Praxis wie beim Universums-Wechsel 23.07.2026
  oben: die **Zählweise** (Episoden-Definition, n≥100-Schwelle,
  Primär-/Sensitivitätsrechnung) ändert sich NICHT — nur die Population, aus
  der künftig neue Episoden entstehen, kann sich (marginal, nur an
  DE-Rückzugstagen) unterscheiden.

  **Bewusst NICHT geändert:** `scripts/evaluate.py` (SHA-gepinnt seit
  29.07.2026, hier nicht angefasst), die Erfolgs-Definition, die
  n≥100-Sperre, die Primär-/Sensitivitätsrechnung, `market_calendar.py`s
  `GRACE_HOURS`/`TOLERANCE_HOURS` (reine Zeitverschiebung, keine neue
  Warte-/Retry-Logik, s. PR #98). Score, Ranking und Filterung sind von einer
  Cron-Uhrzeit ohnehin strukturell unabhängig.
  Revert = diesen Eintrag entfernen; er beschreibt ausschließlich bereits in
  PR #98 gemergten Code (dort eigenständig revertierbar) und fügt selbst
  keinen Code, keinen Datenstand und keine gemessene Zahl hinzu.
- **28.08.2026 — Filter `target_exceeded` prüft jetzt zusätzlich die
  Extension-Zone (Populations-Änderung, PR #112, Commit `9d4aa52`, Grenzfall-
  Tests `e911dff`).** Read-only-Diagnose vom 26.08.2026 (separater,
  eigenständiger Diagnose-Auftrag ohne Code-Änderung, zwei Tage vor diesem
  PR) belegte eine Lücke: der
  Vor-Aufnahme-Filter aus dem 23./24.07.2026-Eintrag oben prüfte **nur**
  `close ≥ target_zone.low` (Basiszone) — **nicht** gegen
  `target_zone_extended.low`. Bei **Ende-W4-Setups** skaliert die Extension-
  Zone über die Netto-Strecke P0→P3 (`config.TARGET_EXTENSIONS["w5_ext"]`),
  die Basiszone über W1 (`["w5"]`) — je nach Pivot-Geometrie kann
  `target_zone_extended.low` **unter** `target_zone.low` liegen. Ein Titel mit
  Kurs zwischen beiden Schwellen rutschte so durch den Filter und wurde erst
  **zehn Handelstage später** beim Reifungslauf über den separaten
  23.07.2026-PRU-Guard (`pre_reached_ext`) nachträglich als „ausgeschlossen"
  markiert. **Belegter Anlassfall: JUN3.DE@2026-08-06** — `entry_close`
  25,82, `target_zone.low` 25,9843 (Filter ließ durch), `target_zone_extended.low`
  25,8148 (Guard griff erst beim Reifen).
  **Maßnahme (additiv, kein Umbau):** neue, pure Entscheidungsfunktion
  `_zone_bereits_erreicht_grund()` in `scripts/elliott_pipeline.py` prüft
  beide Schwellen unabhängig; neuer, eigener Skip-Grund `target_ext_exceeded`
  (Konstante `TARGET_EXT_EXCEEDED`) — **getrennt** vom bestehenden
  `target_exceeded`, nicht vermischt. Eigener Diag-Zähler + Log-Zeile,
  Frontend-Label „Extension-Zone erreicht" (`docs/index.html`, `RLABEL`).
  **Bewusst NICHT geändert:** der 23.07.2026-PRU-Guard
  (`forward_collection.py`, `pre_reached_ext`-Marker) bleibt als zweites Netz
  bestehen, auch wenn er künftig seltener greifen sollte; die Watchlist
  (`exclude_target_reached=False`) bleibt unverändert sichtbar; Score,
  Ranking, `evaluate.py`, die n≥100-Sperre, die Primär-/Sensitivitätsrechnung.
  **KEINE rückwirkende Änderung** an bereits gesammelten Episoden — auch
  JUN3.DE@2026-08-06 selbst bleibt mit seiner ursprünglichen, nachträglichen
  `pre_reached_ext`-Markierung unverändert in der Sammlung stehen.
  **Für eine spätere Auswertung:** Episoden mit `created_utc` **vor** dem
  Merge dieses PRs (Merge-Zeitpunkt/-SHA: s. GitHub-Merge-Datensatz zu PR
  #112) entstanden unter der ALTEN, nur-Basiszonen-Filterlogik; Episoden
  **danach** unter der NEUEN, geschärften Logik — falls sich
  Verteilungseigenschaften (insbesondere die Häufigkeit von `pre_reached_ext`-
  Fällen ohne begleitendes `pre_reached_target`) vor/nach diesem Schnitt
  unterscheiden sollten, ist dieser Absatz der Anker, um das nachzuvollziehen
  — dieselbe Praxis wie beim Cron-Zeit-Anker vom 22.08.2026 oben.
  Revert = PR #112 zurücknehmen (`TARGET_EXT_EXCEEDED`-Zweig, neue Funktion,
  Diag-Zähler, Frontend-Label entfernen); bereits gesammelte Episoden sind von
  dieser Änderung nicht betroffen, kein Datenstand wird ungültig.
- **06.09.2026 — R-Multiple-Erfassung (additiv):
  `risiko_abstand`/`chance_abstand_basis`/`chance_abstand_extension`/
  `crv_basis`/`crv_extension`/`r_erreicht_basis`/`r_erreicht_extension`.
  EIGENSTÄNDIGE, NEUE Datenerhebung für eine SPÄTERE, SEPARATE
  Präregistrierung — verändert NICHTS an der bereits abgeschlossenen
  n≥100-Primärauswertung (PR #121, 06.09.2026): `scripts/evaluate.py`
  (SHA-256 `bc697df9…3fc`, unverändert), Score v0, Ranking, die
  n≥100-Sperre und beide Ergebnisdateien aus #121 bleiben exakt wie sie
  sind gültig.
  **ANLASS.** PR #121 zeigte: die reine Trefferquote liegt nicht signifikant
  über dem Zufalls-Benchmark. Easy argumentierte zurecht — bei realistischem
  Risikomanagement (Positionsgröße invers zum Invalidierungs-Abstand
  skaliert) zählt das Chance-Risiko-Verhältnis je Setup ("R-Multiple",
  Van-Tharp-Praxis), nicht die reine Trefferquote.
  **DEFINITIONEN.** `risiko_abstand` = `entry_close − invalidation_price`
  ("1R"). `chance_abstand_basis`/`_extension` = `target_zone(_extended).low −
  entry_close`. `crv_basis`/`crv_extension` = `chance_abstand_* /
  risiko_abstand` — bei Anlage eingefroren (`_r_kennzahlen()`,
  `forward_collection.py`), reine Funktion bereits vorhandener,
  point-in-time gesetzter Geometrie, keine neue Datenquelle.
  `r_erreicht_basis`/`r_erreicht_extension` — bei der jeweiligen Reifung
  gesetzt (`mature_record()`/`_r_erreicht_paar()`): `−1,0` bei Invalidierung,
  `+crv_*` beim jeweiligen Zonentreffer, sonst der tatsächliche Kursstand
  nach 10 Handelstagen relativ zum Risiko-Abstand (aus `price_path`, das seit
  Commit `7f67a6f` — vor der ältesten Episode dieser Sammlung — bei jeder
  Reifung eingefroren wird; **keine reale Datenlücke** bei „gereift ·
  neutral", entgegen der Vermutung, mit der dieser Auftrag begann).
  **ZWEI ENTSCHEIDUNGEN (Easy, 06.09.2026, nach Rückfrage — Diagnose fand
  beide Fälle konkret in der Sammlung, keine Annahme):**
  (1) *Extension-Zone getrennt geführt.* `target_zone_extended.low` kann je
  nach Setup-Geometrie UNTER ODER ÜBER `target_zone.low` liegen (13 von 133
  Fällen: darunter; s. `TARGET_EXT_EXCEEDED`-Eintrag oben). Beleg:
  `MA@2026-08-19` — `ext_hit=1`, `target_hit=0`, `crv_basis` 1,2712 vs.
  `crv_extension` 0,9894. Ein Extension-Treffer ist also kein einfaches
  "mehr" eines Basiszonen-Treffers — deshalb BEIDE CRV/r_erreicht-Paare
  getrennt geführt, statt eine Seite zu bevorzugen oder zu vermischen.
  (2) *Invertiertes Risiko → `r_nicht_ermittelbar_grund`, keine Schätzung.*
  5 Records haben `entry_close < invalidation_price` (`risiko_abstand`
  negativ — "1R" nicht definiert): `ADS.DE@2026-07-24` (beide Duplikate),
  `HUM@2026-07-29`, `KCO.DE@2026-08-12`, `LEG.DE@2026-08-21`. `crv_basis`/
  `crv_extension`/`r_erreicht_basis`/`r_erreicht_extension` bleiben dort
  `None`, additiv markiert mit `"r_nicht_ermittelbar_grund":
  "invertiertes_risiko"` — analog zum bestehenden `r_multiple`-Guard
  (`if finite(risk) and risk > 0`). `risiko_abstand`/`chance_abstand_*`
  werden trotzdem als reine (dann negative) Differenzen gespeichert —
  immer definierbar, keine Interpretation.
  **RÜCKWIRKENDE ANWENDUNG (`scripts/backfill_r_multiple.py`, additiv, kein
  bestehendes Feld verändert — MD5-Regressionstest bestätigt).** Alle 133
  Records tragen die Geometrie-Felder. Von den 107 zum Zeitpunkt dieses
  Commits bereits gereiften Episoden haben 103 ein `r_erreicht_basis`/
  `_extension` ungleich `None`; die restlichen 4 sind exakt die vier bereits
  gereiften invertiertes-Risiko-Fälle aus Entscheidung (2) — kein
  unerklärter Rest. Der fünfte invertierte Fall (`KCO.DE@2026-08-12`) ist
  noch nicht gereift (Ticker seit Mitte August ohne neue Kurse) und bekommt
  seine (dann ohnehin `None`-)Werte regulär bei künftiger Reifung.
  **AB WANN LÜCKENLOS FÜR NEUE EPISODEN.** Ab diesem Commit erhält JEDE neu
  angelegte Episode die Geometrie-Felder sofort bei Anlage
  (`_new_record()`/`_r_kennzahlen()`) und `r_erreicht_basis`/`_extension`
  automatisch bei ihrer jeweiligen Reifung (`mature_record()`) — ohne
  weiteren Handgriff, ohne Sonderfall.
  **BEWUSST NICHT GEÄNDERT:** `scripts/evaluate.py` (Hash identisch),
  `data/evaluation/ergebnis.json`/`ergebnis_sensitivitaet.json` aus #121,
  Score v0, Ranking, `filter_sensitivity_sammlung.py`, die drei
  Qualitäts-Marker-Skripte (`mark_in_session_creation.py`,
  `mark_episode_splits.py`, `mark_stale_market_records.py` — lesen/schreiben
  ausschließlich ihre eigenen Marker-Felder, unberührt von den neuen
  additiven Feldern). Das Frontend (`docs/index.html`) liest keines der
  neuen Felder — keine Sichtbarkeits-Änderung.
  **WOFÜR DAS HIER STEHT UND WOFÜR NICHT:** dies ist eine reine
  Datenerhebung. Ob und wann auf Basis dieser R-Werte eine neue,
  eigenständige Präregistrierung sinnvoll ist, ist eine spätere, separate
  Entscheidung — dieser Eintrag trifft sie nicht.
  Revert = diesen PR zurücknehmen (`_r_kennzahlen`/`_r_erreicht_paar` aus
  `forward_collection.py`, `scripts/backfill_r_multiple.py`, die additiven
  Felder in `data/forward_collection.json`/`docs/data/forward_collection.json`
  entfernen); PR #121 und alles davor bleiben davon unberührt.

- **2026-09-16 — Sammlungs-Schutz-Schwelle angehoben: `warn` (≥ 1) → `crit`
  (≥ 2 Handelstage, `config.HEALTH_BAR_LAG_CRIT`).** Diagnose vom selben Tag:
  der Gate aus der Notiz vom 05.08.2026 sperrte vom 10. bis 16.09. (7
  aufeinanderfolgende Nacht-Cron-Läufe) **ununterbrochen beide Märkte** —
  keine einzige neue Episode, keine einzige Verlängerung, obwohl echte neue
  Kandidaten auftraten (NEM, BAC, CVX, MDT, SFQ.DE, FRE.DE — belegt gegen
  `data/forward_collection.json`, keiner davon trug eine offene Episode).
  - **Warum das keine Verschlechterung der Quelle war.** Der Ein-Tag-Versatz
    (`warn`) ist seit Wochen der **chronische Normalzustand**: die laufende
    Tageszeile ist zum Cron-Zeitpunkt (22:45 UTC) routinemäßig noch nicht
    fertig und wird nachgereicht — der zugrundeliegende Kurs-Stand (gestern)
    ist dabei selbst **korrekt**, nur nicht taufrisch. Neu war nur, dass seit
    #124 (09.09., Mittagslauf übernimmt den Zweck manueller Tages-Dispatches,
    rührt `data/health_state.json` aber nie an) der bisherige „Reset" dieses
    Zustands entfiel — eine **Nebenwirkung** von #124, keine Absicht und
    keine eigene Entscheidung dort.
  - **Die ursprüngliche ≥1-Schwelle war rein frequenzbasiert begründet**
    (Notiz 05.08.: „kein Aushungern", 7,5 % der damaligen Markt-Läufe) —
    keine inhaltliche Aussage, dass ein `warn`-Rückstand für sich genommen
    einen fehlerhaften Record erzeugt. Der Anlass-Fall selbst (KKR, Lauf
    04.08. 04:46 UTC) war bereits damals ein **`crit`-Fall** (Lag 2, in der
    eigenen historischen Rückblick-Tabelle so geführt) — kein dokumentierter
    Fall zeigt einen fehlerhaften Record aus einem reinen `warn`-Lauf.
  - **Keine zweite Definition:** die neue Schwelle ist `config.
    HEALTH_BAR_LAG_CRIT` — dieselbe Zahl, ab der `health_check.
    check_bar_freshness` selbst von `warn` auf `crit` hochstuft (2). Wandert
    die Health-Check-Schwelle, wandert das Sammlungs-Gate jetzt automatisch
    mit.
  - **Die health_check-Warnung selbst bleibt unverändert.** `warn` bei Lag 1
    wird weiterhin gemeldet, im Lauf-Status gezeigt und (gedrosselt, alle
    `WARN_REPEAT_RUNS` Läufe) gepusht — geändert ist ausschließlich, ob die
    Sammlung bei diesem Zustand pausiert.
  - **Alt-Records unverändert.** Drei der vier historisch markierten
    `stale_market_suspect`-Records (ADS.DE, MTX.DE, G1A.DE) hingen bei
    `warn` (Lag 1) — sie bleiben MARKIERT (MET/D/PRU-Prinzip: markiert,
    niemals geheilt), auch wenn der heutige Gate-Code sie nicht mehr
    verhindern würde. Nur KKR (Lag 2) bleibt auch vom heutigen Code gesperrt.
  - **Offen benannt, nicht verschwiegen:** ob `crit` (≥2) die endgültig
    richtige neue Schwelle ist oder ob dazwischen (z. B. „an mind. 2 von 3
    Läufen hintereinander warn") noch treffsicherer wäre, ist in der
    Diagnose/im PR-Text ausdrücklich offengelassen — `crit` wurde bisher
    laut Historie extrem selten erreicht, ein belastbarer Praxis-Beleg für
    diese konkrete neue Schwelle fehlt noch.
  Revert = diesen PR zurücknehmen (`stale_markets()` fällt auf die Schwelle
  ≥1 zurück, `tests/test_sammlungs_schutz.py`/`test_sitzungs_ende.py` auf
  ihren vorigen Stand); kein Datenstand wird ungültig, keine gemessene Zahl
  ändert sich, diese Notiz bleibt gültig.

- **2026-09-17 — Sammlungs-Gate von `bar_lag_trading_days` auf
  `bar_lag_session_days` umgestellt (Feld, nicht Schwelle).** Diagnose vom
  selben Tag: der Kalendertag-Anker zählt in Läufen, deren Fertigstellung
  nach Mitternacht UTC auf einen Werktag fällt (4 von 5 Wochentags-Nächten —
  jede außer der freitäglichen, deren Lauf auf einen Samstag fällt), einen
  Handelstag zu viel. Über die sechs Nächte des 7-Tage-Stillstands
  (10.–16.09.) zeigte er dadurch an 5 von 6 fälschlich 2 statt tatsächlich 1
  — die am 16.09. angehobene Schwelle (≥2) blieb dadurch trotzdem
  geschlossen. Das korrekte, additive Feld `bar_lag_session_days` existiert
  bereits seit PR #116 (05.09.2026, ADBE-Diagnose vom 04.09.2026) für den
  Karten-Hinweis; das Gate liest jetzt dieselbe Zahl — keine zweite
  Definition mehr zwischen Gate und Anzeige.
  - **Vorbedingung war #130 (ebenfalls 17.09.2026).** Bis dahin galt die
    „harte Zusage" aus der Sitzungs-Ende-Notiz vom 05.08.2026: das Gate
    bleibt bewusst am Kalendertag-Anker, weil ein gelockertes Gate
    Vormittags-Läufe wieder sammelfähig gemacht hätte — und da #68 den
    ERSTEN Lauf eines Kalendertags einfrieren lässt, hätte ein solcher Lauf
    dem Abend-Cron den `entry_close` streitig machen können. #130 schließt
    dieses Zeitfenster im Sitzungs-Gate (von Mitternacht UTC bis
    Sitzungsende, nicht nur während der Sitzung) — erst danach ist die
    Umstellung hier sicher.
  - **Schwelle bleibt ≥2, mit Beleg.** Der sitzungsbewusste Rückstand lag an
    allen sechs geprüften Nächten bei mindestens 1 (einzige Ausnahme: US am
    09.09., echter Rückstand 2, Commit `8436bb0`). Bei Schwelle ≥1 käme der
    7-Tage-Stillstand mit dem korrekten Feld unverändert zurück — nur die
    Kombination aus korrektem Feld UND Schwelle ≥2 löst ihn tatsächlich.
  - **Nuance zum Gründungsfall, nicht verschwiegen.** Der KKR-auslösende
    Lauf (04.08.2026 04:46 UTC) zeigt sitzungsbewusst nachgerechnet nur
    Rückstand 1 für beide Märkte — das Sammlungs-Gate allein hätte ihn mit
    dem neuen Feld nicht mehr gesperrt. Kein Widerspruch: dieser Lauf war
    selbst ein Vormittags-Dispatch, den #130 seit seiner Einführung bereits
    vor Erreichen der Pipeline blockiert (Verteidigung in der Tiefe, zwei
    unabhängige Ebenen statt einer).
  - **`mark_stale_market_records.py` bewusst unverändert.** Das Marker-Skript
    bildet nach, was der DAMALIGE Gate-Code historisch tatsächlich tat
    (Kalendertag-Anker) — das darf sich rückwirkend nicht ändern. Der
    historische Testabgleich in `tests/test_sammlungs_schutz.py`
    (`markt_laeufe_sitzung`) baut den sitzungsbewussten Wert eigenständig
    aus den committeten `last_bar_date`-Werten nach, statt das Marker-Skript
    umzustellen.
  - **Health-Check-Warnung unverändert.** `warn` bei Rückstand 1 wird
    weiterhin gemeldet, im Lauf-Status gezeigt und gepusht — geändert ist
    ausschließlich, welches Feld die Sammlungs-Sperre auslöst.
  Revert = diesen PR zurücknehmen (`stale_markets()` fällt auf
  `bar_lag_trading_days` zurück); kein Datenstand wird ungültig, keine
  gemessene Zahl ändert sich, diese Notiz bleibt gültig.

- **2026-09-20 — Proaktiver Fehler-Wächter (Selbstwartung Stufe 4, Entwurf,
  Phase 1) + erweiterte Autonomie-Regel für künftige Selbst-Merges.**
  Nächste Stufe nach #111 (Struktur-Wächter, nur MELDEN) und
  `daily_retry_watcher.yml` (Stufe 3, ein einziger Aktionstyp: Retry nach
  Fehlschlag). Neu: `scripts/proactive_watcher.py` +
  `.github/workflows/proactive_watcher.yml` suchen nach jedem erfolgreichen
  Tageslauf AKTIV, ohne Anlass, nach fünf bekannten Fehlerklassen
  (Testdaten-Drift #115/#117/#120, veraltete Feld-Referenzen in
  Kommentaren, fehlende Registry-Einträge, Key-Exposure-Muster #134/#136/
  #137, Struktur-Inkonsistenz zwischen parallelem Code) und klassifizieren
  jeden Fund gegen dieselbe rote Linie, die Guardian für Manual-Merge-Fälle
  bereits prüft: Score-Logik, Sammlungs-Gate, `evaluate.py`, die drei
  Qualitäts-Marker, die Auswertungsregel (`EVAL_MIN_N`/`eval_counts`).
  - **Rote-Linie-Klassifikation ist dateibasiert, nicht zeilenbasiert, und
    IMMER konservativ.** `beruehrt_rote_linie()` kennt eine feste Liste
    roter Pfade (u. a. `scripts/elliott_pipeline.py`,
    `scripts/forward_collection.py`, `scripts/evaluate.py`, die drei
    Marker-Skripte, `config.py`) und eine eng gefasste Allowlist sicherer
    Pfade (`tests/`, `.claude/agents/`, `*.md`). JEDER nicht gelistete Pfad
    — auch `docs/index.html` (Frontend-Code, keine reine Doku) und
    Workflow-YAML — fällt auf „rote Linie" zurück, ebenso eine leere Liste.
    Mutationsgeprüft in `tests/test_proactive_watcher.py`.
  - **PHASE 1 (gebaut, getestet, in diesem PR): rein lesend.** Scan +
    Klassifikation + EIN zusammenfassender ntfy-Push pro Lauf (kein
    Einzel-Alarm je Fund). MD5-Integritätsprüfung vor/nach dem Scan
    (Muster aus `midday_report_refresh.yml`) beweist: der Wächter selbst
    verändert nichts. 29+ Wert-Tests je Fehlerklasse, eigene
    Mutationsprobe an der Klassifikation.
  - **PHASE 2 (bewusst NICHT gebaut): automatisches Fixen + Testen +
    Guardian + Self-Merge** für Funde ohne rote Linie, sowie automatisch
    erstellte Draft-PRs MIT Lösungsvorschlag für Funde MIT roter Linie.
    Begründung: ein deterministisches Skript kann einen veralteten
    Kommentar nicht sinnvoll neu formulieren oder einen Registry-Eintrag
    inhaltlich verfassen — das braucht ein Modell im Loop, nicht nur
    Heuristik, und damit eine eigene Sicherheits-Architektur (Sandbox,
    Budget, Abbruch-Kriterien), die ein eigener, späterer Auftrag sein
    sollte statt hier mitgebaut zu werden.
  - **Erweiterte Autonomie-Regel (Rahmen für Phase 2, noch nicht
    umgesetzt):** Tests/Doku/Kosmetik/Guardian-bestätigte Konsistenz-Nits
    (kein roter-Linie-Pfad betroffen) dürften künftig ohne Easys Anstoß
    gefixt, getestet, von Guardian gegengelesen und selbst gemergt werden.
    Alles mit roter-Linie-Berührung bleibt IMMER Diagnose + Draft-PR, NIE
    Self-Merge — auch nicht bei vermeintlich kleinen Änderungen daran.
    Kalibrierungslauf am 20.09.2026 gegen den echten Baum: von ursprünglich
    97 Rohfunden (v1-Heuristik) blieben nach Präzisions-Nachbesserung 15
    (3 ohne rote Linie, 12 mit) — als Beleg dafür, dass die Detektoren vor
    Produktiv-Einsatz kalibriert werden müssen, nicht blind vertraut werden
    dürfen (siehe PR-Text für den vollen Vorher/Nachher-Vergleich).
  Revert = diesen PR zurücknehmen (`scripts/proactive_watcher.py` +
  `.github/workflows/proactive_watcher.yml` löschen, dieser Eintrag bleibt
  als Diagnose-Notiz stehen); kein Datenstand betroffen, kein Score/Gate/
  Auswertungscode berührt (reiner Lese-Wächter, siehe Guardian-Urteil im
  PR).

- **2026-09-20/21 — Proaktiver Fehler-Wächter, Phase 2: autonomes Fixen,
  IMMER als Draft-PR (KEIN Self-Merge).** Baut auf Phase 1 (oben) auf,
  importiert deren Detektoren/`beruehrt_rote_linie()` UNVERÄNDERT. Neu:
  `scripts/proactive_fixer.py` + `.github/workflows/proactive_fixer.yml`.
  - **Nur 2 von 5 Fehlerklassen bekommen einen Fix-Generator** (veraltete
    Feld-Referenzen, ein enger Spezialfall von Key-Exposure) — die anderen
    drei (Testdaten-Drift, fehlende Registry-Einträge, Struktur-
    Inkonsistenz) brauchen ein INHALTLICHES Urteil, das eine Heuristik
    nicht beweisbar richtig treffen kann. Jeder Fund, dessen Fix nicht
    durch `pruefe_fix_wirkung()` (Detektor läuft vorher/nachher, Fund muss
    weg sein, keine neue Gesamtzahl höher) bewiesen werden kann, wird WIE
    ein rote-Linie-Fund behandelt: gemeldet, nicht automatisch verändert.
  - **Kalibrierungsfund beim Bau (20.09.2026):** zwei der drei
    `key_exposure`-Funde aus Phase 1 (`elliott_pipeline.py:428/604`) waren
    bereits korrekt redigiert — `_redact(` stand nur auf einer
    VORHERGEHENDEN Zeile eines mehrzeiligen Aufrufs, der Phase-1-Detektor
    prüfte nur dieselbe Zeile. Der Detektor wurde korrigiert (letzte 3
    Zeilen statt nur die aktuelle). Zusätzlich wurde `erkenne_veraltete_
    feldreferenz` präzisiert: `(x.get("diag") or {}).get("feld")` matchte
    `diag` selbst als vermeintliches zweites Feld und machte das
    Kalibrierungsbeispiel (`health_check.py:269`) künstlich mehrdeutig —
    "diag" ist jetzt als Container-Name ausgeschlossen
    (`_CONTAINER_FELDER`). Beide Korrekturen sind Verteidigung in der
    Tiefe: `pruefe_fix_wirkung()` hätte einen falschen Fix ohnehin
    verworfen, auch ohne die Detektor-Korrektur.
  - **KEIN SELF-MERGE, an keiner Stelle (Entscheidung 21.09.2026, Easy).**
    Der ursprüngliche Entwurf vom 20.09. sah einen 14-Tage-„Probe-Modus"
    (`SELF_MERGE_PROBE_ENDS`, fest im Code) vor, nach dessen Ablauf Phase 2
    bei Guardian-„ok" automatisch mergen sollte. Beim Versuch, das dafür
    nötige GitHub-Actions-Workflow-File zu committen, blockierte die
    Auto-Mode-Klassifizierung des Sitzungs-Hosts das Staging wiederholt
    mit der Begründung „Merge Without Review" / „Create Unsafe Agents".
    Diese Blockade wurde NICHT als Bug oder Hindernis umgangen, sondern
    als echtes Sicherheitssignal akzeptiert. Ergebnis: `SELF_MERGE_
    PROBE_ENDS`, `probe_modus_aktiv()` und jeder `gh pr merge`-Aufruf sind
    vollständig aus dem Code entfernt (nicht nur unerreichbar gemacht —
    ein Regressionstest prüft, dass die Konstanten/Funktionen nicht mehr
    existieren). Der Ablauf bleibt: Fund erkennen, Fix generieren, Vorher/
    Nachher-Beweis, Guardian-Zweitblick, Draft-PR erstellen — aber JEDER
    Fix landet als Draft-PR, der auf Easys manuellen Review wartet,
    unabhängig vom Fund-Typ oder Guardian-Urteil.
  - **Guardian per Anthropic-API statt Claude-Code-Subagent** (GitHub
    Actions hat den Subagent-Kontext nicht) — das Urteil ändert seit der
    Überarbeitung nichts mehr am Status (es gibt nichts mehr, das es
    freischalten könnte), landet aber als Text im PR-Body, damit Easy
    Guardians Einschätzung beim Review sofort sieht. API-/Parse-Fehler
    -> im PR als „nicht verfügbar" markiert, bricht den Lauf nie.
  - **Maximal `MAX_FIXES_PRO_LAUF` = 3** tatsächlich versuchte (Branch/PR
    erzeugende) Fixe pro Lauf — Begründung: auch ohne Self-Merge ist ein
    Rückstau an offenen Fix-PRs ein Aufräum-Posten, den 3 pro Nacht
    beobachtbar hält. Nicht verarbeitete Funde bleiben für den nächsten
    Lauf liegen, gehen nicht verloren.
  - **Rote-Linie-Funde bleiben Phase-1-Verhalten** (Meldung im
    Tagesbericht) — Draft-PR MIT Lösungsvorschlag für rote-Linie-Funde ist
    bewusst NICHT gebaut: ein Diff für score-/gate-nahen Code zu erzeugen
    braucht mehr Kontext/Urteil, als dieses Modul autonom aufbringen soll.
  Revert = `scripts/proactive_fixer.py` + `.github/workflows/
  proactive_fixer.yml` löschen; Phase 1 (Melden) läuft unverändert weiter.
  Kein Datenstand betroffen; jeder erzeugte Fix-PR ist einzeln über seinen
  eigenen Branch nachvollziehbar und (da nie automatisch gemergt) folgenlos
  schließbar (ein Fund = ein Commit = ein PR, nie gebündelt).

- **2026-09-21 — Nachträge aus dem ersten scharfen Wächter-Lauf: Key-
  Exposure-Kalibrierung, Klassifikations-Korrektur, zwei fehlende
  Registry-Lücken geschlossen.**
  - **`WATCHLIST_MAX` = 30** (`config.py`) — harte Obergrenze für die
    persönliche Watchlist (Schutz gegen Fetch-Flut bei einer unbegrenzt
    wachsenden, browserseitig gepflegten Liste). Gespiegelt im Frontend
    als `WL_MAX`; `maintenance_check.KONSTANTEN_PAARE` prüft wöchentlich,
    dass beide Werte übereinstimmen (Drift wäre sonst lautlos — das
    Frontend würde mehr/weniger Ticker zulassen als die Pipeline
    tatsächlich analysiert). Dieser Eintrag existierte bisher nicht;
    gefunden vom proaktiven Wächter (`fehlende_registry`-Klasse).
  - **Key-Exposure-Detektor auf tatsächlich BENANNTE Key-Variablen
    verengt** (`scripts/proactive_watcher.py::erkenne_key_exposure`).
    Der erste scharfe Lauf gegen `elliott_pipeline.py` meldete 9 Funde;
    Prüfung ergab: 8 davon lagen in völlig unabhängigen `except`-Blöcken
    (Health-Check, Forward-Sammlung, In-Session-Marker, …) im
    60-Zeilen-Radius um zwei `os.environ.get("ANTHROPIC_API_KEY", "")`-
    Aufrufe, die NIE einer Variable zugewiesen werden (inline als
    Funktionsargument) — strukturell konnte an keiner dieser 8 Stellen
    überhaupt ein Key im Exception-Text landen. Der 9. Fund (direkt beim
    Agent-Kommentar-Aufruf) betrifft zwar echten Code, der den Anthropic-
    Key nutzt, aber der Key geht dort als HTTP-Header (`x-api-key`), nicht
    als URL-Parameter wie bei Twelve Data/Alpha Vantage — ein
    strukturell anderes, sehr viel kleineres Risiko, für das es (bewusst)
    kein etabliertes `_redact()`-Muster gibt, das der Fix-Generator
    wiederverwenden könnte. **Ergebnis: alle 9 waren Fehl-Funde, KEINE
    wurden mechanisch "gefixt"** — ein `_redact(text, key)`-Aufruf ohne
    tatsächlich betroffenen Key wäre bedeutungslose Sicherheits-Kosmetik
    gewesen, genau das Rate-Verbot aus Phase 2 verbietet das explizit.
    Die Erkennung verlangt jetzt eine ZUGEWIESENE Key-Variable
    (`<name> = os.environ...`) in Reichweite statt jeder `os.environ`-
    Lesung — dieselbe Bedingung, die der Fix-Generator ohnehin schon
    prüfte. Erkennung und Fixbarkeit laufen damit nicht mehr auseinander.
  - **Key-Exposure-Fix-Generator generalisiert** (`scripts/
    proactive_fixer.py::fixe_key_exposure`) — wrappt jetzt das f-String-
    LITERAL als Token, unabhängig davon, ob es allein auf der Zeile steht
    oder als Argument in einem Aufruf/einer Konkatenation eingebettet ist
    (vorher: nur eine ganze, alleinstehende Zeile). Gilt strukturell für
    die gesamte Klasse, nicht mehr nur den engen Einzelfall aus Phase 2.
    Mehrdeutigkeit (mehr als ein `{exc}`-f-String auf der Zeile) bleibt
    ein Ablehnungsgrund, kein Ratefall.
  - **`key_exposure` ist NIE rote Linie, fest verdrahtet nach FUND-
    KLASSE** (`proactive_watcher.Fund.__post_init__`, nicht in
    `beruehrt_rote_linie()` selbst — die bleibt für alle anderen 4
    Klassen unverändert dateibasiert). Begründung: ein gültiger Fix ist
    per Konstruktion eine reine Sicherheits-/Kosmetik-Änderung, die
    `pruefe_fix_wirkung()` ohnehin nur bei nachgewiesener, isolierter
    Wirkung durchlässt — selbst wenn die Fund-Datei (z. B.
    `elliott_pipeline.py`) sonst als rote Linie gilt, kann ein solcher
    Fix keine Score-/Sammlungs-/Auswertungslogik berühren.
  - **`health_check.py:269`** (der reale `veraltete_doku`-Fund aus der
    Diagnose vom 19./20.09.2026) korrigiert: der Kommentar referenzierte
    noch `diag.bar_lag_trading_days`, das Sammlungs-Gate liest seit #131
    (17.09.2026) `diag.bar_lag_session_days`. Bleibt formal rote Linie
    (Datei nicht auf der sicheren Allowlist) — von Hand gefixt statt vom
    Fixer, mit Guardian-Zweitblick wie jeder andere rote-Linie-nahe Fund.
  Revert = diese vier Nachträge einzeln zurücknehmen (unabhängig
  voneinander, kein gemeinsamer Zustand); kein Datenstand betroffen, kein
  Score/Gate/Auswertungscode berührt.

- **2026-09-22 — AOF.DE-Diagnose: roter Test behoben, zweites Testdaten-
  Drift-Muster ergänzt, Phase-2-Push-Rauschen unterdrückt.**
  - **`tests/test_sammlungs_schutz.py::test_der_replay_findet_genau_die_
    vier_faelle` behoben, in `test_der_replay_findet_die_bekannten_faelle`
    umbenannt.** Ursache: `finde_stale_records()` fand beim Nachrechnen
    über die volle committete Historie einen echten 5. Fall (AOF.DE, DE,
    Lauf 2026-09-22T01:09:47Z, Rückstand 2) — gegen den vollen,
    entschachtelten Klon nachgerechnet (nicht geraten). NEUE Konstante
    `ERWARTETE_REPLAY_TREFFER` (= `ERWARTETE_MARKIERUNGEN` + AOF.DE),
    bewusst GETRENNT von `ERWARTETE_MARKIERUNGEN`: Letztere beschreibt, was
    im committeten `forward_collection.json` TATSÄCHLICH markiert ist
    (`mark_stale_market_records.py --live`, ein manueller Schritt, läuft
    nicht automatisch) — AOF.DE ist ein echter, noch UNMARKIERTER Vorfall.
    Beide Konstanten liefen deshalb absichtlich auseinander; ein einzelnes
    Zusammenführen hätte `test_der_ausgelieferte_bestand_traegt_die_vier_
    marker` und `test_alle_vier_alt_records_waeren_beim_heutigen_gate_
    allein_nicht_mehr_gesperrt` kaputt gemacht (die vergleichen gegen den
    TATSÄCHLICH markierten Bestand, nicht gegen den Replay).
  - **Zweites Testdaten-Drift-Muster** (`scripts/proactive_watcher.py::
    erkenne_testdaten_drift`, `_ERWARTET_LISTE_DEF`/`_ERWARTET_VERGLEICH`):
    ein `assert X == ERWARTETE_Y` (optional `sorted(...)`-gewrappt) gegen
    eine als Liste/Tupel definierte `ERWARTET*`-Konstante. Bewusst NICHT an
    eine Produktionsdaten-Ladezeile im selben Fenster gekoppelt (anders als
    das Längen-Muster) — der reale Fall lädt die Historie über eine
    pytest-Fixture (`replay`), ein Zeilen-Fenster sähe diesen Zusammenhang
    nie. Die `ERWARTET*`-Namenskonvention selbst (bereits im Repo etabliert:
    `ERWARTETE_MARKIERUNGEN`, `ERWARTETE_FAELLE`, `ERWARTETE_SECRETS`) ist
    das Signal. Live-Kalibrierung: findet `ERWARTETE_FAELLE` (test_episoden_
    split_marker.py) und `ERWARTETE_MARKIERUNGEN` (test_sammlungs_
    schutz.py) — keine neuen Fehlalarme bei den bestehenden `len(...)`-
    Fällen (getrennter Codepfad, eigene Tests).
  - **Phase-2-Push-Unterdrückung** (`scripts/proactive_fixer.py::soll_
    push_unterdruecken`): Diagnose vom 21./22.09. fand zwei fast wortgleiche
    Pushes derselben Kette binnen 32 Sekunden (Phase 1 meldet 3 Self-Merge-
    Kandidaten, Phase 2 bestätigt dieselben 3 nur als „kein Fix möglich" —
    keine neue Information). Unterdrückt NUR, wenn kein einziger Draft-PR
    entstand UND die Phase-2-„kein Fix"-Zahl exakt der Phase-1-„Self-Merge-
    Kandidat"-Zahl entspricht; bei jeder Abweichung (auch scheinbar
    unplausiblen, z. B. durch `MAX_FIXES_PRO_LAUF` liegen gebliebene Funde)
    wird NICHT unterdrückt — sichere Richtung wie überall in diesem Modul.
  Revert = alle drei Änderungen einzeln zurücknehmen; kein Datenstand
  betroffen (reine Test-/Detektor-/Push-Logik), kein Score/Gate/
  Auswertungscode berührt.
- **2026-09-22 — Mittagslauf-Cron verschoben 17:00 UTC → 12:00 UTC**
  (`.github/workflows/midday_report_refresh.yml`). Diagnose desselben Tages
  (rein lesend, s. o.): alle 8 bisherigen Läufe starteten real 2h23min–
  3h44min NACH ihrem 17:00-UTC-Ziel (19:23–20:44 UTC), ausnahmslos — Karte
  zeigte deshalb am Nachmittag noch den nächtlichen Stand. Mit demselben
  Verzögerungsmuster landet 12:00 UTC real zwischen ~14:00 und ~16:00 UTC —
  weiterhin innerhalb der NYSE-Sitzung (13:30–20:00 UTC) und nach
  Xetra-Schluss. Workflow-Kommentar entsprechend aktualisiert (nennt jetzt
  das beobachtete Verzögerungsmuster, nicht nur die Cron-Zeit). Zusätzlich
  den bisher inkonsistenten Frontend-Hinweistext (`docs/index.html`,
  Sitzungs-Blockiert-Banner: „nächste automatische Mittagslauf (~17:00
  UTC)") auf 12:00 UTC nachgezogen, samt zugehörigem Test
  (`tests/test_recalc_sitzungs_check.py::test_blockierter_zeitpunkt_
  ruft_ensuretoken_nicht_auf`). **Bewusst NICHT geändert:** REPORT_ONLY-
  Logik, daily.yml, Sitzungs-Gate, `_lastExpectedRun`-Logik in
  `docs/index.html` (betrifft ausschließlich den 22:45-UTC-Abendlauf,
  cron-unabhängig von diesem Workflow). Mutationsprobe: Cron-Wert manuell
  auf den alten Stand zurückgesetzt — kein Struktur-Test schlägt an
  (kein Test prüft den exakten Cron-Wert, nur Struktur/Differenz zu
  daily.yml); die Banner-Text-Inkonsistenz wird dagegen vom angepassten
  Test gefangen. Revert = Cron-Zeile, Workflow-Kommentar,
  `docs/index.html`-Textzeile und Test-Assertion einzeln zurücknehmen;
  kein Datenstand, kein Score/Gate/Auswertungscode berührt.
- **2026-09-22 — Testfehler `_fmt_r()` in `tests/test_r_werte_anzeige.py`
  behoben (Vorzeichen-Rundungsfehler, KEIN Produktionscode-Bug).** CI auf
  PR #142 wurde rot, unabhängig von dessen eigentlichem Inhalt: die Testdaten
  waren durch zwei nach PR #141 gemergte `[skip ci]`-Datencommits gewachsen
  (n=97→125 auswertbare Fälle), wodurch `avg_basis` erstmals knapp negativ
  wurde (`-0,00348`), aber auf zwei Nachkommastellen zu `0,00` rundet.
  **Root Cause:** die produktive JS-Funktion `fmtR()` (`docs/index.html`)
  nutzt bewusst `Intl.NumberFormat`s `signDisplay: 'exceptZero'` — zeigt KEIN
  Vorzeichen, wenn der GERUNDETE Anzeigewert Null ist (bestätigt per Node:
  `(-0.00348).toLocaleString(..., {signDisplay:'exceptZero'})` → `"0,00"`,
  kein Minus). Der unabhängige Python-Nachrechner `_fmt_r()` im Test bildete
  das nicht nach — er entschied das Vorzeichen anhand des ROHWERTS
  (`n > 0`/`else "-"`), nicht des gerundeten Werts, und erwartete deshalb
  fälschlich `"-0,00 R"`. **Fix:** `_fmt_r()` rundet jetzt zuerst
  (`round(n, 2)`) und entscheidet das Vorzeichen anhand des gerundeten
  Werts — bildet damit exakt nach, was die echte JS-Funktion tut. Mutations-
  probe: alte `_fmt_r()`-Fassung wiederhergestellt → derselbe Fehlschlag wie
  in CI reproduziert; neue Fassung → grün. Volle Suite: 1610 passed. **Bewusst
  NICHT geändert:** `fmtR()`/`rWerteHtml()` selbst (produktiv korrekt, keine
  Änderung nötig), keine Score-/Gate-/Sammlungslogik. Revert = nur die
  `_fmt_r()`-Funktion im Test zurücknehmen.

- **2026-09-23 — NEM (US) als neuer Stale-Market-Replay-Treffer ergänzt
  (`tests/test_sammlungs_schutz.py::ERWARTETE_REPLAY_TREFFER`).** CI auf
  PR #144 (Ersatzbank/Nachrücker, separater PR) war rot — durch einen davon
  unabhängigen, echten neuen Vorfall: `finde_stale_records()` findet in der
  Nacht vom 22./23.09.2026 einen neuen Kalendertag-Rückstand ≥2 für NEM
  (US, Lauf `2026-09-23T00:55:39Z`), noch nicht in der hartkodierten
  Erwartungsliste — dieselbe Klasse Testdaten-Drift wie AOF.DE (PR #141),
  nur ein neuer Vorfall. Verifiziert per `git fetch --unshallow` + direktem
  Aufruf von `mark_stale_market_records.finde_stale_records()` gegen die
  volle committete Historie (135 Reports/116 Sammlungs-Stände) — nicht
  geraten, dieselbe Sorgfalt wie beim AOF.DE-Fund. **Fix:** NEM in
  `ERWARTETE_REPLAY_TREFFER` ergänzt (NICHT in `ERWARTETE_MARKIERUNGEN` —
  dafür fehlt weiterhin der manuelle `--live`-Marker-Lauf, eine bewusste
  Easy-Entscheidung, keine automatische Folge). Volle Suite: 1610 passed.
  **Bewusst NICHT geändert:** `mark_stale_market_records.py` selbst, das
  Sammlungs-Gate, `ERWARTETE_MARKIERUNGEN`, `data/forward_collection.json`
  (kein `--live`-Lauf). Revert = NEM-Zeile aus `ERWARTETE_REPLAY_TREFFER`
  zurücknehmen.

- **2026-09-23 — Ersatzbank/Nachrücker-Funktion (Auftrag, berührt die rote
  Linie: Episoden-Anlage-Logik).** Easy-Entscheidung: nachrückende Kandidaten
  (Top-5-Titel scheidet live durch Zone/Invalidierung aus, #118) bekommen
  SOFORT eine echte Episode wie ein normaler Top-5-Kandidat, markiert mit
  `in_session_creation`. Speicherung: Top-8 statt Top-5 pro Markt.

  **Rückfrage vor der Umsetzung (Auftrags-GRENZE: „falls unklar, STOPP und
  Rückfrage").** Zwei Punkte geklärt, BEVOR Code geändert wurde:
  1. **PRU-Guard (#112) vs. Platz 6-8** — recherchiert, NICHT geraten: der
     `target_exceeded`/`target_ext_exceeded`-Filter
     (`build_candidate(exclude_target_reached=True)`) läuft in `_scan_market()`
     über das GESAMTE Marktuniversum, VOR Sortierung und TOP_N-Kappung
     (`elliott_pipeline.py`, Zeile ~1956 vor diesem Auftrag). Platz 6-8 sind
     also bereits heute genauso PRU-Guard-geschützt wie Platz 1-5 — keine
     Ambiguität, keine Rückfrage nötig.
  2. **„Sofort eine echte Episode anlegen" — technischer Trigger.** Die
     bestehende Live-Kurs-Anzeige (#118) ist laut eigenem Kommentar bewusst
     NUR Anzeige („Score/Ranking/#112-Filter … werden das erst beim NÄCHSTEN
     Lauf nachziehen") — es gibt KEINEN Mechanismus, mit dem das Frontend
     einen echten Schreibvorgang in `forward_collection.json` auslöst.
     Rückfrage gestellt (AskUserQuestion), Easy hat entschieden: die echte
     Episode entsteht beim NÄCHSTEN regulären Batch-Lauf (kein neuer
     Live-Trigger vom Frontend aus) — das Frontend zeigt bis dahin nur eine
     reine Live-Vorschau.

  **Backend (`config.py`, `scripts/elliott_pipeline.py`,
  `scripts/forward_collection.py`):**
  - `config.TOP_N_STORED = 8` NEU, `config.TOP_N = 5` unverändert (sichtbar/
    episode-fähig/großer Grad).
  - `build_market()`: `top_stored = candidates[:TOP_N_STORED]`,
    `top = top_stored[:TOP_N]` — `higher_degree`-Wochen-Fetch (echter
    Netzabruf) bleibt AUSSCHLIESSLICH für `top` (5); die Ersatzbank (Platz
    6-8) bekommt `higher_degree = None` OHNE eigenen Fetch (GRENZEN: kein
    neuer Datenabruf — belegt per Spy-Test, der Fetcher-Aufrufe zählt).
    `market["candidates"]` trägt jetzt `top_stored` (bis zu 8); `diag.
    top_count` zählt entsprechend mit, NEUES additives `diag.visible_count`
    nennt weiterhin die sichtbare Zahl (5).
  - `forward_collection.update_forward_collection()`: die Anlage-/
    Verlängerungs-Schleife liest jetzt explizit `market["candidates"]
    [:config.TOP_N]` statt der vollen (jetzt bis zu 8 Einträge langen) Liste
    — sonst hätte JEDER Batch-Lauf Episoden für die Ersatzbank angelegt, was
    dem „Ersatzbank, nicht standardmäßig episode-fähig"-Entwurf widersprochen
    hätte. Ein Nachrücker wird episode-fähig GENAU dann, wenn er durch das
    unveränderte Ranking selbst in die ersten TOP_N rutscht (kein neuer
    Code-Pfad — belegt in `tests/test_forward_collection.py::
    test_nachruecker_wird_episode_faehig_sobald_er_selbst_top5_ist`).
  - `in_session.py` NICHT verändert: `markiere_neue_records()` (Teil B, die
    bestehende laufende Markierung) fasst jede in einem Lauf angelegte
    Episode an, unabhängig vom Anlass — ein Nachrücker, der mitten in der
    Sitzung selbst in die sichtbaren Top-5 rutscht, wird dadurch automatisch
    `in_session_creation`-markiert, OHNE neuen Marker-Code (belegt in
    `tests/test_in_session_creation.py::
    test_nachruecker_episode_wird_in_session_markiert_ohne_neuen_code`).

  **Frontend (`docs/index.html`):** rein additive Live-Vorschau, KEINE
  Berührung von Score/Ranking/#112-Filter (Muster aus der #118-Anzeige
  übernommen, dieselbe `_liveOutdatedStatus()`-Funktion, nicht neu erfunden).
  - `_effectiveVisible(market)`: reine Funktion — filtert `market.candidates`
    (bis zu 8) nach `_liveOutdatedByTicker` (Live-Status je Ticker, dieselbe
    Klassifikation wie #118: reached/over/inval) und nimmt die ersten
    `VISIBLE_TOP_N` (5) der übrig gebliebenen. KEIN eigener Zwischenspeicher,
    der „hängen bleiben" könnte — Reversibilität (Auftrag Punkt 3) folgt
    daraus von selbst: erholt sich ein Live-Kurs, taucht der ursprüngliche
    Kandidat beim nächsten Aufruf automatisch wieder auf.
  - `renderMarket()` rendert die sichtbaren Karten aus `_effectiveVisible()`
    (Neu-Nummerierung ergibt sich aus der Listenposition) + eine kompakte
    „Ersatzbank"-Sektion (`_benchHtml`/`_benchRow`) für den Rest — bewusst
    KEIN zweiter voller Kartenaufbau.
  - Live-Polling (`startQuotePolls`) erweitert von `.card[data-ticker]` auf
    `[data-live-poll][data-ticker]` — deckt jetzt auch Ersatzbank-Zeilen ab.
    Nötig für Punkt 3 (Reversibilität): eine zuvor sichtbare, live
    ausgeschiedene Karte MUSS weiter Live-Ticks bekommen, sonst könnte eine
    Erholung nie erkannt werden.
  - `_setLiveOutdated()` liest die Schwellen jetzt vom TOP-Element
    (`data-zl/zh/inv` direkt auf `card()`/`_benchRow()`) statt nur vom
    inneren `[data-live-outdated]`-Div (das die Ersatzbank nicht hat),
    aktualisiert `_liveOutdatedByTicker` und stößt bei einer ÄNDERUNG
    `_maybeReflow()` an (Re-Render nur wenn sich die sichtbare Menge
    tatsächlich ändert — kein Reflow bei jedem 15-s-Tick ohne Anlass).
  - Punkt 5 (Episode bleibt bestehen, auch wenn der Nachrücker vor Reifung
    wieder verschwindet): braucht KEINEN Code — folgt direkt aus Punkt 2
    (Episode entsteht ohnehin erst am nächsten Batch-Lauf, nie live) UND aus
    der bestehenden, unveränderten „nichts heilen"-Invariante der Sammlung
    (MET/D/PRU-Prinzip, s. `in_session.py`-Kopf).

  **Tests:** `tests/test_schema.py` (maxItems/Ersatzbank-higher_degree-None/
  Spy-Test „kein zusätzlicher Fetch"), `tests/test_forward_collection.py`
  (Ersatzbank ohne Episode, Regression normale Top-5, Nachrücker-Episode),
  `tests/test_in_session_creation.py` (Nachrücker + in_session_creation
  End-to-End), `tests/test_ersatzbank_nachruecker.py` (NEU — echter
  ADBE-04.09.-Fall als Wert-Test, Reversibilität, mehrfaches Ausscheiden
  am selben Tag, Quellcode-Abgleich GRENZEN). Mutationsprobe:
  `_effectiveVisible()` auf „erste 5, ohne Live-Filter" zurückgesetzt → 7 der
  11 neuen Frontend-Tests schlagen fehl (belegt, dass sie wirklich prüfen).
  Volle Suite: 1627 passed.

  **Guardian-Zweitblick:** zwingend (rote Linie) — s. PR-Beschreibung für das
  Urteil. Draft-PR, KEIN Self-Merge — Entscheidung bleibt bei Easy.

  Revert = Backend- und Frontend-Änderungen einzeln zurücknehmen (in der
  Reihenfolge Frontend → forward_collection → elliott_pipeline → config,
  da jede Stufe auf der vorigen aufbaut); kein Datenstand wird ungültig,
  Score/Ranking/Auswertungscode unberührt.

- **2026-09-26 — Sieben neue Stale-Market-Replay-Treffer ergänzt**
  (`tests/test_sammlungs_schutz.py::ERWARTETE_REPLAY_TREFFER`): STM.DE,
  AMZN, DELL, ADM, GILD, TXN, VNA.DE. CI auf PR #146 (Push-Kurzform,
  separater PR) war rot — durch mehrere davon unabhängige, echte neue
  Vorfälle in den Nächten vom 23.–26.09.2026: `finde_stale_records()`
  findet neue Kalendertag-Rückstände (STM.DE/AMZN/DELL/ADM: Rückstand 2;
  GILD/TXN/VNA.DE: Rückstand 1, gleiches Muster wie die historischen
  ADS.DE/MTX.DE/G1A.DE-Einträge) — dieselbe Klasse Testdaten-Drift wie
  AOF.DE (PR #141) und NEM (PR #145), diesmal mehrere Vorfälle auf einmal.
  Verifiziert per direktem Aufruf von `finde_stale_records()` gegen die
  volle committete Historie (141 Reports/119 Sammlungs-Stände, Repo nicht
  flach) — nicht geraten. **Fix:** alle sieben in `ERWARTETE_REPLAY_TREFFER`
  ergänzt (NICHT in `ERWARTETE_MARKIERUNGEN` — dafür fehlt weiterhin der
  manuelle `--live`-Marker-Lauf, eine bewusste Easy-Entscheidung). Volle
  Suite: 1627 passed. **Bewusst NICHT geändert:**
  `mark_stale_market_records.py` selbst, das Sammlungs-Gate,
  `ERWARTETE_MARKIERUNGEN`, `data/forward_collection.json` (kein
  `--live`-Lauf). Revert = die sieben neuen Zeilen aus
  `ERWARTETE_REPLAY_TREFFER` zurücknehmen.

- **2026-09-26 — Push-Kurzform für proactive_watcher/proactive_fixer**
  (reine Format-/Text-Änderung, keine Erkennungs-/Fix-Logik berührt).
  ANLASS: die Push-Meldungen trugen bisher `tagesbericht()`s/
  `gesamtbericht()`s vollen technischen Text (Dateipfade, Zeilennummern,
  Code-Zitate aus `Fund.beschreibung`) — im Alltag unlesbar. Bestehende
  Push-Stile im Projekt (`health_check.push_body`: „kurz und
  handlungsorientiert"; fester `"Elliott: ..."`-Titel + kompakter Body)
  waren das Vorbild.
  - **`proactive_watcher.py`:** neue `push_kurzform(funde)` — EINE
    alltagssprachliche Zeile mit Emoji, Gesamtzahl, Kosmetik-/Wichtig-Split
    und Kategorien-Aufschlüsselung, OHNE Dateipfade/Zeilen/Code. Wert-Test
    mit der Form der 7 echten Funde vom 26.09.2026 (7× `testdaten_drift`,
    alle ohne rote Linie) ergibt: `"🔍 Wächter: 7 Fund(e) — 7
    Kosmetik-Kandidat(en), 0 wichtig — 7× Testdaten veraltet"` — bewusst als
    KONSTRUIERTE Liste getestet, nicht per Live-Scan-Zahl (sonst wäre der
    Wächter-Test selbst testdaten-drift-anfällig, s. bestehender Kommentar
    bei `test_scan_repo_laeuft_ohne_fehler_gegen_den_echten_baum`).
  - **Kategorie-Mapping** (`KATEGORIE_ALLTAGSSPRACHE`, Auftrag Punkt 4):
    `testdaten_drift` → „Testdaten veraltet", `key_exposure` →
    „Sicherheits-Hinweis", `veraltete_doku` → „Text veraltet",
    `fehlende_registry` → „Dokumentation fehlt", zusätzlich
    `struktur_inkonsistenz` → „Unstimmigkeit im Code" (im Auftrag nicht
    vorgegeben, hier ergänzt — einzige der 5 Klassen ohne Beispieltext).
  - **`proactive_fixer.py`:** neue `push_kurzform(ergebnisse)` — zählt
    ausschließlich `STATUS_WARTET_AUF_EASY` (= tatsächlich entstandene
    Draft-PRs): `"🔧 Wächter-Fix: N PR(s) warten auf dich"` bzw. `"🔧
    Wächter: nichts zu fixen"` (auch wenn es Rote-Linie-/Kein-Fix-Funde gab
    — die stehen im Job-Summary, nicht im Push).
  - **Vollständige technische Details ziehen um** (Auftrag Punkt 3): NEUE
    `proactive_watcher.schreibe_job_summary(text)` schreibt additiv
    (zusätzlich zu `print(bericht)`, nicht statt dessen) in
    `$GITHUB_STEP_SUMMARY` — fail-soft, wenn die Variable fehlt (z. B.
    lokaler Lauf). `proactive_fixer.py` nutzt dieselbe Funktion (`pw.
    schreibe_job_summary`, keine Kopie). Bei tatsächlichen Fix-Kandidaten
    (`STATUS_WARTET_AUF_EASY`) stehen die vollen Details zusätzlich
    unverändert im PR-Text selbst (`wende_fix_an_und_erstelle_pr` — dort
    bereits vor diesem Auftrag vorhanden, nicht neu).
  - **`GITHUB_STEP_SUMMARY`** in `tests/conftest.py::NEUTRALE_UMGEBUNG`
    ergänzt (dieselbe Isolations-Regel wie bei `GITHUB_REF` — sonst könnte
    ein Test versehentlich in die echte Job-Summary-Datei des Läufers
    schreiben; von `tests/test_umgebungs_isolation.py` erzwungen, dort
    zunächst zu Recht rot geworden und hier gefixt).
  - **Bewusst NICHT geändert:** `tagesbericht()`/`gesamtbericht()`/
    `phase2_bericht()` selbst (bleiben die volle technische Quelle für
    Job-Summary + PR-Text), `entscheide()`/die Fünf-Klassen-Erkennung/
    `beruehrt_rote_linie()` (Erkennungs-/Fix-Logik und rote-Linie-
    Klassifikation unberührt, wie beauftragt), `soll_push_unterdruecken()`.
  - Mutationsprobe: Sortierkriterium der Kategorien-Aufschlüsselung
    (häufigste zuerst, bei Gleichstand alphabetisch) testweise auf
    unsortierte dict-Reihenfolge zurückgesetzt → Test schlägt fehl;
    wiederhergestellt → grün.
  - Volle Suite: 1640 passed (ein unabhängiger, vorbestehender
    Testdaten-Drift-Fund — sieben neue Stale-Market-Fälle in
    `test_sammlungs_schutz.py`, u. a. STM.DE — wurde per Stash-Probe isoliert
    bestätigt und bleibt außerhalb der GRENZEN dieses PRs).
  Revert = `push_kurzform()`/`schreibe_job_summary()` in beiden Skripten,
  die `main()`-Anpassungen und den `NEUTRALE_UMGEBUNG`-Eintrag einzeln
  zurücknehmen; kein Datenstand betroffen, keine Erkennungs-/Fix-Logik
  berührt.
- **2026-09-26 — Intraday-MFE/MAE (`mfe_high_10d`/`mae_low_10d`): zwei NEUE,
  additive Mess-Felder auf Tages-High/Low-Basis.** ANLASS: `max_gain_10d`/
  `max_drawdown_10d` (und die daraus abgeleiteten `r_erreicht_*`) sind
  bislang Close-to-Close berechnet — ein Intraday-Ausschlag, der innerhalb
  eines Tages Ziel-/Invalidierungszone berührt und sich bis Handelsschluss
  wieder zurückzieht, bleibt darin unsichtbar. **STEHENDE REGEL beachtet
  (Eingefrorene-Dimensionen):** `max_gain_10d`/`max_drawdown_10d`/
  `r_erreicht_*` bleiben byte-identisch Close-basiert — KEINE Umdefinition,
  reine NEUE Felder daneben.
  - **Quelle:** High/Low liefen bereits durch denselben yfinance-/Twelve-
    Data-/Alpha-Vantage-Download wie Close (`_extract_bars`, seit dem
    ATR-Auftrag 23.08.2026), wurden bisher nur für `atr14()` genutzt und
    danach verworfen. Diagnose vom 26.09.2026 bestätigt: **kein Extra-Call,
    keine zweite Quelle** — reines Durchreichen der bereits vorhandenen,
    bar-genau ausgerichteten Reihen. Neu additiv auf `FetchOutcome`
    (`highs`/`lows`, Muster wie `volumes`) und `hilo_sink`/`hilo_data`
    (Muster wie `volume_sink`) bis `update_forward_collection()`
    durchgereicht.
  - **Berechnung** (`forward_collection.mature_record()`, unmittelbar neben
    `max_gain_10d`/`max_drawdown_10d`): `mfe_high_10d` = höchstes Tages-High,
    `mae_low_10d` = tiefstes Tages-Low über dieselben bis zu `HORIZON_DAYS`
    gültigen Handelstage, relativ zu `entry_close` (%). Fail-soft wie beim
    Volumen: ein einzelner fehlender Tages-Wert (`None`) wird NUR für den
    betroffenen Tag ausgelassen; fehlt die Spalte GANZ (offline/synthetisch/
    Quelle ohne High/Low), bleiben beide Felder `None`.
  - **Geltungsbereich (Auftrags-Entscheidung Easy):** betrifft NUR ab diesem
    Merge NEU angelegte/laufende Episoden. **Kein Backfill in diesem PR** —
    bereits erfasste, noch nicht gereifte Episoden (z. B. ADM@23.09.) bleiben
    zunächst ohne die Felder; ein Backfill ist rückwirkend möglich (Yahoo
    liefert Tages-High/Low über die vollen `config.DATA_PERIOD` = 2 Jahre,
    nichts geht dabei verloren), aber eine separate Easy-Entscheidung nach
    demselben Muster wie `scripts/backfill_r_multiple.py`.
  - **`evaluate.FROZEN_FIELDS` bewusst NICHT geändert** — die neuen Felder
    fließen nicht automatisch in die Registry-Auswertung ein.
  - Mutationsproben (alle bestätigt: mutiert → mind. ein Test rot,
    zurückgesetzt → wieder grün): (1) `max(...)` → `min(...)` in der
    MFE-Berechnung, (2) Index-Zuordnung der High/Low-Werte auf die
    laufende Anzahl gültiger Paare statt die rohe Tages-Position
    umgestellt (simuliert exakt die historische Datums-/Index-Versatz-
    Fehlerklasse aus #51 — ein reiner Off-by-eins-Shift verändert `max()`
    NICHT zuverlässig, der Testaufbau platziert den Sentinel-Wert deshalb
    auf der letzten rohen Fensterposition, die ein sequenzieller Index nie
    erreicht), (3) Vorzeichen-Fehler in `mae_low_10d` (`entry - min_low`
    statt `min_low - entry`).
  - Volle Suite: 1652 passed (11 neue Tests: 5 Wert-Tests in
    `tests/test_mfe_mae_intraday.py`, 6 Verdrahtungs-Tests in
    `tests/test_mfe_mae_pipeline_wiring.py`).
  Revert = `mfe_high_10d`/`mae_low_10d` aus `mature_record()`/`_new_record()`,
  `highs`/`lows` aus `FetchOutcome`, `hilo_sink`/`hilo_data`-Parameter aus
  `_scan_market()`/`build_market()`/`build_report()`/
  `update_forward_collection()`/`main()` sowie die beiden neuen Testdateien
  einzeln zurücknehmen; rein additiv, kein bestehendes Feld/Verhalten
  geändert, kein Datenstand betroffen.
- **2026-09-27 — Proaktiver Wächter (#138): 6. Fehlerklasse `fremde_datenquelle`
  (reine Beobachtungs-Meldung, kein Fehler/Block, kein Self-Merge).** ANLASS:
  Diagnose vom 26.09.2026 bestätigte, dass `data_source` (yfinance/
  twelvedata_fallback/alphavantage_fallback) je Kandidat in `report.json`
  gesetzt wird, aber in KEINEM der 12 committeten Stände seit Einführung der
  Fallbacks (#134/#136, 20.09.2026) je bei einem TATSÄCHLICHEN Top-5/-8-
  Kandidaten `!= "yfinance"` war — der Twelve-Data-Fallback (US) zieht
  praktisch nie (Free-Tier-Limit), der Alpha-Vantage-Fallback (DE) zieht
  regelmäßig (KCO.DE/HAB.DE), aber beide erzeugen bis heute nie ein gültiges
  Elliott-Setup. Auftrag: NUR die Meldung bauen — die OHLC→Pivot→Ranking-
  Konsistenzprüfung selbst kommt erst, WENN dieser Wächter tatsächlich
  anschlägt, nicht vorher.
  - Neuer Detektor `erkenne_nicht_yfinance_datenquelle(report, dateiname)`
    (scripts/proactive_watcher.py) — anders als die fünf bestehenden
    Detektoren KEIN Quellcode-Scan, sondern liest den zuletzt committeten
    Lauf-Stand `data/report.json` direkt (in `scan_repo()` neu eingebunden,
    fail-soft bei fehlender Datei/kaputtem JSON/unerwarteter Struktur).
  - Prüfung bewusst `!= "yfinance"`, NICHT gegen eine feste Quellen-Liste —
    eine künftige dritte Fallback-Quelle löst denselben Fund aus, ohne den
    Detektor anfassen zu müssen (per Test mit einer erfundenen dritten
    Quelle `polygon_fallback` belegt).
  - Klassifikation folgt der bestehenden Ausnahme-freien Regel (Fund landet
    unter `data/report.json`, kein Eintrag in `ROTE_LINIE_PFADE`/
    `SICHERE_PFADE_PRAEFIXE` → Default-Fall greift → `rote_linie=True`,
    Draft-PR/Easy-only wie alle Klassen außer `key_exposure`). Kein Eintrag
    in `proactive_fixer.FIX_GENERATOREN` — Phase 2 behandelt eine unbekannte
    Klasse ohnehin bereits als `STATUS_KEIN_FIX_MOEGLICH` (reine Meldung,
    kein automatischer Fix-Versuch, kein Self-Merge — seit 21.09.2026 mergt
    Phase 2 ohnehin nie selbst), deshalb dort unverändert.
  - `KATEGORIE_ALLTAGSSPRACHE["fremde_datenquelle"] = "Datenquelle
    ungewöhnlich"` für die Push-Kurzform ergänzt.
  - Sichtbarkeit ab dem ERSTEN echten Auftreten (Auftrags-Kriterium 1): der
    Wächter läuft nach jedem Daily-/Midday-Lauf gegen den frisch committeten
    `data/report.json`-Stand — kein rückwirkender Scan nötig.
  - Tests (`tests/test_proactive_watcher.py`): Wert-Tests inkl. des
    zentralen Auftrags-Tests (synthetischer Kandidat mit `data_source=
    "alphavantage_fallback"` löst genau einen Fund aus), Generik-Test mit
    erfundener dritter Quelle, Negativ-Fälle (yfinance, fehlendes Feld,
    kaputte Struktur), Markt-Abdeckung (US+DE), Orchestrator-Integration
    über eine isolierte `tmp_path`-Kopie von `report.json` (nicht den echten
    Baum — der hat aktuell keinen solchen Kandidaten). Drei Mutationsproben
    bestätigt (feste Quellen-Liste statt `!= "yfinance"`; Bedingung
    invertiert; nur ein Markt statt beider durchsucht) — alle von den neuen
    Tests gefangen. Volle Suite: 1661 passed (9 neue Tests).
  Revert = `erkenne_nicht_yfinance_datenquelle()`, `KLASSE_FREMDE_DATENQUELLE`,
  den `KATEGORIE_ALLTAGSSPRACHE`-Eintrag und die `scan_repo()`-Erweiterung aus
  `scripts/proactive_watcher.py` sowie die neuen Tests einzeln zurücknehmen;
  reine Beobachtungs-Meldung, kein bestehendes Feld/Verhalten geändert, kein
  Datenstand betroffen.
- **2026-09-27 — Proaktiver Wächter (#138): 7. Fehlerklasse `handover_luecke`
  (reine Beobachtungs-Meldung, kein Fehler/Block, kein Self-Merge).** ANLASS:
  `SESSION_HANDOVER.md` fiel zweimal in kurzer Folge hinter `main` zurück
  (#128–#148, dann #150–#151), obwohl die eigene Pflegeregel im Dokument
  "wird bei JEDEM Merge im selben PR aktualisiert" vorschreibt — beide
  Lücken wurden bisher nur per manuellem Realitätscheck gefunden, teils
  erst nach mehreren Tagen.
  - Neuer Detektor `erkenne_handover_luecke(repo_root)`
    (scripts/proactive_watcher.py) — liest `git log --first-parent` auf
    main, extrahiert PR-Nummern aus BEIDEN im Repo vorkommenden Commit-
    Formaten (echter Merge-Commit `^Merge pull request #(\d+)`, Squash-
    Commit mit `\(#(\d+)\)$`-Suffix — beide kommen parallel vor, siehe
    Diagnose 27.09.2026) und vergleicht sie gegen alle `#<Nummer>`-
    Erwähnungen in `SESSION_HANDOVER.md`.
  - WIDERSPRUCH ZUR AUFTRAGS-ANNAHME gemeldet statt umgangen: eine
    vollständige Auswertung (nicht nur die Stichprobe der letzten ~25
    Commits) zeigte einen VIERTEN Commit-Typ neben den drei genannten
    (Merge-Commit, Squash-Suffix, `github-actions[bot]`-Datencommit) —
    direkte PR-lose Pushes von `easywebb911` (manuelle Datei-Updates,
    der initiale "Initial commit", 44 von 399 First-Parent-Commits). Ändert
    nichts an der Umsetzung: da nur die zwei PR-tragenden Muster überhaupt
    eine Nummer liefern, braucht dieser vierte Typ (wie der Bot-Commit)
    keine explizite Ausschlussliste — er erzeugt schlicht kein Regex-Match.
  - MUTATIONSPROBE DECKTE EINEN FEHLERHAFTEN FAIL-SOFT-GUARD AUF UND FÜHRTE
    ZUR KORREKTUR: eine erste Fassung hatte einen Guard "0 extrahierte
    PR-Nummern → keine Funde" mit der Begründung, das verhindere Fehl-Funde
    bei einem Shallow-Checkout. Die Mutationsprobe (Guard entfernt) zeigte:
    kein Test schlug fehl, der Guard war wirkungslos (`main_prs -
    erwaehnte_prs` ist bei leerer `main_prs` mathematisch immer leer, mit
    oder ohne Guard — ein Shallow-Checkout kann mit dieser
    Subtraktionsrichtung nur zu übersehenen, nie zu erfundenen Funden
    führen). Guard entfernt, Kommentar korrigiert, statt die falsche
    Begründung stehen zu lassen. Die eigentliche Absicherung bleibt
    `fetch-depth: 0` im Checkout-Schritt von `proactive_watcher.yml`
    (vorher `fetch-depth: 1`-Default, hätte die volle Historie ohnehin
    nicht gesehen).
  - Klassifikation: `betroffene_dateien=["SESSION_HANDOVER.md"]` endet auf
    `.md` → `SICHERE_DATEIEN_SUFFIXE` greift → `rote_linie=False` — ein
    echter Fund dieser Klasse ist (wie bei den bisherigen reinen
    Doku-Realitätschecks #149/#152) ein Self-Merge-Kandidat, kein
    Draft-PR-Fall.
  - Prüfzeitpunkt: KEIN neuer Cron — der Detektor läuft über die bestehende
    `scan_repo()`-Einbindung automatisch bei JEDEM Wächter-Lauf (nach jedem
    erfolgreichen Daily-Lauf), nicht erst wöchentlich im Wartungs-Cron.
    Begründung: beide realen Lücken blieben mehrere Tage unbemerkt — der
    tägliche Rhythmus des bestehenden Wächters deckt das deutlich schneller
    ab als eine wöchentliche Prüfung, ohne zusätzliche Infrastruktur.
  - `KATEGORIE_ALLTAGSSPRACHE["handover_luecke"] = "Handover veraltet"` für
    die Push-Kurzform ergänzt.
  - Tests (`tests/test_proactive_watcher.py`): zentraler Test mit
    synthetischer Git-Historie (beide Commit-Formate + ein Bot-Datencommit
    + eine echte, im Handover unerwähnte Lücke) — bewusst so aufgebaut, dass
    NUR eine der beiden fehlenden PRs im Handover erwähnt wird (sonst bliebe
    eine kaputte Formaterkennung unsichtbar, siehe Mutationsprobe), Negativ-
    Fälle (vollständig erwähnt, kein Git-Repo, kein Handover, leere
    PR-Extraktion), Determinismus-Test, `rote_linie`-Test,
    Orchestrator-Integration. Drei Mutationsproben bestätigt (Squash-Suffix-
    Erkennung deaktiviert; Differenz invertiert; Merge-Commit-Regex auf
    nie-treffend gesetzt) — alle von den Tests gefangen, Datei danach
    byte-identisch wiederhergestellt (`diff -q`). Volle Suite: 1669 passed
    (12 neue Tests).
  Revert = `erkenne_handover_luecke()`, `KLASSE_HANDOVER_LUECKE`, die beiden
  neuen Regexe, den `KATEGORIE_ALLTAGSSPRACHE`-Eintrag und die
  `scan_repo()`-Erweiterung aus `scripts/proactive_watcher.py`, `fetch-depth:
  0` aus `.github/workflows/proactive_watcher.yml` sowie die neuen Tests
  einzeln zurücknehmen; reine Beobachtungs-Meldung, kein bestehendes
  Feld/Verhalten geändert, kein Datenstand betroffen.

- **2026-09-29 — Fünf neue Stale-Market-Replay-Treffer ergänzt**
  (`tests/test_sammlungs_schutz.py::ERWARTETE_REPLAY_TREFFER`): INTC, MO, PM
  (US, Lauf 2026-09-29T02:18:01Z, Rückstand 1), CBK.DE, FPE3.DE (DE,
  derselbe Lauf, Rückstand 2). CI auf `main` war seit dem Montags-Lauf
  (#139, 29.09.2026) rot — der proaktive Wächter (#138) hatte den zugrunde
  liegenden fragilen Vergleich bereits generisch als `testdaten_drift`
  gemeldet (`tests/test_proactive_watcher.py`-Klasse, keine Aktion), jetzt
  hat sich das Muster (wie schon bei AOF.DE/PR #141, NEM/PR #145, den
  sieben vom 26.09./PR #147) in einem echten Testfehlschlag materialisiert.
  Verifiziert per direktem Aufruf von `finde_stale_records()` gegen die
  volle committete Historie (143 Reports/120 Sammlungs-Stände, Repo nicht
  flach) UND einzeln gegen die tatsächlichen Records in
  `data/forward_collection.json` geprüft (alle fünf per
  `created_utc`/`episode_id` dem Lauf zuordenbar, keiner trägt bereits
  einen `stale_market_suspect`-Marker — kein `--live`-Lauf seither). Kein
  sechster Treffer über die fünf hinaus (Historie war zum Prüfzeitpunkt
  aktuell, kein neuerer Daten-Commit seit dem Montags-Lauf). **Fix:** alle
  fünf in `ERWARTETE_REPLAY_TREFFER` ergänzt (NICHT in
  `ERWARTETE_MARKIERUNGEN` — dafür fehlt weiterhin der manuelle
  `--live`-Marker-Lauf, eine bewusste Easy-Entscheidung). Volle Suite: 1669
  passed. **Bewusst NICHT geändert:** `mark_stale_market_records.py`
  selbst, `in_session.py`, `filter_sensitivity_sammlung.py`, das
  Sammlungs-Gate, `ERWARTETE_MARKIERUNGEN`, `data/forward_collection.json`
  (kein `--live`-Lauf). Revert = die fünf neuen Zeilen aus
  `ERWARTETE_REPLAY_TREFFER` zurücknehmen.

- **2026-10-03 — Sechs neue Stale-Market-Replay-Treffer ergänzt**
  (`tests/test_sammlungs_schutz.py::ERWARTETE_REPLAY_TREFFER`): MSFT (US,
  Lauf 2026-09-30T01:33:52Z, Rückstand 1), VLO/MPC/IT (US, Lauf
  2026-10-01T01:34:32Z, Rückstand 1), VNA.DE (DE, derselbe Lauf, Rückstand
  2 — eine andere, spätere Episode als der VNA.DE-Eintrag vom 26.09.), DELL
  (US, Lauf 2026-10-02T01:48:50Z, Rückstand 1 — ebenfalls eine andere,
  spätere Episode als der DELL-Eintrag vom 25.09.). CI auf `main` war
  erneut rot — drittes Mal nach #141/#145 und #147/#155, gleiches Muster.
  Auftrag bat ausdrücklich zu prüfen, ob über den ursprünglich bekannten
  MSFT-Treffer hinaus weitere neue Treffer existieren — **ja, fünf
  weitere** (VLO/MPC/IT/VNA.DE/DELL), alle verifiziert per direktem Aufruf
  von `finde_stale_records()` gegen die volle committete Historie (151
  Reports/124 Sammlungs-Stände, Repo nicht flach) UND einzeln gegen die
  tatsächlichen Records in `data/forward_collection.json` geprüft (alle
  sechs per `created_utc`/`episode_id` ihrem jeweiligen Lauf zuordenbar,
  keiner trägt bereits einen `stale_market_suspect`-Marker). **Fix:** alle
  sechs in `ERWARTETE_REPLAY_TREFFER` ergänzt (NICHT in
  `ERWARTETE_MARKIERUNGEN`). Volle Suite: 1669 passed. **Bewusst NICHT
  geändert:** `mark_stale_market_records.py` selbst, `in_session.py`,
  `filter_sensitivity_sammlung.py`, das Sammlungs-Gate,
  `ERWARTETE_MARKIERUNGEN`, `data/forward_collection.json` (kein
  `--live`-Lauf). Siehe separate Diagnose (2026-10-03, Handover/Chat) zur
  Frage, ob dieser Test strukturell anders verankert werden sollte, damit
  künftige echte Treffer ihn nicht jedes Mal rot machen. Revert = die
  sechs neuen Zeilen aus `ERWARTETE_REPLAY_TREFFER` zurücknehmen.

- **2026-10-03 — Synthetische Fixture-Tests für `finde_stale_records()`
  ergänzt** (`tests/test_sammlungs_schutz.py`). ANLASS: die Funktion hatte
  bis dahin KEINE eigene Unit-Test-Abdeckung — die einzige Prüfung war der
  volle Replay gegen die echte, wachsende Historie
  (`test_der_replay_findet_die_bekannten_faelle`), die inzwischen dreimal
  (#141/#145, #147/#155, #159) wegen neuer realer Stale-Market-Vorfälle
  nachgezogen werden musste — nie wegen eines Algorithmus-Bugs. Vier neue
  Tests mit von Hand gebauter, literaler Mini-Historie (3 Läufe, 3 Ticker):
  ein echter Treffer (lag=1 bei einem NEU angelegten Record), ein
  Nicht-Treffer (lag=0), ein Grenzfall (Anfangsbestand mit lag=1 zählt NIE,
  da er kein "neu angelegter" Record ist — eigener, isolierter Test dafür)
  sowie ein Fail-Soft-Randfall (leere Eingabe). Zwei Mutationsproben
  bestätigt (Anfangsbestand-Sonderfall entfernt; `>=` zu `>` verschärft,
  Grenzfall-Treffer verschwindet) — beide von den neuen Tests gefangen,
  Datei danach byte-identisch wiederhergestellt (`diff -q`). **Bewusst
  NICHT geändert:** `mark_stale_market_records.py` selbst (reine Tests),
  `ERWARTETE_REPLAY_TREFFER` (unangetastet). Volle Suite: 1673 passed (4
  neue Tests). Revert = die vier neuen Testfunktionen und die
  `_SYNTH_*`-Hilfskonstanten/-Funktion aus `tests/test_sammlungs_schutz.py`
  zurücknehmen; reine Testdatei-Änderung, keine Produktionslogik, kein
  Datenstand betroffen.

- **2026-10-03 — Replay-Test auf Stichtag `2026-10-03T00:00:00Z`
  eingefroren** (`tests/test_sammlungs_schutz.py`, Vorbild #94: fester
  Anker statt wachsender Zahl). ANLASS: `test_der_replay_findet_die_
  bekannten_faelle` (Gleichheit `gefunden == ERWARTETE_REPLAY_TREFFER`)
  musste bisher 5× von Hand nachgezogen werden (#141/#145/#147/#155/#159),
  weil jeder neue echte Stale-Market-Vorfall main rot macht. Diagnose
  03.10.2026 (separater read-only-Strang): das ist strukturell garantiert
  (Ein-Tage-Versatz trifft `ab_lag=1`, ~78–100 % der Overnight-Läufe
  betroffen), kein Bug und kein neu wachsendes Problem.

  **Konsumenten vorher geprüft (gegrept):** `ERWARTETE_REPLAY_TREFFER`
  wird außerhalb von `tests/test_sammlungs_schutz.py` selbst nur
  NAMENTLICH erwähnt (Kommentar-Historie, `docs/validation_registry.md`,
  `SESSION_HANDOVER.md` Zeile 18 der Stand-Zusammenfassung) — kein anderer
  Test, kein Skript liest die Liste oder prüft ihre Länge. Einziger echter
  Konsument des Vergleichs ist der eine Assert in `test_der_replay_
  findet_die_bekannten_faelle`; `test_KKR_ist_dabei_...` nutzt die
  `replay`-Fixture direkt, nicht die Liste.

  **Zeitliches Ordnungsfeld:** `run_utc` (3. Tupel-Element, = der Lauf, der
  den Record anlegte, `scripts/mark_stale_market_records.py` Zeilen 16/126;
  Test-Zeile `t["run_utc"]` in der Comprehension).

  **Aktueller Replay-Stand vor der Änderung, direkt nachgerechnet** (Repo
  nicht flach, 151 Reports / 124 Sammlungs-Stände, `finde_stale_records()`
  gegen die volle committete Historie): **genau 24 Treffer**, identisch mit
  der bestehenden `ERWARTETE_REPLAY_TREFFER` — der Lauf in der Nacht zum
  03.10. hat KEINEN neuen Treffer erzeugt. FRAGILE ANNAHME damit NICHT
  verletzt, kein Mini-Stopp nötig.

  | Ticker | Markt | Lauf (`run_utc`) | Lag |
  |---|---|---|---|
  | ADS.DE | DE | 2026-07-30T22:45:00Z | 1 |
  | MTX.DE | DE | 2026-07-31T22:40:44Z | 1 |
  | G1A.DE | DE | 2026-07-31T22:40:44Z | 1 |
  | KKR | US | 2026-08-04T04:46:23Z | 2 |
  | AOF.DE | DE | 2026-09-22T01:09:47Z | 2 |
  | NEM | US | 2026-09-23T00:55:39Z | 2 |
  | STM.DE | DE | 2026-09-24T00:52:41Z | 2 |
  | AMZN | US | 2026-09-25T00:49:09Z | 2 |
  | DELL | US | 2026-09-25T00:49:09Z | 2 |
  | ADM | US | 2026-09-25T00:49:09Z | 2 |
  | GILD | US | 2026-09-26T00:52:46Z | 1 |
  | TXN | US | 2026-09-26T00:52:46Z | 1 |
  | VNA.DE | DE | 2026-09-26T00:52:46Z | 1 |
  | INTC | US | 2026-09-29T02:18:01Z | 1 |
  | MO | US | 2026-09-29T02:18:01Z | 1 |
  | PM | US | 2026-09-29T02:18:01Z | 1 |
  | CBK.DE | DE | 2026-09-29T02:18:01Z | 2 |
  | FPE3.DE | DE | 2026-09-29T02:18:01Z | 2 |
  | MSFT | US | 2026-09-30T01:33:52Z | 1 |
  | VLO | US | 2026-10-01T01:34:32Z | 1 |
  | MPC | US | 2026-10-01T01:34:32Z | 1 |
  | IT | US | 2026-10-01T01:34:32Z | 1 |
  | VNA.DE | DE | 2026-10-01T01:34:32Z | 2 |
  | DELL | US | 2026-10-02T01:48:50Z | 1 |

  **Stichtag-Begründung:** `REPLAY_STICHTAG_UTC = "2026-10-03T00:00:00Z"`,
  festes Literal mit datiertem Kommentar (kein `datetime.utcnow()`,
  Determinismus). Liegt genau einen Kalendertag nach dem letzten der 24
  verifizierten Läufe (DELL, 2026-10-02T01:48:50Z) — schließt alle 24 ein,
  jeder künftige Lauf (ab 03.10.2026) liegt danach.

  **Umsetzung:** neue reine Filterfunktion `_treffer_vor_stichtag(treffer,
  stichtag)` (Test-Hilfsfunktion, keine Produktionslogik). Der bestehende
  Assert bleibt `... == ERWARTETE_REPLAY_TREFFER` (linke Seite jetzt
  gefiltert) — das vom Auftrag verlangte `==`-Muster gegen `ERWARTET*`
  bleibt damit für den Wächter (`proactive_watcher.py::_ERWARTET_
  VERGLEICH`) erhalten. Neuer, nie rot werdender Test meldet Treffer nach
  dem Stichtag per `warnings.warn` (pytest-Zusammenfassung, kein `-s`
  nötig) — EXZELLENZ-Empfehlung, umgesetzt: sonst würden künftige echte
  Vorfälle unbemerkt durchrutschen, nur weil CI grün bleibt.

  **Tests:** 5 neu (der bestehende Haupttest wurde angepasst, nicht neu
  gezählt) — die Sichtbarkeits-Meldung, 3 Unit-Tests der Filterfunktion an
  Mini-Listen (Vorher/Nachher-Grenzfall, Werte-Erhalt, Ignorieren neuer
  Treffer) und ein Test, der das Wächter-Regex gegen die eigene
  Quelldatei prüft (liest die reale Assert-Zeile, kein hartkodiertes
  Abbild).

  **Zwei Mutationsproben bestätigt** (Datei danach byte-identisch
  wiederhergestellt, `diff -q`):
  1. Filter aus dem Assert entfernt (`_treffer_vor_stichtag(gefunden)` →
     `gefunden`) → `test_waechter_regex_erkennt_den_neuen_replay_assert`
     wird rot (der Haupttest bleibt an diesem Tag zufällig grün, weil
     `gefunden` heute exakt der Liste entspricht — genau deshalb prüft der
     Wächter-Test die Quelldatei direkt, statt sich darauf zu verlassen).
  2. `REPLAY_STICHTAG_UTC` einen Tag vor DELL verschoben (`2026-10-
     02T00:00:00Z`) → `test_der_replay_findet_die_bekannten_faelle` wird
     rot (DELL fällt aus dem Filter, Listen weichen ab).

  Volle Suite: 1678 passed (5 neue Tests). **Bewusst NICHT geändert:**
  `rueckstaende_je_lauf()`, `finde_stale_records()`, `mark_stale_market_
  records.py`, `ERWARTETE_MARKIERUNGEN`, die Kalendertag-Anker-Regel vom
  17.09., `data/forward_collection.json` (kein `--live`-Lauf). Hängt am
  geparkten Stale-Markierungs-Entscheid (HARTE SPERRE, #162,
  `SESSION_HANDOVER.md`) — derselbe Easy-Entscheid klärt auch die Zukunft
  dieses Stichtags. Revert = `git revert`, reine Testdatei-Änderung.

- **14.10.2026 — Marker „invertiertes Risiko bei Anlage" (Easy-Entscheid,
  Variante A, Diagnose-Folgeauftrag).**

  **TRANSPARENZ-KLAUSEL:** diese Regel entstand NACH Kenntnis des
  Primärverdikts (06.09.2026) und der Läufe ab 38149306463 (s.
  Cluster-Sensitivität, `evaluate_nicht_invalidiert.py`) — ANDERS als die
  Sensitivitätsregel 07./08.08.2026 (dort VOR Sichtbarkeit jeder
  Ergebniszahl entschieden). Das macht diese Regel explizit explorativ und
  NACHTRÄGLICH, keine Präregistrierung — genau deswegen hier ausdrücklich
  benannt, statt es zu verschweigen.

  **Befund (Diagnose 14.10.2026):** 11 von 202 Records hatten bei Anlage
  `entry_close <= invalidation_price` — identisch zur bereits seit
  06.09.2026 bestehenden Markierung `r_nicht_ermittelbar_grund =
  "invertiertes_risiko"` (`forward_collection._r_kennzahlen`, Bedingung
  `risiko_abstand <= 0`). **Richtigstellung:** der 06.09.2026-Eintrag oben
  beschreibt die Bedingung in Worten als `entry_close < invalidation_price`
  — der tatsächliche Code (`risiko_raw > 0` im Positiv-Zweig, sonst der
  Marker) prüft `<= 0`, also `entry_close <= invalidation_price`. Auf dem
  aktuellen Bestand ändert das nichts (0 Fälle mit exakter Gleichheit),
  der neue Marker übernimmt zur Konsistenz trotzdem `<=`.

  **Neues additives Feld** `invertiertes_risiko_bei_anlage` (+
  `invertiertes_risiko_bei_anlage_marked_utc`), `scripts/
  invertiertes_risiko_anlage.py` — unabhängig aus `entry_close`/
  `invalidation_price` berechnet (bewusst NICHT nur aus
  `r_nicht_ermittelbar_grund` abgeleitet, damit ein künftiges
  Auseinanderlaufen beider Felder sichtbar würde). Rückwirkend gesetzt via
  `scripts/mark_invertiertes_risiko_anlage.py --live --marked-utc
  2026-10-14T00:00:00Z` auf genau 11 Records (Beleg: Dry-Run-Log vor dem
  `--live`-Lauf, Ticker/Daten identisch zur Diagnose-Liste). Additiv,
  zählungsneutral — wie `in_session_creation`: `FROZEN_FIELDS`,
  `evaluate.py` (SHA256-gepinnt), Score, Ranking, Kandidaten-Auswahl,
  Primärwertung und die Auswertungs-Population bleiben UNANGETASTET.

  **KEINE automatische Geltung der Sensitivitätsregel 08.08.2026 für diesen
  Marker:** `filter_sensitivity_sammlung.MARKERS` ist ein hart codiertes
  Tupel (`in_session_creation`, `episode_split_suspect`,
  `stale_market_suspect`) — ein neuer Marker wird dort NICHT automatisch
  erfasst, trotz der Formulierung „künftige Marker fallen automatisch
  unter dieselbe Regel" weiter oben in dieser Datei. Diese Formulierung ist
  eine Governance-Zusage, keine Lauf-Automatik; sie wirkt erst, wenn der
  Marker-Name dort eintragen wird. In diesem Auftrag BEWUSST NICHT
  geschehen (nicht Teil des Auftrags, hätte Rückwirkung auf die
  bestehende (b)-Sensitivitätsrechnung ohne eigene Easy-Entscheidung dazu)
  — offener Punkt, s. SESSION_HANDOVER.md.

  **Zufalls-Baseline geprüft (Teil 0c der Diagnose):** `evaluate_nicht_
  invalidiert.simulate_nicht_invalidiert` ist laut eigener Moduldoku
  „exakt derselbe Pfad" wie `evaluate.simulate_hit` — das Verhältnis
  `invalidation_price / entry_close` (hier > 1) wird für ALLE simulierten
  Starttage AUS DEMSELBEN FALL übernommen (`_outcome_pools`). Bei
  invertiertem Risiko liegt die Ungültigkeitsschwelle rechnerisch über
  jedem resampleten Einstiegskurs — die Zufallsseite wird für genau
  dieselben Fälle ebenso nahezu sicher „invalidiert" wie die beobachtete
  Seite. Symmetrisch, kein Bias zugunsten einer Seite; diese Fälle sind
  für den Vergleich praktisch uninformativ. Hinweis: keine Zahlenprobe
  gegen echte Kurse möglich (kein Netzzugriff in dieser Diagnose,
  `data/eval_prices.json` liegt nicht im Repo) — Aussage beruht auf
  Code-Lektüre, nicht auf einem Lauf.

  **Neue, getrennt beschriftete Zeile** in `evaluate_nicht_invalidiert.py`
  („ohne markierte Fälle"): Stopp-Quote, Stopp-gerissen-Baseline und
  Verlustbild zusätzlich OHNE die markierten Records — Kandidaten- und
  Zufallsseite auf derselben gefilterten Fallmenge (dieselbe
  `_outcome_pools`-Mechanik, kein getrenntes Rezept für beide Seiten).
  Cluster-Sensitivität (Tag-/Ticker-Block, 5 Seeds) läuft für diese Zeile
  mit derselben, unveränderten Funktion. Zählung der gerechneten
  Auswertungen (FDR-Familie) um diese Zelle fortgeschrieben.

  **Zählregel-Befund (Teil 0a der Diagnose) bleibt OFFEN, nicht Teil
  dieses Auftrags:** eine eigene, vom hier gebauten Marker unabhängige
  Prüfung fand geometrisch unmögliche Zählungen (Pivot-Kind-Reihenfolge
  verkehrt bzw. W2 retraciert nicht) bei BAC (aktueller Report, Top-5
  Platz 1) sowie bei HD/QIA.DE/MNST/BAC (weitere Fälle in der Sammlung,
  Episoden-Daten s. Diagnose). Eine Reparatur der Zählregel selbst ist
  eine eigene, hier NICHT getroffene Easy-Entscheidung — s.
  SESSION_HANDOVER.md, Wiedervorlage 07.12.2026.

  **Tests:** synthetische Fixtures (unter/gleich/über der
  Invalidierungsmarke), Mutationsproben (Operator `<=`→`<` vertauscht;
  Marker-Filter aus der neuen Zeile entfernt), Population/Zählungen vor
  und nach dem Backfill identisch (`eval_counts`), `evaluate.py`-SHA256
  unverändert, Kreuzprobe gegen `r_nicht_ermittelbar_grund ==
  "invertiertes_risiko"` (muss auf dem aktuellen Bestand exakt
  übereinstimmen), Rückweg-Test (`--purge --live` stellt die Datei
  byte-identisch zum Vor-Backfill-Stand wieder her), volle Suite grün.

  **Tageslauf bewusst NICHT berührt (Mini-Stopp statt Bauen):** eine
  laufende Markierung neuer Records (analog `in_session.
  markiere_neue_records` in `elliott_pipeline.main()`) ist NICHT gebaut —
  das hätte den Tageslauf-Pfad verändert. Offener Punkt, s.
  SESSION_HANDOVER.md.

- **14.10.2026 — Zwei zusätzliche K.o.-Regeln gegen geometrisch unmögliche
  Zählungen (Easy-Entscheid, PR 1 von 4, Diagnose-Folgeauftrag).**

  **TRANSPARENZ-KLAUSEL:** diese Regel entstand NACH Kenntnis des
  Primärverdikts (06.09.2026) und der Läufe vom 11. bis 14.10.2026
  (Diagnose BAC/FME.DE/PBB.DE, Marker „invertiertes Risiko bei Anlage",
  Zählregel-Diagnose) — explorativ/korrigierend, keine Präregistrierung.

  **Befund:** BAC (aktueller Report, US Top-5 Platz 1, Score 88,17) sowie
  4 weitere Fälle der Sammlung zeigten eine geometrisch unmögliche
  Zählung — `rules.py` prüfte bislang nur, dass `P2 >= P0` (Regel 1),
  `P3`/`P5` nicht die kürzeste Welle (Regel 2) und `P4 > P1` (Regel 3)
  gelten; alle drei lassen sich erfüllen, ohne dass `P0` der zur Richtung
  passende Pivot-Typ ist oder `P2` tatsächlich gegenläufig zu `P1` liegt
  (die Richtungs-Bestimmung selbst macht `P1 >= P0` nach der Normalisierung
  tautologisch wahr).

  **Zwei neue K.o.-Regeln** (`scripts/rules.py`, trendrichtung-normalisiert):
  - **RULE_TREND_ORIGIN_KIND:** `kind(P0)` muss der zur Richtung passende
    Extrempunkt-Typ sein — 'L' bei Long, 'H' bei Short.
  - **RULE_W2_COUNTERTREND:** normalisiert muss `P2 < P1` STRENG gelten —
    W2 muss die Bewegung von W1 umkehren (retracen), nicht fortsetzen.

  Beide Regeln sind an dieselbe Opt-in-Bedingung gekoppelt (`kinds`
  übergeben) und wirken EINHEITLICH in `validate_impulse`,
  `validate_partial_to_w4` und dem 3-Punkte-Ende-W2-Pfad
  (`elliott_pipeline._eval_end_of_w2`, über die neue öffentliche Funktion
  `rules.check_trend_consistency`) — damit automatisch auch im Tagesgrad
  (`build_candidate`/`classify_setup`), im Wochen-/Monatsgrad
  (`_count_from_series`, dieselbe Funktion) und im Ambiguitäts-Ausweis
  v1/v2 (`ambiguity_fields`/`ambiguity_v2_fields`, über `enumerate_long_
  counts`, derselbe Pfad). **Bewusst NICHT betroffen:** die Watchlist-
  Strukturerkennung (`_classify_structure`/`_detect_correction`) — sie ruft
  `validate_impulse`/`validate_partial_to_w4` ohne `kinds` auf (reine
  Preis-Information, kein Pivot-Kind-Zugriff) und bleibt dadurch
  unverändert; ob die neuen Regeln dort ebenfalls gelten sollen, ist eine
  eigene, hier NICHT getroffene Entscheidung (Diagnose-Mini-Stopp, s.
  PR-Text).

  **Wirkung auf die Population:** eine zuvor als Top-5-Kandidat gezählte
  Struktur, die eine der beiden neuen Regeln verletzt, gilt ab dem Stichtag
  als `no_valid_count` (bestehender Skip-Grund, KEIN neuer Diag-Zähler
  nötig — `classify_setup` liefert in diesem Fall bereits `None`, exakt wie
  bei jeder anderen regelwidrigen Struktur) und erscheint nicht mehr in
  Top-5/Ersatzbank. **Score/Ranking-Formel unverändert** — `score_setup()`,
  `config.SCORE_WEIGHTS`/`SETUP_BASE_POINTS`, die Ranking-Sortierung und die
  Kandidaten-Aufnahme (außer der Zählgültigkeit selbst) sind von diesem PR
  NICHT angefasst. **`scripts/evaluate.py` unverändert** (SHA256-Pin
  bestätigt unverändert). Bestehende Records in `data/forward_collection.json`
  werden NICHT verändert oder gelöscht — die neue Regel wirkt ausschließlich
  auf künftige Zählungen des Tageslaufs, nicht rückwirkend.

  **Stichtag:** der erste Tageslauf NACH dem Merge-Commit dieses PRs.

  **NACHTRAG 17.10.2026 (belegt, s. auch `SESSION_HANDOVER.md`):**
  Merge-Commit `59b6a6e340a675737e3ed6394649212f0df362de`
  (2026-10-14T21:04:18+02:00 = 19:04:18 UTC, "Merge pull request #186").
  Erster `daily.yml`-Lauf danach: **Run #153** (`id 38662394291`,
  `event: schedule`, `conclusion: success`), gestartet 2026-10-15T00:51:26Z,
  erzeugte Commit `70b4412` (`chore(data): täglicher Elliott-Report +
  Sammlung`, 2026-10-15T00:53:58Z, `run_timestamp_utc`
  `2026-10-15T00:51:53Z`). **Das ist der Stichtag.**

  **BAC-Befund:** in allen 5 committeten Reports seit dem Stichtag
  (`70b4412`/15.10. 00:53Z, `a71d53b`/15.10. 16:13Z, `ab1fc2e`/16.10.
  00:45Z, `adc71fb`/16.10. 15:59Z, `0e26b38`/17.10. 00:46Z — geprüft per
  `git show <sha>:data/report.json`) steht **BAC NICHT mehr** in den
  US-Top-5/Ersatzbank (vorher, Lauf `29f1e79`, `run_timestamp_utc`
  2026-10-14T01:23:21Z: BAC vorhanden, Platz 1, Score 88,17 — NICHT
  `785e817`/13.10. 18:50Z, dessen Zeitstempel beim ersten Entwurf dieses
  Nachtrags fälschlich dem 14.10. 01:23Z zugeordnet wurde, Korrektur hier).
  US-Besetzung Lauf `70b4412`: DELL(1)/LLY(2)/A(3)/DHR(4)/IT(5)/AMGN(6)/
  HPQ(7)/BLK(8) — alle 8 Plätze weiterhin besetzt (`HEALTH_MIN_CANDIDATES
  = 3` nicht unterschritten). `no_valid_count` stieg von 140 (vor dem
  Merge, `29f1e79`) auf 163 (`70b4412`) — reine Kontext-Zahl, KEIN
  Alleinstellungsbeweis für die neue Regel (Kurse/Universum ändern sich
  täglich mit).

  **Läufe seit dem Merge unauffällig:** alle 3 geplanten `daily.yml`-Läufe
  seit dem Merge (`#153`/`#154`/`#155`) liefen `conclusion: success`, keine
  Warnungen, Kandidatenzahl je Markt konstant bei 8 (kein Unterschreiten von
  `HEALTH_MIN_CANDIDATES`). Zwei `failure`-Läufe (`#151`/`#152`) liegen VOR
  dem Merge (14.10. 04:48/04:49 UTC, manuelle `workflow_dispatch`-Läufe auf
  dem alten Stand `29f1e79`) und sind nicht Teil dieses Stichtags.

  **Zahlen (echter Gegentest gegen `data/forward_collection.json`, 202
  Records, `chart_points`+`count_wave_labels`):** genau **5 von 202**
  Records werden durch die neue Regel verworfen — `HD@2026-07-28`,
  `QIA.DE@2026-07-28`, `MNST@2026-08-10`, `BAC@2026-09-18`,
  `BAC@2026-10-06` — **197 bleiben gültig**, davon 0 False Positives auf
  dem heutigen Bestand geprüft (**fragile Annahme, hier ausdrücklich
  ausgewiesen:** keine Garantie für künftige, noch nicht beobachtete
  Pivot-Muster — nur der heutige Bestand ist geprüft).

  **Tests:** `tests/test_rules.py` (12 neue: saubere Long-/Short-Zählungen
  bleiben gültig, BAC-Muster verworfen, W2-Fortsetzung verworfen,
  Randfall `P2 == P1`, zwei Mutationsproben), `tests/test_
  zaehlregel_trend_consistency.py` (12 neue: Wiring in `classify_setup`/
  `enumerate_long_counts`/`ambiguity_fields`, Wochen-/Monatsgrad-
  Konsistenz, Watchlist-Unberührtheit, echter Gegentest 5/197,
  `build_candidate` fällt auf `no_valid_count` zurück). Ein bestehender
  Test (`tests/test_ambiguity_v1.py::test_short_counts_not_counted`)
  angepasst — seine synthetische Pivot-Fixture widersprach dem eigenen
  Kursverlauf (`_piv()`s positionale Kind-Zuordnung passte nicht zum
  Short-Fall) und wurde durch eine kind-korrekte Pivot-Liste ersetzt,
  Aussage/Preisverlauf unverändert. Zwei echte Mutationsproben am
  Quelltext bestätigt (Kind-Prüfung entfernt, `<` auf `<=` gedreht —
  jeweils die betroffenen Tests rot, Datei danach byte-identisch
  wiederhergestellt). Volle Suite: 1875 passed.

- **17.10.2026 — Filter `invalidated_at_creation` aktiv (Easy-Entscheid, PR 2
  von 4, Diagnose-Folgeauftrag, Populations-Änderung).**

  **TRANSPARENZ-KLAUSEL:** diese Regel entstand NACH Kenntnis des
  Primärverdikts (06.09.2026), des Markers „invertiertes Risiko bei Anlage"
  (14.10.2026, PR #185) und seines ersten Backfill-Nachzugs (17.10.2026,
  PR #189) — explorativ/korrigierend, keine Präregistrierung.

  **Befund (Grundlage der Entscheidung):** 28 Erscheinungen von 4 Titeln in
  den letzten 10 Reports bis 14.10.2026 (BAC, FME.DE, PBB.DE, JUN3.DE)
  standen bei Anlage bereits auf/unter ihrer eigenen `invalidation_price` —
  "1R" war für sie nie definiert. Seitdem sind FME.DE (Lauf 15.10.) und
  JUN3.DE (Lauf 16.10.) als zwei WEITERE Records genau mit diesem Muster
  entstanden. Der additive Marker `invertiertes_risiko_bei_anlage` (PR #185,
  Backfill-Nachzug PR #189) kennzeichnet inzwischen **13** Records mit
  exakt diesem Befund — als nachträgliche Kennzeichnung auf bereits
  angelegten Records, nicht als Verhinderung der Anlage selbst.

  **Regel (wörtlich):** ein Setup, dessen Lauf-Schlusskurs bei Anlage
  bereits auf oder unter der eigenen `invalidation_price` liegt
  (`close <= invalidation_price`, derselbe Operator wie beim Marker aus
  PR #185), wird **VOR dem Ranking** aus den **Markt-Top-5/Ersatzbank**
  verworfen (neuer Skip-Grund `invalidated_at_creation`, eigener
  Diag-Zähler, `scripts/elliott_pipeline.py::build_candidate`); Rang 6+
  rückt automatisch nach. Fail-soft: fehlt `close`/`invalidation_price`
  oder ist nicht endlich, bleibt der Kandidat wie bisher (kein Skip) —
  über den tatsächlichen `classify_setup`-Pfad ist dieser Fall nach
  Code-Lektüre nicht erreichbar (kein beobachteter realer Fall).

  **Wirkung auf die Population:** ab dem Stichtag entstehen forward-
  Episoden NUR NOCH für Setups, die bei Anlage NICHT bereits invalidiert
  sind — die Grundgesamtheit verengt sich bewusst, analog zum
  `target_exceeded`-Filter (23.07.2026). Die **Watchlist** ist ausgenommen
  (zeigt weiter alles, `exclude_invalidated_at_creation=False`) und war
  ohnehin nie Teil der Population. **Bestehende Records in
  `data/forward_collection.json` bleiben UNVERÄNDERT** — die neue Regel
  wirkt ausschließlich auf künftige Zählungen des Tageslaufs, nicht
  rückwirkend; die 13 bereits markierten Records reifen unverändert weiter.

  **Score/Ranking-Formel unverändert:** `score_setup()`,
  `config.SCORE_WEIGHTS`/`SETUP_BASE_POINTS`, die Ranking-Sortierung und die
  Kandidaten-Aufnahme (außer der Filter-Entscheidung selbst) sind von
  diesem PR NICHT angefasst — belegt per Test
  (`test_score_of_valid_candidate_unaffected_by_filter`, Score identisch
  mit/ohne aktivem Filter für einen handelbaren Kandidaten). **`scripts/
  evaluate.py` unverändert** (SHA256-Pin bestätigt unverändert, volle
  Suite grün).

  **Gegentest über den bestehenden Bestand:** die 13 bereits markierten
  `invertiertes_risiko_bei_anlage`-Records erfüllen alle, einzeln geprüft
  mit derselben Entscheidungsfunktion (`elliott_pipeline.
  _invalidiert_bei_anlage`), exakt das neue Filterkriterium — sie sind
  GENAU die Fälle, die dieser Filter, hätte er zur jeweiligen Anlagezeit
  schon gegolten, nie als Record hätte entstehen lassen (Test
  `test_gegentest_bestehende_invertiertes_risiko_marker_erfuellen_das_
  kriterium`, `tests/test_invalidated_at_creation.py`).

  **Fragile Annahme (hier ausdrücklich ausgewiesen):** wer bei einem
  künftigen Tageslauf auf Rang 6+ nachrückt, ist aus den gespeicherten
  Daten NICHT ableitbar — Rang 9+ wird nicht persistiert. Das zeigt erst
  der nächste echte Lauf nach dem Merge.

  **Stichtag:** der erste Tageslauf NACH dem Merge-Commit dieses PRs
  (getrennt vom Stichtag der Zählregel, PR #186, oben).

  **NACHTRAG 20.10.2026 (belegt, PR #190/#193):** Merge-Commit
  `b5f13cf38660d5879edff2fd79eb0ae1ec8f0a49` (2026-10-18T15:29:50+02:00 =
  13:29:50 UTC, "Merge pull request #190"). Erster `daily.yml`-Lauf
  danach: **Run #156** (`id 39352453044`, `event: schedule`,
  `conclusion: success`), gestartet 2026-10-20T01:15:49Z, erzeugte Commit
  `2a0f1a8` (`chore(data): täglicher Elliott-Report + Sammlung`,
  2026-10-20T01:18:52Z, `run_timestamp_utc` `2026-10-20T01:16:14Z`). **Das
  ist der Stichtag.** (Kein Lauf zwischen #190s Merge (Sa 18.10.) und
  diesem — `daily.yml` läuft nur an Handelstagen; So 18.10./Mo 19.10. NY
  hatten keinen Lauf, der nächste planmäßige Lauf nach Montags-Schluss
  landete erst Di 20.10. 01:15 UTC. Die "Mittags-Report-Aktualisierung"
  dazwischen (`d663013`, 19.10. 18:18 UTC) ist ein ANDERER Workflow
  (`midday_report_refresh.yml`, Report-Only, kein `daily.yml`-Lauf).)

  **Filter-Befund (geprüft per `git show 2a0f1a8:data/report.json`):**
  `reason_counts.invalidated_at_creation` = **US 0, DE 2**. Kandidatenzahl
  je Markt: US 8, DE 8 (beide ≥ `min_candidates=3`). `health.status`:
  `warn` (Kursverzug 1 Handelstag beide Märkte, `bar_freshness` —
  unabhängig vom Filter, kein `crit`); Workflow-Lauf selbst
  `conclusion: success`.

  **Top-5/Ersatzbank:** US unverändert in der Mitgliedschaft gegenüber dem
  Vorlauf (`adc71fb`, Run #155, 17.10.): META/DHR/IT/A/AMGN/HCA/PH/SLB —
  ISRG fiel heraus, HCA kam nach (0 `invalidated_at_creation`-Treffer in
  US, also NICHT durch diesen Filter verursacht, außerhalb dieses
  Auftrags). **DE: `JUN3.DE` (Vorlauf Platz 8, Score 58,46) ist NICHT mehr
  in der Ersatzbank — ersetzt durch `SIE.DE` (Score 55,33).** Das ist der
  direkte Nachrücker-Beleg für einen der 2 DE-Treffer. Der zweite
  DE-Treffer betrifft einen Kandidaten außerhalb der gespeicherten Top-8
  (vorher wie nachher nicht sichtbar — aus `report.json` allein nicht
  namentlich identifizierbar, s. fragile Annahme oben). `FME.DE`/`PBB.DE`
  stehen in KEINEM der beiden Läufe (#155/#156) in Top-5/Ersatzbank
  irgendeines Marktes.

  **Neue Records seit dem Stichtag:** genau **1** (`IT@US`,
  `entry_close=205.35 > invalidation_price=169.69` — korrekt NICHT
  invalidiert). **Keine** neue Erscheinung mit `entry_close <=
  invalidation_price` (geprüft: 0 von 1). Der Marker
  `invertiertes_risiko_bei_anlage` steht unverändert bei **13** (PR
  #185/#189) — kein neuer Fall seit dem Stichtag, wie erwartet. Population
  `data/forward_collection.json`: 215 → **216** Records (+1, der neue
  `IT`-Record).

  **Tests:** synthetische Fixtures (close über/gleich/unter
  `invalidation_price`), Operator-Mutationsprobe (`<=` vs. `<` an der
  Gleichstandsgrenze), Fail-soft-Proben (fehlend/NaN/Inf), Watchlist-
  Unberührtheit, Nachrücker-Logik + Diag-Zähler (`_scan_market`), Filter
  verhindert Neuanlage in der Forward-Sammlung, Ranking-Determinismus,
  Score-Unberührtheit, Gegentest über den bestehenden Bestand (s. oben).
  `tests/test_zaehlregel_trend_consistency.py::
  test_kein_neuer_skip_grund_noetig` an die jetzt acht `SKIP_REASONS`
  angepasst (zählte zuvor wörtlich sieben; die Aussage für PR #186 selbst
  bleibt richtig, s. Kommentar im Test). Volle Suite: 1890 passed.

- **23.10.2026 — Schatten-Score `score_shadow_inval_cap20` (Easy-Entscheid,
  PR 3 von 4, Diagnose-Folgeauftrag, KEINE Populations-Änderung).**

  **TRANSPARENZ-KLAUSEL:** diese Variante und die Verdikt-Regel unten
  entstanden NACH dem Primärverdikt (06.09.2026) und nach Einsicht in die
  Bestandsdaten (Befund: ~47 % aller Records liegen bereits am 10-%-Deckel
  des Invalidierungs-Bonus und sind für den Score ununterscheidbar) —
  explorativ, keine Präregistrierung. Der Vorwärtsvergleich (Stichtag bis
  07.12.2026) ist die eigentliche Prüfung.

  **Zweck:** der Invalidierungs-Bonus des Live-Scores ist bei 10 % Kurs-
  Abstand zur Invalidierung gedeckelt (`config.INVALIDATION_DISTANCE_CAP`,
  `_MAX_BONUS = 15`). Die Schatten-Variante prüft, ob ein weiterer Deckel
  (20 %) den Score trennschärfer macht.

  **Variante (wörtlich, GENAU EINE, später KEINE weitere ohne neuen
  Registry-Eintrag):** derselbe linear-bis-Deckel-Mechanismus, Deckel von
  10 % auf **20 %** Abstand verdoppelt, bei **gleicher Steigung**
  (`config.INVALIDATION_DISTANCE_SHADOW_CAP = 20`,
  `_SHADOW_MAX_BONUS = 30` — Steigung 15/10 = 30/20 = 1,5 Punkte je %
  Abstand bleibt identisch). Fälle unter 10 % Abstand behalten dadurch
  exakt ihre Live-Punkte; der Höchstbonus verdoppelt sich. Berechnet als
  reine Differenzrechnung in `scripts/forward_collection.py::
  score_shadow_inval_cap20` (Live- minus Schatten-Bonus-Anteil auf
  `score_heuristic` addiert) — KEIN Zugriff auf
  `scripts/elliott_pipeline.py`, das von diesem PR NICHT geändert wird.

  **Wirkung auf die Population: KEINE.** Neues, additives Feld
  `score_shadow_inval_cap20` NUR auf künftigen, ab dem Stichtag NEU
  angelegten Records, bei Anlage **eingefroren** (nie bei der Reifung
  geändert, wie `r_multiple`-Geometrie). KEIN Backfill, KEIN `--live`-Lauf.
  Bestehende Records bleiben byte-identisch (223 Records, SHA256 der
  Sammlung unverändert — belegt per Test
  `test_bestehende_echte_records_byte_identisch`).

  **Live-Score/Ranking unverändert:** `score_setup()`,
  `_invalidation_bonus()`, `config.SCORE_WEIGHTS`/`SETUP_BASE_POINTS`/
  `INVALIDATION_DISTANCE_CAP`/`_MAX_BONUS`, die Ranking-Sortierung und die
  Kandidaten-Aufnahme sind von diesem PR NICHT angefasst —
  `scripts/elliott_pipeline.py` hat KEINEN Diff. **`scripts/evaluate.py`
  unverändert** (SHA256 `bc697df9…b513fc`, identisch zum Beleg bei PR #190
  — belegt per Test `test_evaluate_py_sha256_unveraendert`). Das neue Feld
  ist NICHT in `evaluate.FROZEN_FIELDS` — `evaluate.py` liest es nie.

  **Zahlen (echter Gegentest gegen den Bestand, 223 Records):** genau
  **100 von 223** Records (≈ 45 %) hätten rechnerisch einen anderen
  Schatten- als Live-Score — NUR gezählt, NICHTS gespeichert (Test
  `test_verteilung_bestandsrecords_mit_anderem_schatten_als_live_score`).
  `fc.eval_counts`/`evaluate.build_population` byte-identisch vor und nach
  diesem PR: (223, 186, 180).

  **Stichtag:** der erste Tageslauf NACH dem Merge-Commit dieses PRs —
  Platzhalter, nach dem ersten Lauf belegt nachzutragen (wie bei PR
  #186/#190).

  **VORAB-FESTLEGUNG der Auswertung (07.12.2026, NUR auf Anfrage, NIE
  automatisch — PR 4 liefert das Auswertungsskript):**
  - **Population:** Records mit gesetztem Schatten-Feld
    (`score_shadow_inval_cap20 is not None`).
  - **Vergleich:** AUC Live-Score gegen AUC Schatten-Score gegen
    DASSELBE Zielereignis wie die Primärauswertung
    (`score_trennschaerfe`).
  - **Differenz-Test:** Block-Bootstrap (Tag/Ticker-Cluster), Muster der
    Cluster-Sensitivität #166/#167/#180.
  - **Verdikt-Regel (vorab festgelegt):** „Schatten besser" **NUR** wenn
    die Differenz > 0 **UND** das Intervall 0 ausschließt; **sonst
    „nicht entscheidbar"**. Ein Wechsel des Live-Scores erfolgt **nur**
    nach Easys eigener Entscheidung — nie automatisch.
  - **Ehrlich ausgewiesen:** erwartet ca. 110–130 neue Records bis zum
    07.12.2026 (Teststärke begrenzt); „nicht entscheidbar" ist ein
    **zulässiges** Ergebnis, keine Ausweichformulierung.

  **Fragile Annahmen (ausdrücklich ausgewiesen):** die Differenzrechnung
  nutzt das bereits auf 2 Nachkommastellen gerundete `score_heuristic`
  statt der nie gespeicherten, unrundeten Summe und rundet danach selbst
  noch einmal — **Doppel-Rundung, Abweichung ≤ 0,01 Punkte** (zwei
  unabhängige ±0,005-Rundungsfehler, nicht nur einer; Guardian-Nit,
  korrigiert), für eine AUC-Auswertung bei n≈110–130 irrelevant. Keine
  Kalibrierung an Bestandsdaten (die 100/223-Zahl oben ist Diagnose, nicht
  Grundlage der Deckel-Wahl 20 %).

  **Tests:** `tests/test_score_shadow_inval_cap20.py` (17 neue: die fünf
  geforderten Abstände 5/10/15/20/30 %, Fail-soft NaN/None/Inf, zwei
  Mutationsproben — Deckel-Rückdrehung auf 10 % widerlegt, Live-Konstanten-
  Änderung wirkt sich nicht auf den Schatten-Wert aus —, Einfrier-Probe
  über eine echte Reifung, SHA256-Belege für Sammlung und `evaluate.py`,
  `build_population`/`eval_counts`-Gleichheit, Verteilungszahl 100/223).
  Volle Suite: 1916 passed.

---

### 24.10.2026 — Auswertungsskript für den 07.12.2026 (Easy-Entscheid, PR 4 von 4, Diagnose-Folgeauftrag, PR #199)

Liefert das in der VORAB-FESTLEGUNG zu PR #194 (oben) angekündigte
Auswertungsskript. **Wirkung auf die Population: keine** — Score, Ranking,
Filter, Zählregel, Schatten-Berechnung und `scripts/evaluate.py`
(SHA256-Pin `bc697df91235732c6c386abe38c79a98248488b9f30a239d9c26c3cbb3b513fc`)
bleiben unangetastet; das neue `scripts/auswertung_stichtage.py` importiert
nur (keine Kopie) aus `evaluate.py`, `evaluate_cluster_sensitivity.py`
(#166/#167/#180 — Seeds `(20260728, 1, 42, 7, 999)`, `BOOTSTRAP_DRAWS=
10_000`, `CI_NIVEAU=0.975`) und `forward_collection.py`.

**Wörtlich übernommene Regeln (Quelle: diese Datei, Einträge oben):**
Zielereignis `target_hit` (Basis-Beobachtungszone vor Invalidierung
erreicht, binär, Reifung 10 Handelstage forward-only); Verdikt-Regel aus
der VORAB-FESTLEGUNG zu #194: „Schatten besser" **NUR** wenn die Differenz
> 0 **UND** das Intervall 0 ausschließt, **sonst „nicht entscheidbar"** —
kein dritter Stempel. „Nur auf Anfrage, nie automatisch" (Muster
`evaluate_cluster_sensitivity.py`/`filter_sensitivity_sammlung.py`):
keine Referenz in `.github/workflows/`, `elliott_pipeline.py`,
`health_check.py` oder `notify.py` (per Test abgesichert).

**Kohorten (acht, je benannte Konstante mit Quellenverweis):**
- **ALLE** — alle reifen Records der Primärpopulation (kein Stichtag).
- **ab Zählregel-Stichtag (#186)** — `created_utc >= "2026-10-15T00:51:53Z"`
  (Lauf #153, Merge-Commit `59b6a6e340a675737e3ed6394649212f0df362de`,
  Commit `70b4412`).
- **ab Filter-Stichtag (#190)** — `created_utc >= "2026-10-20T01:16:14Z"`
  (Lauf #156, Merge-Commit `b5f13cf38660d5879edff2fd79eb0ae1ec8f0a49`,
  Commit `2a0f1a8`).
- **ab Schatten (#194)** — über das Feld bestimmt
  (`score_shadow_inval_cap20 is not None`), NICHT über einen Zeitstempel.
  **NACHTRAG 30.10.2026 (PR #205, sichtbar nachgetragen, nicht still
  überschrieben):** der Schatten-Stichtag ist jetzt belegt —
  `SCHATTEN_STICHTAG_UTC = "2026-10-27T01:37:06Z"` (erster `daily.yml`-Lauf
  nach dem #194-Merge, Lauf #161, Merge-Commit `f2b1a4762826fd29cc48e3cf
  07e09c7c5a3193d8`, Report-Commit `b87d5120b3b8e2e86709122f3f748b4a01ec
  8fec`). Grund für den vorherigen 3-Tage-Abstand (24.10. 09:03 UTC Merge
  bis 27.10. 01:37 UTC Lauf): `daily.yml` lief weder am 25.10. noch am
  26.10. morgens (Lauf-Nummern 160→161 ohne Lücke, kein versteckter
  Zwischenlauf) — der erste SCHREIBENDE Lauf danach war der Mittagslauf
  vom 26.10. (18:09 UTC, Commit `43b4376`, schreibt NUR `report.json`/
  `source_coverage.json`, NICHT die Sammlung, s. `REPORT_ONLY`-Grenze in
  `midday_report_refresh.yml`) — für die Schatten-/data_source-Stichtage
  zählt deshalb erst der folgende `daily.yml`-Lauf. `--zaehlung` zeigt
  jetzt den echten Zeitstempel statt „noch nicht belegt".
- Jede der vier Kohorten zusätzlich **„ohne markierte Fälle"**
  (`invertiertes_risiko_bei_anlage` NICHT True, Marker aus #185; eigener,
  trivialer Filter in `auswertung_stichtage.py` — `filter_sensitivity_
  sammlung.MARKERS` bewusst NICHT angefasst, da dieser Marker dort laut
  Easy-Entscheid NICHT automatisch erfasst wird).

**Grenze am Stichtag (belegt, nicht angenommen):** `created_utc >=
run_timestamp_utc` des Stichtag-Laufs — der Stichtag-Lauf selbst gehört
zur Kohorte. Verifiziert auf echten Daten für Lauf #153 (#186) und Lauf
#156 (#190): `created_utc` der dort jeweils neu angelegten Records ist
exakt gleich dem `run_timestamp_utc` dieses Laufs, nie davor, nie danach —
`>=` schließt den Stichtag-Lauf korrekt ein.

**Schatten-Vergleich (nur Schatten-Kohorten):** AUC Live-Score gegen AUC
Schatten-Score auf derselben Population/demselben Zielereignis; Differenz
(Schatten minus Live) mit **gepaartem** Block-Bootstrap (beide Scores auf
denselben Bootstrap-Ziehungen je Durchlauf — neue Funktion
`differenz_mit_gepaartem_bootstrap`, da die bestehende `bootstrap_ci` aus
#166/#167/#180 ungepaart ist und für diese Differenzrechnung nicht
geeignet wäre). Zusätzlich ausgewiesen: Anzahl Records mit Schatten !=
Live, Hinweis „Teststärke begrenzt, 'nicht entscheidbar' ist ein
zulässiges Ergebnis; ein Wechsel des Live-Scores nur nach Easys
Entscheidung".

**Schutz vor vorzeitigem Blick:**
- `--zaehlung` — NUR Fallzahlen je Kohorte (n gesamt, n reif, Schatten
  gesetzt); KEINE Trefferquote, KEINE AUC, KEIN Verdikt.
- `--auswerten` — volle Rechnung; verweigert (Exit-Code 1), wenn das
  heutige Datum (Europe/Berlin, per `--jetzt` injizierbar) vor
  **2026-12-07** liegt, AUSSER mit zusätzlichem `--vorzeitig`: dann trägt
  **jede** Ausgabezeile den Zusatz „EXPLORATIV, nicht präregistriert".
- Schreibt **nie** ins Repo: nur stdout, optional `--out <Pfad>`
  AUSSERHALB von `data/` und `docs/` (jeder Pfad mit erstem
  Pfad-Bestandteil `data` oder `docs`, relativ zum Repo-Root, wird
  abgelehnt, Exit-Code 2). Kein Netzzugriff, nichts automatisch, kein
  Workflow, kein Agent, keine bestehende Schutz-Sperre berührt.
- Deterministisch: feste Seeds/Wiederholungszahl (importiert, keine
  eigene neue Wahl), sortierte Ausgabe.

**Probelauf auf echten Daten:** NUR mit `--zaehlung` durchgeführt;
Fallzahlen im PR-Text genannt, **keine Trefferquote/AUC/Verdikt auf
echten Daten** veröffentlicht (Easy-Regel).

**Tests:** `tests/test_auswertung_stichtage.py` (30 neue, synthetische
Sammlungen mit bekannter AUC — perfekt trennender Score, Zufallsscore,
Kohorten-Schnitt exakt am Stichtag-Zeitstempel/eine Sekunde davor/danach,
Schatten null, unreife Records, alle drei Verdikt-Fälle inkl. AUC
undefiniert, Modus-Schutz inkl. Exakt-Datum 07.12.2026, Schreibschutz
`data/`/`docs/`, fünf Mutationsproben — Schatten/Live vertauscht,
Stichtag-Vergleich `>=`→`>`, Verdikt ohne Intervall-Prüfung, Kohorte nach
`first_seen_date` statt `created_utc`, Bootstrap ungepaart statt gepaart
—, SHA256-Beleg `evaluate.py`, Workflow-/Produktionscode-Referenzfreiheit,
Determinismus). Volle Suite: 2001 passed.

---

### 25.10.2026 — Technische Schutz-Sperre (Auftrag 3 von 6, Easy-Entscheid, PR #200)

Dieses Dokument (`docs/validation_registry.md`) sowie `scripts/evaluate.py`,
alle `evaluate_*.py`, `scripts/auswertung_stichtage.py`,
`scripts/filter_sensitivity_sammlung.py` sind ab diesem PR **geschützte
Zone** (`scripts/schutz_zonen.py`): jeder PR, der sie ändert, ist über
`.github/workflows/schutz_sperre.yml` **immer rot** — unabhängig von Titel
oder Label (OPTION 4, kein Freigabe-Label, s. SESSION_HANDOVER.md Abschnitt
8 für die Begründung). Wirkung auf die Population/Auswertung: **keine** —
reine Prozess-/Infrastruktur-Änderung, Score/Ranking/Filter/Zählregel/
Schatten-Berechnung/`evaluate.py` (SHA256-Pin) unangetastet.

---

### 26.10.2026 — Provenienz-Feld `data_source` (Easy-Entscheid, PR #202)

Anlass: WBD kam per Twelve-Data-Fallback auf Platz 7 in `report.json`
(entry["data_source"] = "twelvedata_fallback", seit PR #138/#139) — käme
so ein Kandidat künftig in die Top-5, würde der zugehörige
`forward_collection`-Record ohne Spur der Kursquelle eingefroren. Nicht
nachholbar, da `_new_record()` nur beim ERSTEN Lauf einer Episode
schreibt.

**Zweck:** `forward_collection._new_record()` übernimmt `data_source` 1:1
aus dem Kandidaten (`entry.get("data_source")`, z. B. `"yfinance"`,
`"twelvedata_fallback"`, `"alphavantage_fallback"`) und friert es bei
Anlage ein — wie `atr_14`/`score_shadow_inval_cap20`, NIE nachträglich
geändert. Fehlt der Wert am Kandidaten (z. B. synthetische/ältere Tests):
Feld `null`, Record entsteht trotzdem (fail-soft). NUR neue Records, KEIN
Backfill — bestehende Bestandsrecords tragen den Key weiterhin nicht (s.
`tests/test_forward_collection.py::test_bestandsrecords_kein_data_source_
backfill_in_live_datei`, Bestandsvergleich wie #197 gegen den
unveränderlichen Git-Snapshot `6f3dfa127225b8ae38a593c9b7fae488a9bbd66e`).

**Wirkung auf die Population:** **keine** — additiv, NICHT in
`evaluate.py`s `FROZEN_FIELDS`, `evaluate.py` liest das Feld nie (SHA256
unverändert). Score/Ranking/Kandidaten-Auswahl/Filter/Schatten-Feld
unangetastet.

**Stichtag:** **NACHTRAG 30.10.2026 (PR #205, sichtbar nachgetragen, nicht
still überschrieben):** erster `daily.yml`-Lauf nach dem Merge dieses PRs
(26.10.2026 18:55:04 UTC) — Lauf #161, `run_timestamp_utc`
`2026-10-27T01:37:06Z`, Report-Commit `b87d5120b3b8e2e86709122f3f748b4a
01ec8fec` (derselbe Lauf wie beim #194-Stichtag, s. Eintrag "24.10.2026 —
Auswertungsskript für den 07.12.2026", da #201/#202 beide vor diesem Lauf
mergten). 14 neue Records seit diesem Lauf, alle mit `data_source=
"yfinance"`, keiner `null` (Belege: Eintrag "30.10.2026 — Stichtage
belegt" unten).

**Konsumenten geprüft:** `scripts/evaluate.py` (liest es nicht, nicht in
FROZEN_FIELDS), `scripts/auswertung_stichtage.py` (kein Treffer),
Frontend (kein Treffer), `tests/test_schema.py` (REPORT_SCHEMA validiert
nur `report.json`, keine `additionalProperties: false` auf
Kandidaten-Items, kein Konflikt), `scripts/proactive_watcher.py`s
`erkenne_nicht_yfinance_datenquelle()` (liest `data_source` bereits
unabhängig von `report.json`-Kandidaten, PR #138, unberührt von dieser
Änderung an `forward_collection.json`).

**Tests:** `tests/test_forward_collection.py`, 9 neue (yfinance/
twelvedata_fallback/alphavantage_fallback je 1:1 übernommen, fehlender
Wert -> `null` + Record entsteht trotzdem, Reifung ändert das Feld nicht,
kein Einfluss auf `score_heuristic`, Mutationsprobe „Feld nicht
geschrieben" -> KeyError, Bestandsvergleich gegen Git-Snapshot ohne
Backfill, Mutationsprobe Backfill-Erkennung). Volle Suite: 2070 passed.
SHA256 `evaluate.py` unverändert:
`bc697df91235732c6c386abe38c79a98248488b9f30a239d9c26c3cbb3b513fc`.

---

### 30.10.2026 — Stichtage belegt (Easy-Entscheid, PR #205)

Vier Platzhalter/offene Stichtage per Git-Historie und Workflow-Läufen
belegt (Merge-Commit + Hash/UTC, ERSTER schreibender Lauf danach:
Lauf-Nummer, Datum, Report-Commit, `run_timestamp_utc`). Nur Zählung und
Belege, **keine** Trefferquote/AUC/Verdikt.

**a) #194 Schatten-Score** — Merge `a52f3ad9f8512a0ff5b0acaf0e7997067d
317167` (2026-10-24T09:03:33Z). Erster `daily.yml`-Lauf danach: **Lauf
#161**, gestartet 2026-10-27T01:36:47Z, Report-Commit `b87d5120b3b8e2e
86709122f3f748b4a01ec8fec`, `run_timestamp_utc` **2026-10-27T01:37:06Z**.
Grund für den 3-Tage-Abstand: `daily.yml` lief weder am 25.10. noch am
26.10. morgens (Lauf-Nummern 160→161 ohne Lücke) — die Sammlung wird nur
dort geschrieben, der Mittagslauf vom 26.10. (18:09 UTC, Commit
`43b4376`) schreibt nur `report.json`/`source_coverage.json`
(`REPORT_ONLY`-Grenze in `midday_report_refresh.yml`).

**b) #196 Daten-Abdeckungs-Wächter** — Merge `166992ec74df10a6dbe290c06
d6eb3994ff3c275` (2026-10-24T13:23:25Z). Erster Lauf eines SCHREIBENDEN
Workflows (daily.yml ODER midday_report_refresh.yml): **Midday-Lauf #33**,
gestartet 2026-10-26T18:09:24Z, Report-Commit `43b4376db6bcd8bb09b6347d
fad2cdd496410b65`, `recorded_utc` **2026-10-26T18:09:48Z** — erster
Eintrag überhaupt in `data/source_coverage.json` (Datei entstand mit
diesem Commit).

**c) #198 Wiedervorlagen** — Merge `be2415725e26837fa5eba5b4d4391d3d1e3
279cd` (2026-10-24T17:20:44Z). Erster Lauf nach dem Merge: derselbe
Midday-Lauf #33 wie b) (nichts lief zwischen 24.10. 17:20 und 26.10.
18:09).

**#199/#200** (nicht in Auftrag a–d, zur Vollständigkeit mitgeführt): Merge
`3b9c6a27eb01875820dee94f2c28359f46134652` (2026-10-25T00:14:34Z) bzw.
`47b21d2fc55de028acd531829fa1c43dcf8d69c2` (2026-10-25T07:57:03Z) — beide
VOR Midday-Lauf #33, derselbe Stichtag wie b)/c).

**d) #202 data_source** — Merge `f2b1a4762826fd29cc48e3cf07e09c7c5a319
3d8` (2026-10-26T18:55:04Z). Erster `daily.yml`-Lauf danach: derselbe
Lauf #161 wie a) (2026-10-27T01:37:06Z), da #201 (Merge 2026-10-26T18:29:
48Z) und #202 beide VOR diesem Lauf mergten, NACH dem Midday-Lauf #33.

**Befunde (nur Zählung/Belege):**
- **a) Schatten:** 14 neue Records seit dem Stichtag-Lauf — alle tragen
  `score_shadow_inval_cap20` (0 `null`-Fälle). Schatten >= Live in allen
  14 Fällen (0 Gegenbeispiele); keine Abweichung unter 10 % Abstand
  geprüft und keine gefunden. Bestandsvergleich gegen den #194-Basis-
  Snapshot `0c6c229bcb9ea248cc292a565ecbf03c2cc6c59d` (223 Records,
  Teilmenge, nicht Gesamtzahl): `score_heuristic` bei allen 223
  unverändert, 0 Backfill-Fälle (keiner trägt `score_shadow_inval_cap20`
  nachträglich).
- **b) source_coverage:** `data/source_coverage.json` existiert, 8
  Einträge (Stand 30.10.2026), je `kurse_us`/`kurse_de` mit
  `erwartet`/`beantwortet`/`mit_daten` (US konstant 236/236/235 — ein
  Titel liefert nie Daten, unverändert über alle 8 Läufe; DE konstant
  117/117/117); `ki_kommentare` nur auf `daily`-Einträgen (Midday
  überspringt den Agent-Kommentar bewusst, Kosten-Entscheidung). Zweit-
  eintrag vom Mittagslauf bestätigt (`2026-10-27T17|midday`). Digest-
  Findings (`report.json` health) an den geprüften Commits (43b4376,
  b87d512, abc9097, aktuell): 0–1 Treffer, ausschließlich `bar_freshness`
  (DE-Kurse 1 Handelstag zurück) — **keine** Warnung zu
  `source_coverage` oder Wiedervorlagen.
- **c) data_source:** 14 neue Records seit dem #202-Stichtag — alle
  `data_source="yfinance"`, keine `twelvedata_fallback` (seit #202 kein
  Fallback-Kandidat in die Top-5 gerutscht), 0 `null`-Fälle.
- **d) Läufe grün:** alle `daily.yml`/`midday_report_refresh.yml`-Läufe
  seit den Merges (24.10.–30.10.2026, Läufe #153–#164 bzw. #28–#36)
  `conclusion: success`. Kandidaten je Markt (aktueller Report):
  DE 3 (= `HEALTH_MIN_CANDIDATES`), US 8 (TOP_N_STORED inkl. Ersatzbank)
  — beide >= Schwelle. Top-5 plausibel (Large-Caps beider Märkte, keine
  Auffälligkeiten).

**Schatten-Stichtag-Konstante gesetzt:** `scripts/auswertung_stichtage.py`
`SCHATTEN_STICHTAG_UTC = "2026-10-27T01:37:06Z"` (war `None`); `--zaehlung`
zeigt jetzt den echten Zeitstempel statt „noch nicht belegt" (die
Schatten-Kohorte selbst bleibt feld-definiert, s. Moduldoc — der Zeitstempel
dient nur der Anzeige). 6 neue Tests (Grenze `>=` wie bei #186/#190,
Berichts-Text, Mutationsprobe).

**Probelauf `--zaehlung`** (nur Fallzahlen, keine Trefferquote/AUC/
Verdikt): ALLE n=240/204, Schatten gesetzt=14; ab Zählregel-Stichtag
n=38/9; ab Filter-Stichtag n=25/0; ab Schatten n=14/0 (Reifung noch
offen — alle 14 sind frisch angelegt).

**Fundstelle (unabhängig vom Auftrag, nicht behoben — außerhalb des
Scopes "Score/Ranking/Sammlung/Workflows UNANGETASTET"):**
`tests/test_status_verteilung.py::test_verteilung_von_hand_nachgerechnet_
gegen_echte_records` und `::test_gerenderter_balken_und_zeilen_zeigen_die_
echten_zahlen` sind seit dem Wachstum der Live-Sammlung (jetzt n=240) rot
— Rundungs-Diskrepanz JS `toFixed(1)` vs. Python `round()` bei einem
exakten `.25`-Fall (51/240*100 = 21,25 -> JS "21,3", Python 21,2).
Vorhanden bereits auf `origin/main` VOR diesem PR (per `git stash`
verifiziert), von diesem PR nicht verursacht und nicht behoben (Sammlung/
Score/Ranking unangetastet, Auftrags-Scope). Separat zu melden/zu
beheben.

**evaluate.py SHA256 unverändert:**
`bc697df91235732c6c386abe38c79a98248488b9f30a239d9c26c3cbb3b513fc`.
Volle Suite: 2079 passed, 2 vorbestehend rot (s. o., unabhängig von
diesem PR).

### 13.12.2026 — Präregistrierung H-EDGE-1: Edge in R gegen Zufalls-Einstieg (Easy-Entscheid)

**Frage:** Liefern Elliott-Setups nach Kosten mindestens **0,3 R** mehr als
ein zufälliger Einstieg?

**Umsetzung:** `scripts/edge_r_zufall.py` (PR #222, ergänzt im PR dieses
Eintrags). Jede Regel unten nennt die Stelle im Skript. Skript-Prüfsumme
und Konstanten sind per Test festgenagelt
(`tests/test_h_edge_1_praereg.py`), so wie `evaluate.py`.

- **Fälle:** Records mit `created_utc` ≥ **2026-12-15T00:00:00Z**
  (`H_EDGE_1["stichtag_utc"]`; Filter `--ab-datum`, in `--auswerten`
  erzwungen — Altfälle werden verweigert).
- **Einstieg:** Eröffnungskurs der ersten Sitzung, die NACH dem
  Anlage-Zeitpunkt öffnet, bestimmt über die Kursreihe des Tickers (nicht
  über `market_calendar`; Feiertage einzelner Märkte ergeben sich aus
  fehlenden Kurstagen) — `erster_einstiegs_index`. Eine Anlage vor
  Börsenöffnung nimmt die Eröffnung desselben Tages.
- **Stopp und Ziel:** absolute Marken des Records, `invalidation_price` und
  `target_zone.low` (`faelle_aus_sammlung`).
- **Ausstieg:** wie `scripts/forward_collection.py:247–270` —
  Schlusskurs ≤ Stopp = Invalidierung, Schlusskurs ≥ Ziel = Ziel, beides am
  selben Tag = Invalidierung; Ausstieg zum Schlusskurs dieses Tages.
  Eröffnung schon ≤ Stopp bzw. ≥ Ziel → Ausstieg zur Eröffnung. Sonst
  Schlusskurs am 10. Handelstag ab Einstieg (Einstiegstag = Tag 1,
  `HORIZONT_TAGE = 10`) — `simuliere`. Keine pauschalen −1 R. Ein Fall
  wird nur gerechnet, wenn der volle 10-Tage-Horizont in der Kursreihe
  vorliegt — auch bei Kurslücke oder frühem Ausstieg (keine Auswahl nach
  Ausgang); gleich für Setup und Zufall.
- **R:** (Ausstieg − Einstieg − Kosten) ÷ (Einstieg − Stopp); bei Lücke
  unter den Stopp (Nenner ≤ 0) gilt das Plan-Risiko des Records
  (`entry_close` − Stopp) — `r_wert`.
- **Kosten:** `KOSTEN_PROZENT = {"US": 0.10, "DE": 0.30}` (Prozent je Hin-
  und Rückweg, vom Einstiegskurs), in R umgerechnet.
- **Zufall:** gleicher Einstiegstag, andere Aktie desselben Markts mit
  Eröffnungskurs und vollem Horizont, gleiche relative Stopp-/Zielabstände
  (vom Plan-Einstieg `entry_close`), gleiche Regeln; `ZIEHUNGEN = 200` je
  Fall, `SEED = 20260728`, Zufallsstrom je Fall aus
  `SEED|Ticker|created_utc` — `_kandidaten`, `berechne_fall`.
- **Kennzahl:** Mittel von (Setup-R − mittleres Zufalls-R) über alle
  rechenbaren Fälle — `kennzahlen`.
- **Bestanden nur wenn ALLE drei gelten** (`verdikt_h_edge_1`):
  1. Mittel ≥ **0,3 R** (`schwelle_r`),
  2. t > **3** (`t_min`; t = Mittel ÷ (Standardabweichung ÷ √n)),
  3. Untergrenze per **Ticker-Block-Bootstrap** > 0 (Blöcke = Ticker,
     `evaluate_cluster_sensitivity._bloecke`; 10.000 Ziehungen, Niveau
     0,975, Seed 20260728).
- **Auswertung einmalig** bei **150 rechenbaren Fällen** (`n_min`),
  spätestens am **30.06.2027** (`spaetestens`); bei n < 150 am Stichtag:
  **„nicht entscheidbar"** (dann gibt das Skript nur Anzahl und Urteil aus,
  keine Kennzahl). Keine Zwischenblicke: vor n = 150 und vor dem
  30.06.2027 gibt `--auswerten` nur die Anzahl aus (im Skript erzwungen;
  `--ab-datum` muss genau der Stichtag sein). Erlaubt ist nur das Zählen
  rechenbarer Fälle (`--abdeckung`). Gerechnet werden ALLE rechenbaren
  Fälle ab Stichtag bis zum Auswertungstag (nicht nur die ersten 150).
  „Einmalig" ist Verfahrensregel: Es gilt der erste vollständige Lauf nach
  dem Auswertungstag; jeder weitere Lauf ist nur Kontrolle, kein neues
  Urteil. Die Sperren lassen sich bewusst umgehen (`--heute`, eigene
  Sammlungsdatei) — das ist ein Verstoß gegen diese Festlegung, kein Weg.
- **Kursbasis** für die Auswertung NACH dem Auswertungstag neu holen
  (Workflow `edge_r_kurse.yml`), Prüfsumme des Artefakts festhalten.
- **Feste Ausschlüsse** (Status im Skript, `berechne_fall`): Ticker ohne
  Kurse (`keine_kurse`), zu jung — weniger als 10 Kurstage ab Einstieg
  oder ein fehlender Schlusskurs im Horizont (`nicht_reif`), kein Kurstag nach Anlage (`kein_einstiegstag`), kein
  Zufalls-Kandidat (`keine_zufalls_kandidaten`), unlogisches Signal: Stopp ≥
  Signalkurs oder Ziel ≤ Signalkurs (`geometrie_ungueltig`), Eröffnungskurs
  am Einstiegstag fehlt (`open_fehlt`), keine Zufallsziehung rechenbar
  (`zufall_nicht_rechenbar`). Sonst nichts. **Easy-Entscheid 14.12.2026:**
  `open_fehlt` und `zufall_nicht_rechenbar` sind FESTE Ausschlüsse —
  ergebnisunabhängig festgelegt, in Lauf #1 (run 49124851723) je 0 Fälle.
- **Einordnung der 18 „unlogischen" Fälle aus Lauf #1:** alle 18 sind
  Signal-Fehler (13× Stopp ≥ Signalkurs, 5× Ziel ≤ Signalkurs). Kurslücken
  zur Eröffnung werden NICHT ausgeschlossen, sondern zur Eröffnung
  abgerechnet.

**Transparenz:** Das Mittel von −0,02 R der Altfälle (alte R-Definition,
Diagnose 08.12.2026) war vor dieser Festlegung bekannt; die Schwelle wurde
nicht danach gewählt. Die 306 rechenbaren Altfälle aus Lauf #1 dienten nur
als Technikprobe (Abdeckung); ihre Ergebnisse wurden nicht angesehen.

**Folge bei Nicht-Bestehen:** Das Tool gilt nicht als Signalgeber; über die
weitere Nutzung entscheidet Easy.

**Zweite Hypothese:** Die Vergleichsregel „starke Aktie + Rücksetzer" folgt
mit eigenem Stichtag und eigener Präregistrierung. Das Urteil zu H-EDGE-1
gilt unabhängig davon und wird nachträglich nicht verschärft; eine
Holm-Korrektur über beide (`holm` im Skript vorbereitet) erscheint höchstens
als zusätzliche, getrennt beschriftete Zeile. Der einseitige
Bootstrap-p-Wert (`p_einseitig`) fließt nicht ins Urteil ein.

**Festgenagelt:** SHA256 von `scripts/edge_r_zufall.py`: `28ffadc2f1b5d61aa1e62b25359af2d87539297736781056a7a16f35b707bd04`
(aktualisiert 14.12.2026, weil H-EDGE-2 in dieselbe Datei kam; Regeln und
Verhalten von H-EDGE-1 unverändert, belegt durch unveränderte Tests;
ursprünglicher Wert 13.12.2026: `76c26d308fdfff31…`).

### 14.12.2026 — Präregistrierung H-EDGE-2: Vergleichsregel „starke Aktie + kurzer Rücksetzer" (Easy-Entscheid)

**Frage:** Liefert eine einfache Regel OHNE Elliott — mittelfristig starke
Aktie nach kurzem Rücksetzer — nach Kosten mindestens **0,3 R** mehr als ein
zufälliger Einstieg?

**Umsetzung:** `scripts/edge_r_zufall.py`, zweite Fall-Quelle `h_edge_2`
(`h_edge_2_signale`, Konstanten `H_EDGE_2`). Die Fälle werden bei der
Auswertung aus der Kursbasis NACHGERECHNET, nicht täglich mitgeschrieben.
Skript-Prüfsumme, Konstanten und eingefrorene Universumsliste sind per Test
festgenagelt (`tests/test_h_edge_2_praereg.py`).

- **Universum:** eingefroren in `scripts/h_edge_2_universum.json` (Stand
  `config.MARKETS` am 14.12.2026: US 236, DE 117 Ticker), Prüfsumme unten.
  `kurse_holen` ruft `config` UND diese Liste zusammen ab.
- **Signaltage:** jeder Kurstag ab **2026-12-16** (`stichtag_utc`
  2026-12-16T00:00:00Z), und zwar nur Tage, die in der Kursreihe des Tickers
  existieren — ein Feiertag nur eines Markts erzeugt dort kein Signal.
- **Kandidat** (je Markt und Signaltag d, Schlusskurse):
  1. 6-Monats-Rendite = Schluss[d] ÷ Schluss[d − 126 Kurstage] − 1
     (`rendite_tage = 126`);
  2. im **oberen Drittel** des eingefrorenen Universums desselben Markts:
     nach Rendite absteigend (Gleichstand: Tickername), Rang k ab 0 zählt,
     wenn k × 3 < N (N = Ticker mit Rendite an d; `drittel = 3`);
  3. Schluss **3–8 %** (einschließlich) unter dem 20-Tage-Hoch der
     Schlusskurse inkl. d (`abstand_min_pct = 3.0`, `abstand_max_pct = 8.0`,
     `hoch_tage = 20`);
  4. ATR(14) an d berechenbar und > 0 (Formel `volatility.atr14`, einfacher
     14er-Durchschnitt der True Range — dieselbe wie in der Pipeline).
- **Auswahl:** Ticker mit offenem Fall fallen zuerst heraus; dann je Markt
  und Tag die **5** Kandidaten mit höchster Rendite (`top_n = 5`). Je Ticker
  höchstens ein offener Fall: offen bis zum Ausstiegstag; ein neuer Fall
  erst an einem Signaltag NACH dem Ausstiegstag; ein nicht reifer Fall
  bleibt bis zum Ende der Kursreihe offen.
- **Stopp** = Signal-Schluss − **2 × ATR(14)** (`atr_faktor = 2.0`);
  **Ziel** = 20-Tage-Hoch am Signaltag; Plan-Einstieg = Signal-Schluss.
- **Einstieg:** Eröffnung am Kurstag NACH dem Signaltag (`berechne_fall`,
  Feld `signal_datum`).
- **Ausstieg, R, Kosten, Zufallsvergleich, Kennzahl, Bestehen (Mittel ≥
  0,3 R UND t > 3 UND Ticker-Block-Untergrenze > 0, `verdikt_h_edge_2`),
  feste Ausschlüsse:** exakt wie H-EDGE-1 (Abschnitt 13.12.2026), mit
  derselben Funktion `simuliere`/`r_wert`/`kennzahlen`.
- **Auswertung am SELBEN Tag wie H-EDGE-1** (Easy-Entscheid 14.12.2026):
  wenn H-EDGE-1 n ≥ 150 rechenbare Fälle hat, spätestens am 30.06.2027 —
  mit allen rechenbaren H-EDGE-2-Fällen ab Stichtag bis zu diesem Tag.
  Mindest-n **150** (`n_min`); darunter „nicht entscheidbar". Vorher gibt
  `--auswerten --quelle h_edge_2` nur die Anzahlen aus (`_auswerten_h_edge_2`,
  im Skript erzwungen; `--ab-datum` muss genau 2026-12-16 sein). Erlaubt ist
  vorher nur das Zählen (`--abdeckung --quelle h_edge_2`).
- **Vorab angekündigt, nur beschreibend:** Vergleich H-EDGE-1 gegen
  H-EDGE-2 als Differenz der Mittel, NUR über den gemeinsamen Zeitraum (H-EDGE-1-Fälle
  ab 2026-12-16; `vergleich_beschreibend`). Kein eigener Test, kein
  Bestehen.
- **Bekannte kleine Verzerrungen:** Ticker, die bis zur Auswertung vom
  Kurs-Anbieter verschwinden (Delisting, Ticker-Wechsel), liefern keine
  Kurse und fehlen dann in der Drittel-Rangliste (Überlebens-Verzerrung).
  Rückwirkende Dividenden-Anpassungen verschieben Prozentwerte geringfügig,
  wenn ein Ex-Tag im Fenster liegt; Splits nicht. Festgehalten über die
  Prüfsumme der Kursbasis, die nach dem Auswertungstag neu geholt wird.

**Festgenagelt:** SHA256 `scripts/h_edge_2_universum.json`:
`023daa5f49611e0cef4b72e87953996a0d25d6aeb52e93e5e40d89911cd76c91`; SHA256 `scripts/edge_r_zufall.py` (dieselbe Datei
wie H-EDGE-1): `28ffadc2f1b5d61aa1e62b25359af2d87539297736781056a7a16f35b707bd04`.

### 15.12.2026 — Hinweis: Marker `prevclose_entry_suspect` gesetzt, zählt NICHT zur Sensitivitätsauswertung (Easy-Entscheid 14.12.2026)

Reiner Hinweis, **keine neue Regel, keine Änderung an einer Auswertung.**

- **Was:** `python scripts/mark_prevclose_entry_records.py --live --date
  2026-12-15` hat **98** Records in `data/forward_collection.json` (und der
  Kopie unter `docs/data/`) mit dem Feld `prevclose_entry_suspect` versehen
  (Skript und Regel aus PR #212). Betroffen sind Fälle, deren Lauf auf dem
  Kurs-Stand vom Vortag entstand (zuletzt FRA.DE, Lauf 08.12.2026).
- **Nur ein Etikett:** kein anderes Feld der Records ändert sich (geprüft:
  alle Records ohne das neue Feld identisch zum Stand davor). Das Feld steht
  nicht in `FROZEN_FIELDS`; `evaluate.py` (v1) liest es nicht.
- **BEWUSST NICHT in `filter_sensitivity_sammlung.MARKERS`.** Der Eintrag
  vom 08.08.2026 legt die Sensitivitätsauswertung (b) auf die **drei**
  damaligen Marker fest und schließt weitere Varianten nach Sicht der
  Ergebnisse aus („KEINE WEITEREN VARIANTEN POST HOC"). Die Auswertung vom
  07./08.12.2026 ist gelaufen; ein vierter Marker in (b) wäre genau eine
  solche Variante. Die explorative Zeile „ohne Vortageskurs" bleibt
  explorativ und ist nie Beleg.
- **Keine Wirkung auf H-EDGE-1/H-EDGE-2:** dort ist der Einstieg die
  nächste Eröffnung, nicht der eingefrorene Kurs.
- **Rückweg:** `python scripts/mark_prevclose_entry_records.py --purge
  --live` (stellt Byte-Identität her, geprüft am 14.12.2026) oder Revert.
