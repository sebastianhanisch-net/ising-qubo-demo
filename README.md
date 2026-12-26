# 🧩 Aus einem Problem wird eine Matrix – QUBO, Ising und die Frage nach mehreren besten Lösungen

**[→ Demo live ausprobieren](https://sebastianhanisch-ising-qubo-demo.streamlit.app/)**

Interaktive Konzept-Demo zu **QUBO** (Quadratic Unconstrained Binary Optimization) und **Ising-Modell** als zwei Schreibweisen derselben Funktion, ein Stück der Reihe „Ising und QUBO“ von [Sebastian Hanisch](https://sebastianhanisch.net). Das Repository gehört zu `github.com/sebastianhanisch-net/ising-qubo-demo`. Die Demo stellt Max-Cut, Zahlenpartition, unabhängige Menge und Zufalls-QUBO als Matrix auf, rechnet die Umrechnung in allen 2ⁿ Belegungen nach (samt drei typischen Fehlern) und misst, **wie oft der beste Zustand nicht eindeutig ist**, abgesehen von bloßen Spiegelbildern. Alle Instanzen sind erfunden.

## Kernfrage und Kernbotschaft

**Wie oft gibt es mehr als einen Grundzustand, der nicht bloß ein Spiegelbild ist, und wovon hängt das ab?** Die Antwort in einem Absatz (derselbe Text steht in der App):

<!-- BEGIN kernbotschaft -->
**QUBO und Ising sind dieselbe Funktion in zwei Schreibweisen** (ein mathematischer Satz; in jeder gemessenen Max-Cut-Instanz für alle 2ⁿ Belegungen nachgerechnet, bei der Zahlenpartition für die ersten 3 Instanzen je Zelle mit n = 10 und 14). Gemessen wird, wie oft es mehrere gleich gute Lösungen gibt, die nicht bloß Spiegelbilder sind (alle Ja/Nein-Entscheidungen vertauscht; „Bahnen > 1“). Bei Max-Cut mit lauter gleichen Kantengewichten ist das je n, gepoolt über p = 0,2; 0,3; 0,5; 0,7; 0,9, bei 0,65 bis 0,76 der zusammenhängenden Zufallsgraphen so (n = 12, 14, 16, 18, 19 und 20, je 275 bis 459 Graphen, Standardfehler je Wert höchstens 0,03; in den einzelnen Zellen aus n und p liegt der Anteil zwischen 0,59 und 0,84), bei Gewichten 1 bis 100 nur bei etwa 0,01 bis 0,03 (Standardfehler höchstens 0,01). Bei der Zahlenpartition (n = 10 bis 20, b höchstens 20) haben fast alle Instanzen mehrere beste Zerlegungen, solange b/n höchstens etwa 0,6 beträgt (mindestens 0,96 je Zelle); ab b/n = 1,4 (gemessen nur für n = 10 und 14) sind es höchstens etwa 0,02 je Zelle (6 von 300 bei n = 10, b = 14; Standardfehler 0,01).
<!-- END kernbotschaft -->

Was die Aussagen **nicht** sagen: nichts über andere Graphfamilien als Zufallsgraphen G(n, p), nichts über n über 20 oder Zahlen über 2²⁰, nichts über die Ursache der Entartung bei dichten Graphen (siehe Befunde), nichts über Quantenhardware, nichts über Lösungszeiten.

## Modell

* **QUBO:** E(x) = c + Σ_{i≤j} Q_ij x_i x_j mit x ∈ {0,1}ⁿ, Q obere Dreiecksmatrix (Diagonale = lineare Terme), gesucht die **kleinste** Energie.
* **Ising:** E(s) = c′ + Σ h_i s_i + Σ_{i<j} J_ij s_i s_j mit s ∈ {−1,+1}ⁿ; die Abbildung ist x = (1+s)/2. Umrechnung: J_ij = Q_ij/4, h_i = Q_ii/2 + (Summe der übrigen Einträge von Zeile und Spalte i)/4, c′ = c + ΣQ_ii/2 + Σ_{i<j}Q_ij/4. Die Äquivalenz ist ein **Satz**; die App rechnet sie für alle 2ⁿ Belegungen nach (n ≤ 20) und zeigt dabei die Fallen.
* **Probleme:** Max-Cut auf Zufallsgraphen G(n, p) mit Kantengewichten 1 bis W (Ising ohne Feld, J = w/2); Zahlenpartition aus n verschiedenen Zahlen von 1 bis 2ᵇ (Ising ohne Feld, J_ij = 2 a_i a_j, nur b ≤ 20: die float64-Rechnung weicht nach Messung erst ab etwa b = 24 ab, b ≤ 20 hält Abstand dazu); unabhängige Menge mit Strafgewicht A = 2 (Ising **mit** Feld, keine Spiegelungssymmetrie); Zufalls-QUBO; zur Größenzählung die Färbung.
* **Zählweise:** g ist die Zahl der Grundzustände im Raum aller 2ⁿ Belegungen. **Bahnen** sind g / 2^k bei Max-Cut (k Zusammenhangskomponenten, ein Knoten ohne Kante zählt als eine), g / 2 bei der Zahlenpartition, g / 2^f beim Zufalls-QUBO (f freie Variable). „Entartet jenseits der Spiegelung“ heißt Bahnen > 1. Zähleinheit ist die Instanz („k von m“).
* **Nullgewinn-Knoten:** ein Knoten mit mindestens einer Kante, dessen Flip den Schnitt nicht ändert. **Satz:** Kommt er in einem Grundzustand vor, ist Bahnen > 1. Ohne die Bedingung „mindestens eine Kante“ ist der Satz falsch (Kante plus isolierter Knoten: g = 4, Bahnen 1).
* Die Formeln stehen vollständig im 📐-Expander der App.

## Methodik

Alle 2ⁿ Energien werden durch fortgesetzte Halbierung und ein Matrixprodukt (numpy) aufgezählt, ohne Löser und ohne Näherung; Grundzustände sind die Belegungen mit der kleinsten Energie (Gleichheit mit `==`, die Energien sind dyadisch rational). Zufallsinstanzen erzeugt ein exakt festgelegter Zufallsgenerator (SplitMix64), jede Instanz hat einen Zufalls-Seed aus Messreihe, n, p, W und laufender Nummer; der Generator rechnet nur mit Ganzzahlen und einer 53-Bit-Division und ist daher plattformunabhängig gedacht, nachgerechnet wurde nur unter Windows. Der Prüfer in Versuch 1 vergleicht QUBO, umgerechneten Ising und direkt aufgestellten Ising immer in allen 2ⁿ Belegungen; nur die Definition des Max-Cut (Schnitt aus der Kantenliste) wird bis n = 18 an allen 2ⁿ Belegungen geprüft, ab n = 19 an 20.000 Zufallsbelegungen (die Definition der Zahlenpartition, Quadrat der Teilsumme, immer an allen). Versuche 2 und 3 zählen über viele Instanzen; Anteile mit Agresti-Coull-Standardfehler, Unterschiede zweier Einstellungen nur ab |z| ≥ 2, bei k = 0 oder k = m die Dreierregel. Live gerechnet wird bis n = 18 (Max-Cut) beziehungsweise n = 18 und b ≤ 20 (Zahlenpartition); n = 19 und 20 stehen nur in der eingefrorenen Tabelle (Messreihe 100701, erzeugt von `tools/isq_make_tables.py`).

## Befunde (gemessen, keine Behauptungen)

Die Zahlen der Kernbotschaft und der Tabellen sind in `tests/test_claims.py` aus der eingefrorenen Datei `isq_eingefroren.json` nachgerechnet; die Tabellen stehen dort wortgleich. Zähleinheit: Graphen („k von m“) in Befund 1 bis 3, Instanzen der Zahlenpartition in Befund 4. Gezählt wird Bahnen > 1 in Befund 1 und 2 unter den **zusammenhängenden** Graphen, in Befund 3 unter **allen** Graphen.

**1. Max-Cut, Anteil nach n und Gewichten** (gepoolt über p = 0,2; 0,3; 0,5; 0,7; 0,9; je Zelle (n, p, W) 100 Graphen, bei n = 19 und 20 je 60):

<!-- BEGIN tabelle_maxcut_n -->
| Gewichte | n = 12 | n = 14 | n = 16 | n = 18 | n = 19 | n = 20 |
|---|---|---|---|---|---|---|
| 1 bis 1 | 301/412 = 0,73 | 299/426 = 0,70 | 310/443 = 0,70 | 337/459 = 0,73 | 178/275 = 0,65 | 214/283 = 0,76 |
| 1 bis 3 | 170/411 = 0,41 | 181/438 = 0,41 | 177/451 = 0,39 | 201/462 = 0,44 | 136/282 = 0,48 | 131/280 = 0,47 |
| 1 bis 10 | 75/414 = 0,18 | 55/431 = 0,13 | 84/439 = 0,19 | 100/461 = 0,22 | 49/285 = 0,17 | 54/288 = 0,19 |
| 1 bis 100 | 3/401 = 0,01 | 12/421 = 0,03 | 9/444 = 0,02 | 10/463 = 0,02 | 7/279 = 0,03 | 2/283 = 0,01 |
<!-- END tabelle_maxcut_n -->

**2. Nach p und Gewichten** (gepoolt über alle n von 12 bis 20; bei p = 0,1 sind zu wenige Graphen zusammenhängend, dort wird kein Anteil angegeben):

<!-- BEGIN tabelle_maxcut_p -->
| p | Gewichte 1 bis 1 | Gewichte 1 bis 3 | Gewichte 1 bis 10 | Gewichte 1 bis 100 |
|---|---|---|---|---|
| 0,1 | 11/12 (zu wenige) | 6/19 (zu wenige) | 2/8 (zu wenige) | 0/15 (zu wenige) |
| 0,2 | 205/270 = 0,76 | 147/300 = 0,49 | 51/287 = 0,18 | 5/256 = 0,02 |
| 0,3 | 346/468 = 0,74 | 243/465 = 0,52 | 105/471 = 0,22 | 12/475 = 0,03 |
| 0,5 | 341/520 = 0,66 | 194/519 = 0,37 | 85/520 = 0,16 | 11/520 = 0,02 |
| 0,7 | 345/520 = 0,66 | 205/520 = 0,39 | 85/520 = 0,16 | 10/520 = 0,02 |
| 0,9 | 402/520 = 0,77 | 207/520 = 0,40 | 91/520 = 0,17 | 5/520 = 0,01 |
<!-- END tabelle_maxcut_p -->

**3. Deutung mit Nullgewinn-Knoten (Gewichte 1, alle Graphen):** Von den Graphen mit Bahnen > 1 haben diese Anteile in einem Grundzustand einen Nullgewinn-Knoten. Der Satz oben sagt nur: *wenn* es einen gibt, ist die Instanz entartet. Ein Nullgewinn-Knoten in einem Grundzustand kommt bei p = 0,2 und 0,3 in 0,93 bzw. 0,89 der Graphen mit Bahnen > 1 vor, bei p = 0,9 nur in gut einem Drittel (0,35). Er ist hinreichend für Bahnen > 1, aber nicht notwendig; als Ursache der Entartung ist das eine Deutung, keine Messung:

<!-- BEGIN tabelle_nullgewinn -->
| p | Graphen mit Bahnen > 1 | davon mit Nullgewinn-Knoten |
|---|---|---|
| 0,1 | 226 | 189/226 = 0,84 |
| 0,2 | 366 | 339/366 = 0,93 |
| 0,3 | 387 | 346/387 = 0,89 |
| 0,5 | 341 | 279/341 = 0,82 |
| 0,7 | 345 | 248/345 = 0,72 |
| 0,9 | 402 | 140/402 = 0,35 |
<!-- END tabelle_nullgewinn -->

Warum die Entartung bei p = 0,9 meist ohne Nullgewinn-Knoten auftritt, ist **nicht gemessen**.

**4. Zahlenpartition** (n verschiedene Zahlen aus 1 bis 2ᵇ, nur b ≤ 20; Anteil mit mehr als einer Zerlegung, Spiegelung herausgerechnet):

<!-- BEGIN tabelle_npp -->
| n | b | b/n | Instanzen | mehr als eine Zerlegung |
|---|---|---|---|---|
| 10 | 4 | 0,40 | 300 | 300/300 = 1,00 |
| 10 | 6 | 0,60 | 300 | 289/300 = 0,96 |
| 10 | 7 | 0,70 | 300 | 247/300 = 0,82 |
| 10 | 8 | 0,80 | 300 | 153/300 = 0,51 |
| 10 | 9 | 0,90 | 300 | 98/300 = 0,33 |
| 10 | 10 | 1,00 | 300 | 48/300 = 0,16 |
| 10 | 11 | 1,10 | 300 | 24/300 = 0,08 |
| 10 | 12 | 1,20 | 300 | 19/300 = 0,06 |
| 10 | 14 | 1,40 | 300 | 6/300 = 0,02 |
| 10 | 16 | 1,60 | 300 | 0/300 = 0,00 |
| 10 | 20 | 2,00 | 300 | 0/300 = 0,00 |
| 14 | 6 | 0,43 | 200 | 200/200 = 1,00 |
| 14 | 8 | 0,57 | 200 | 200/200 = 1,00 |
| 14 | 10 | 0,71 | 200 | 183/200 = 0,92 |
| 14 | 11 | 0,79 | 200 | 141/200 = 0,70 |
| 14 | 13 | 0,93 | 200 | 57/200 = 0,28 |
| 14 | 14 | 1,00 | 200 | 27/200 = 0,14 |
| 14 | 15 | 1,07 | 200 | 16/200 = 0,08 |
| 14 | 17 | 1,21 | 200 | 2/200 = 0,01 |
| 14 | 20 | 1,43 | 200 | 0/200 = 0,00 |
| 18 | 7 | 0,39 | 100 | 100/100 = 1,00 |
| 18 | 11 | 0,61 | 100 | 100/100 = 1,00 |
| 18 | 13 | 0,72 | 100 | 99/100 = 0,99 |
| 18 | 14 | 0,78 | 100 | 86/100 = 0,86 |
| 18 | 16 | 0,89 | 100 | 40/100 = 0,40 |
| 18 | 18 | 1,00 | 100 | 15/100 = 0,15 |
| 18 | 20 | 1,11 | 100 | 9/100 = 0,09 |
| 20 | 8 | 0,40 | 60 | 60/60 = 1,00 |
| 20 | 12 | 0,60 | 60 | 60/60 = 1,00 |
| 20 | 14 | 0,70 | 60 | 60/60 = 1,00 |
| 20 | 16 | 0,80 | 60 | 53/60 = 0,88 |
| 20 | 18 | 0,90 | 60 | 26/60 = 0,43 |
| 20 | 20 | 1,00 | 60 | 10/60 = 0,17 |
<!-- END tabelle_npp -->

Der Anteil fällt mit b/n. Unter die Hälfte sinkt er für n = 10, 14, 18 und 20 jeweils zwischen zwei Rasterpunkten im Bereich b/n = 0,78 bis 0,93 (Abstand dort 0,10 bis 0,14); ob sich diese Stelle mit n verschiebt, ist damit nicht belegt. Mertens ([arXiv cond-mat/0310317](https://arxiv.org/abs/cond-mat/0310317), Gl. (11)) leitet für gleichverteilte Zahlen und große n ab, bei welchem b/n typischerweise die perfekten Zerlegungen verschwinden (κ_c = 1 − log₂n/(2n) − log₂(π/6)/(2n)). Das betrifft die Existenz perfekter Zerlegungen, nicht die hier gemessene Größe („mehr als eine beste Zerlegung“), und ist hier nicht nachgemessen.

**5. Die Umrechnung selbst:** In jeder gemessenen Max-Cut-Instanz stimmen QUBO und Ising (umgerechnet und direkt aufgestellt) in allen 2ⁿ Belegungen überein. Bei der Zahlenpartition ist das nur für die ersten 3 Instanzen je Zelle mit n = 10 und 14 mit der Matrix geprüft (Zellen mit n = 18 und 20 gar nicht; die Zählung der Zerlegungen stammt dort aus den Teilsummen, ohne Matrix); die Messdatei enthält die Zahl der Prüfungen (`meta`) und `tests/test_claims.py` prüft sie neu für die kleinen Zellen (`tools/isq_make_tables.py --check`).

## Beispiele zum Nachrechnen (in der App im Kasten „So funktioniert die Demo“)

* **Fünfeck, Max-Cut, Gewichte 1:** Q_ii = −2 für jeden Knoten, Q_ij = +2 je Kante; Ising J = 1/2 je Kante, h = 0, c′ = −5/2. Größter Schnitt 4, also kleinste Energie −4, **10 Grundzustände, 5 Bahnen**, in jedem Grundzustand genau 2 Nullgewinn-Knoten.
* **Fünfeck mit Gewichten 1 bis 5:** nur 2 Grundzustände, das Bild und sein Spiegelbild.
* **K₆:** 20 Grundzustände, 10 Bahnen, aber kein Nullgewinn-Knoten: die Entartung ist nicht lokal.
* **Zahlen 5, 4, 3, 2, 1:** Summe 15, bester Unterschied 1, 6 Grundzustände, 3 verschiedene Zerlegungen.
* **Unabhängige Menge auf dem Fünfeck (A = 2):** h = 1/2 je Knoten, 5 Grundzustände (die 5 größten unabhängigen Mengen, Größe 2). Mit A = 1 hat dasselbe Fünfeck einen Grundzustand, der keine unabhängige Menge ist.
* **Falle x = (1 − s)/2:** beim Fünfeck ändert sich keine Energie (kein Feld), der Fehler bleibt unbemerkt; bei der unabhängigen Menge stimmt die Energie in allen 32 Belegungen nicht.

## Ehrliche Grenzen

<!-- BEGIN grenzen -->
| Annahme | Was passiert, wenn sie verletzt ist | Wer setzt an |
|---|---|---|
| **Alle 2ⁿ Belegungen werden aufgezählt (n ≤ 20)** | Der Aufwand wächst mit 2ⁿ; für n = 30 wären es 1.073.741.824 Belegungen. Größere Instanzen sind hier nicht gemessen. | das Stück zum Vergleich von Annealing und exaktem Lösen |
| **Zahlen der Zahlenpartition bis 2²⁰ (b ≤ 20)** | Die float64-Rechnung weicht nach Messung (eine Instanz je Fall) mit 14 und 20 Zahlen erst ab etwa b = 24 ab, mit 7 Zahlen erst ab etwa b = 26; b ≤ 20 hält Abstand dazu, der Matrixprüfer verweigert b > 20. | – |
| **Zufallsgraphen G(n, p), Kantengewichte gleichverteilt 1 bis W** | Andere Graphfamilien (Gitter, reguläre Graphen) sind nicht gemessen; die Anteile gelten nur für diese Erzeuger. | – |
| **Nur Instanzen mit n zwischen 12 und 20 (Max-Cut)** | Für größere n sagt die Tabelle nichts; die Anteile streuen je Zelle (Standardfehler höchstens etwa 0,07, in der kleinsten Zelle sind 23 Graphen zusammenhängend). | – |
| **Strafgewicht A = 2 bei der unabhängigen Menge** | Bei A = 1 hat das Fünfeck einen unzulässigen Grundzustand (Beispiel 5 mit A = 1 im Test). | das Stück zum Strafgewicht |
| **Erfundene Instanzen** | Keine echten Daten, keine Beratung. | – |
<!-- END grenzen -->

Außerdem (derselbe Text steht in der App im Expander „⚠️ Annahmen, Grenzen und bekannte Probleme“):

<!-- BEGIN annahmen -->
**Annahmen.** Alle Instanzen sind erfunden und zufällig erzeugt (SplitMix64 mit festem Zufalls-Seed; nur Ganzzahlarithmetik und eine 53-Bit-Division, daher plattformunabhängig gedacht, nachgerechnet nur unter Windows). Energien sind ganzzahlig oder dyadisch (Vielfache von 1/4), die Gleichheit
wird mit `==` geprüft. Die Zähleinheit ist die Instanz („k von m“); Grundzustände zählen im Raum aller 2ⁿ Belegungen.

**Grenzen.** Max-Cut nur als Zufallsgraph G(n, p) mit n = 12 bis 20 und p = 0,1 bis 0,9; bei p = 0,1 sind nur 12 von 520 Graphen (Gewichte 1) zusammenhängend, dort wird kein Anteil angegeben. Die Zahlenpartition nur mit b ≤ 20 und
paarweise verschiedenen Zahlen. Die Deutung der Nullgewinn-Knoten (siehe Versuch 1) ist ein Satz für den Fall, dass es einen gibt, und eine Zählung, wie oft es ihn gibt; warum die Entartung bei dichten Graphen entsteht,
ist hier **nicht gemessen** (Vermutung: viele gleichwertige ausgeglichene Teilungen). Bei der Zahlenpartition sinkt der Anteil für n = 10, 14, 18 und 20 jeweils zwischen zwei Rasterpunkten im Bereich b/n = 0,78 bis 0,93 unter die Hälfte (Abstand dort 0,10 bis 0,14); ob sich diese Stelle mit n verschiebt, ist damit nicht belegt.
Laufzeiten gelten für diese Implementierung auf dem Rechner der Messung, nicht für andere.

**Bekannte Probleme und Unsicherheiten.** Die App ist nur an erfundenen Beispielen und mit AppTest geprüft, nicht mit echten Mausklicks im Browser.
<!-- END annahmen -->

## Befunde und Korrekturen gegenüber dem Plan

* Die Messreihe des Plans (Reihe 701) wurde mit den eigenen Modulen neu gerechnet und stimmte Zeile für Zeile; die Zahlen der App stammen aus der neuen Reihe 100701 mit anderen Zufalls-Seeds. Die Anteile liegen in derselben Größenordnung und innerhalb der Streuung der Zellen; die Kernbotschaft nennt die Werte der neuen Reihe.
* Die Entscheidungsregeln vor dem Lauf standen im Kopf von `tools/isq_make_tables.py`: Gewichte 1 unter 0,05 in keiner der Zellen mit n ≥ 12 und p ≥ 0,2 (trifft zu), Gewichte 100 unter 0,10 in allen Zellen mit n ≥ 16 und p ≥ 0,2 (trifft zu), Nullgewinn-Knoten als Erklärung nur bei einem Anteil von mindestens 0,9 (trifft nur bei p = 0,2 zu mit 0,93; bei p = 0,3 liegt der Anteil mit 0,894 knapp darunter, siehe Befund 3).
* Zusätzlich zur Tabelle des Plans ist n = 19 eingefroren, damit der Regler n = 19 eine Zelle hat.
* Zwei Titel der Voreinstellungen wurden nach der Messung geändert: „fast nie“ heißt jetzt „selten“ (4 von 100 und 2 von 100 sind nicht „fast nie“), und die Voreinstellung zur Größenzählung zeigt einen Zufallsgraphen mit 10 Knoten statt eines Dreiecks.

## Tests

201 Tests (`pytest tests -q`), ohne Netz und ohne Laufzeit-Abhängigkeit außer numpy, streamlit und plotly: Handbeispiele und Eigenschaften (`tests/test_model.py`, `tests/test_rng.py`), Orakel gegen die Definition in reinem Python mit Brüchen (`tests/test_oracle_ising_qubo.py`), alle Verdikte als reine Funktionen (`tests/test_verdicts.py`), Voreinstellungen samt ihren Aussagen (`tests/test_presets.py`), Randfälle (`tests/test_edge_cases.py`), die Zahlen der Kernbotschaft, der Befundtabellen und der Grenzen (`tests/test_claims.py`; verbale Folgerungen prüfen die Tests nur, soweit sie als Zahlenregel dort stehen, Zahlen zur Literatur gar nicht), App mit AppTest an allen Reglerrändern und mit jeder Voreinstellung (`tests/test_app.py`, `tests/test_layout.py`, dazu die gemeinsame Vorlage `tests/test_app_smoke.py`), Neu-Rechnen der kleinen Zellen der eingefrorenen Datei (`tests/test_tools.py`). Laufzeiten stehen hier nicht, sie hängen von Rechner und Last ab.

## Dateistruktur

| Datei | Inhalt |
|---|---|
| `app.py` | Streamlit-App: Versuche 1 bis 4, Reiter Modularität und Rosenberg, Grenzen |
| `isq_rng.py` | SplitMix64 (exakt, plattformgleich) und `mix_seed` |
| `isq_model.py` | QUBO ↔ Ising, Aufzählung aller 2ⁿ Energien, Erzeuger der Probleme |
| `isq_wahrheit.py` | Definitionen (Schnitt, Teilsumme, unabhängige Mengen) als zweiter Rechenweg |
| `isq_entartung.py` | Grundzustände, Bahnen, Nullgewinn-Knoten je Problem |
| `isq_groesse.py` | Größe der Matrix: gezählt und nach Formel |
| `isq_evaluation.py` | Instanzen bauen, Prüfer, Stapel, alle Verdikte |
| `isq_reiter.py` | Modularität als Ising, Rosenberg-Ersetzung |
| `isq_daten.py`, `isq_eingefroren.json` | eingefrorene Messtabellen und ihre Auswertung |
| `isq_texte.py` | Texte mit Zahlen (Kernbotschaft, Befundtabellen) und feste Abschnitte |
| `isq_constants.py`, `isq_presets.py`, `isq_visualization.py`, `isq_layout.py`, `modul_frisch.py` | Konstanten und Voreinstellungen, Permalink, Bilder, fester Kopf, Neuladen der Hilfsmodule |
| `tools/isq_make_tables.py` | erzeugt die eingefrorene Datei neu (`--check`: kleine Zellen nachrechnen) |
| `tools/isq_readme_fill.py` | setzt die Tabellen und Texte in diese README ein |

## Bewusst nicht umgesetzt

Kein Annealing und keine Löser (Gegenstand eines anderen Stücks), keine Strafgewichte jenseits von A = 2, keine Graphfamilien außer Zufallsgraphen, kein n über 20 und kein b über 20, keine Hardware- oder Quantenaussagen, keine echten Daten.

## Literatur

* A. Lucas, „Ising formulations of many NP problems“, Frontiers in Physics 2:5, 2014 ([arXiv 1302.5843](https://arxiv.org/abs/1302.5843)): Aufgaben als Ising-Modell mit Straftermen, darunter die Zahlenpartition. Lucas schreibt die Energie mit Minuszeichen vor J und h (Gl. (3)); beim Übernehmen sind die Vorzeichen umzukehren.
* E. Boros, A. Gruber, „On quadratization of pseudo-boolean functions“ ([arXiv 1404.6538](https://arxiv.org/abs/1404.6538)): die Ersetzung eines Produkts durch eine neue Variable mit Strafterm, dort nach Rosenberg (1975).
* M. E. J. Newman, „Modularity and community structure in networks“ ([arXiv physics/0602124](https://arxiv.org/abs/physics/0602124)): die Modularität in Spin-Form (Gl. (1)).
* S. Mertens, „The easiest hard problem: number partitioning“ ([arXiv cond-mat/0310317](https://arxiv.org/abs/cond-mat/0310317)): der Übergang bei den perfekten Zerlegungen (Gl. (11)).

## Lokal ausführen

```
pip install -r requirements.txt
streamlit run app.py
```

Die Tests brauchen zusätzlich `pip install -r requirements-dev.txt`.

## Urheberschaft

Idee, Modell, Code und Erklärtexte sind KI-gestützt entstanden (Claude Code von Anthropic). Die Prüfung ist automatisiert (Tests, Neu-Rechnen gegen unabhängige Verfahren) und durch Stichproben des Autors ergänzt; die Texte sind nicht von einem Fachleser geprüft.

Gebaut mit Streamlit, Plotly und NumPy.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zu den Demos: [Interaktive Demos](https://sebastianhanisch.net/demos.html).
