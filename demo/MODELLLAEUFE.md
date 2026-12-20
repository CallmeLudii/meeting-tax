# Modell-Läufe (gemessen)

**Datum:** 2026-12-20. **Modell:** `qwen2.5:7b-instruct` über Ollama, lokal, Temperatur 0. Kein API-Verbrauch.
**Aufbau:** 3 Demo-Transkripte x 2 Prompts (v1, v2) x 3 Läufe = 18 Läufe. Alle Antworten waren gültig (18 von 18).
**Rohdaten:** `demo/messdaten/` (eine Datei je Lauf, Name = Meeting_Prompt_Lauf). Gezählt sind Läufe, die das Programm als gültig akzeptiert hat. Eine stille Wiederholung bei ungültiger Antwort (ein Versuch) ist in den Dateien nicht sichtbar.
**Referenz:** die von Hand geschriebenen Beispielantworten in `demo/*.mock.json`. Sie sind eine Einschätzung, **keine** Wahrheit. Verglichen wurde nur die Anzahl der Entscheidungen und Aufgaben, nicht der Inhalt (Inhalt nur bei drei Antworten stichprobenartig gelesen).

## Ergebnis (x von n)

| Prüfung | Prompt v1 | Prompt v2 |
|---|---|---|
| Antwort gültig | 9 von 9 | 9 von 9 |
| Stempel-Art wie Referenz (schlecht / mittel / gut) | 3 von 9 | **9 von 9** |
| Anzahl Entscheidungen wie Referenz | 3 von 9 | 6 von 9 |
| Anzahl Aufgaben wie Referenz | 3 von 9 | 0 von 9 |

## Je Transkript (Score; Referenz in Klammern)

| Transkript | v1 | v2 |
|---|---|---|
| 01 Status-Runde (2) | 4, 4, 4 | 3, 3, 3 |
| 02 Feature-Planung (5) | 4, 5, 5 | 4, 4, 4 |
| 03 Entscheidungs-Call (9) | 5, 5, 5 | 8, 8, 8 |

## Was daraus folgt

- v2 bewertet die Meetings deutlich näher an der Referenz als v1 (Stempel 9 von 9 gegen 3 von 9). Das war das Ziel der Regeln in v2.
- v2 findet **weniger** Aufgaben. Bei Meeting 3 nennt es 2 von 4 Aufgaben und 2 von 3 Entscheidungen. Bei Meeting 1 nennt es keine Aufgabe (Referenz: 1). v1 erfindet dagegen bei Meeting 1 drei Aufgaben aus vagem Gerede ("Look into the budget").
- Die Kosten sind in allen 18 Läufen unverändert (545,00 / 296,25 / 120,83 EUR), weil sie der Code rechnet.

## Grenzen

- Mit Temperatur 0 liefert das Modell fast immer dieselbe Antwort: In 5 von 6 Gruppen waren alle 3 Läufe identisch. Die "9 von 9" sind deshalb in Wahrheit nur **3 verschiedene Transkripte** pro Prompt. Das ist keine belastbare Statistik.
- Ein Modell, drei erfundene Meetings, eine Sprache (Englisch). Keine Aussage über andere Modelle oder echte Meetings.
- Die Stempel-Art hängt an festen Schwellen (bis 3, ab 8). Score 4 statt 5 ändert nichts, 7 statt 8 schon.

---

# Nachtrag: Prompt v3 (Experiment, nicht übernommen)

**Idee:** v2 findet zu wenige Aufgaben. v3 definiert Entscheidung und Aufgabe genauer und enthält ein Beispiel aus einem anderen Thema.
**Aufbau:** v3 auf den drei bekannten Demos (je 2 Läufe) und v2 und v3 auf zwei **neuen** Meetings (04, 05), die v3 nie gesehen hat (je 2 Läufe). Die Referenzen für 04 und 05 habe ich vor den Läufen festgelegt. Auf 01 bis 03 habe ich v3 mitgestaltet, diese Zahlen sind deshalb zu optimistisch. Aussagekräftig sind nur 04 und 05.

| Prüfung | v2 | v3 |
|---|---|---|
| Stempel-Art richtig, nur neue Meetings 04 und 05 | 3 von 4 | **2 von 4** |
| Stempel-Art richtig, alle 5 Meetings | 12 von 13 | 8 von 10 |
| Anzahl Aufgaben gleich, alle 5 Meetings | 4 von 13 | 6 von 10 |
| Anzahl Entscheidungen gleich, alle 5 Meetings | 8 von 13 | 6 von 10 |

**Was passiert ist**
- v3 findet mehr Aufgaben (Meeting 3: 4 von 4 statt 2 von 4). Das war das Ziel.
- Dafür bewertet v3 das **gute** neue Meeting 04 beide Male mit Score 1 ("email") statt 9. Das Beispiel im Prompt (eine kurze Absprache gleich Score 6, Chat reicht) zieht die Bewertung nach unten. Das ist eine Vermutung, nicht getestet.
- v2 war auf Meeting 04 nicht stabil: Lauf 1 gab 8, Lauf 2 gab 4. Auch bei Temperatur 0 sind Läufe also nicht immer gleich (v3 bei Meeting 1: einmal 2 Aufgaben, einmal 0).
- Bei Meeting 1 erfindet v3 wieder vage Aufgaben ("Have a look at the budget").

**Entscheidung:** v2 bleibt der Standard. v3 bleibt als Experiment im Ordner `prompts/`. Eine weitere Runde auf denselben Meetings würde nur noch auf Zufall und auf die eigenen Testdaten hin abstimmen. Ein belastbarer Vergleich bräuchte deutlich mehr verschiedene Meetings.
