# Fallstudie · Was kostet eine wöchentliche Statusrunde?

**Fragestellung für Projektleitung und Management:** Was kostet ein wiederkehrender Termin, welche Entscheidungen oder Aufgaben kommen dabei heraus und welchen Beitrag leistet seine Dauer? MeetingTax legt die drei Dinge in einem Beleg nebeneinander.

[Statusrunde im Live-Rechner öffnen](https://callmeludii.github.io/meeting-tax/web/) · [Fertigen Beispielbeleg ansehen](https://callmeludii.github.io/meeting-tax/docs/examples/weekly-sync.html) · [Synthetisches Transkript lesen](../demo/01_status-roundup.txt)

## Ein konkreter Termin

Im erfundenen Szenario berichten sieben Personen eine Stunde lang über den aktuellen Projektstand. Einige Informationen stehen bereits im Teamkanal. In der handgeschriebenen Beispielsichtung findet sich keine Entscheidung und eine Aufgabe ohne konkrete Zuständigkeit oder Frist.

| Rolle | Anzahl | Beispiel-Stundensatz | Kosten bei 60 min | Kosten bei 30 min |
|---|---:|---:|---:|---:|
| Entwicklung | 3 | 75 € | 225,00 € | 112,50 € |
| Management | 2 | 95 € | 190,00 € | 95,00 € |
| Design | 1 | 70 € | 70,00 € | 35,00 € |
| Weitere | 1 | 60 € | 60,00 € | 30,00 € |
| **Summe** | **7** | | **545,00 €** | **272,50 €** |

Die halbe Stunde setzt rechnerisch **3,5 Personenstunden** frei. Bei 40 vergleichbaren Terminen wären das **140 Personenstunden** mit einem angesetzten Gegenwert von **10.900 €**. Das ist eine Variante auf Basis konstanter Teilnehmerzahlen und Beispiel-Stundensätze. Ob sich die Zeit produktiv verlagern lässt, zeigt erst die Praxis.

<a href="https://callmeludii.github.io/meeting-tax/docs/examples/weekly-sync.html"><img src="assets/receipt-live.jpg" width="650" alt="Beispielbeleg: 545 Euro für sieben Personen, keine Entscheidung, eine Folgeaufgabe und eine separat ausgewiesene Musterbewertung."></a>

## Was ein Vergleich der drei Beispiele zeigt

| Termin | Beleg | Frage für das Team |
|---|---|---|
| Statusrunde | 545,00 €, 0 Entscheidungen, 1 Aufgabe | Welche Updates können wir vorab schriftlich lesen? |
| Feature-Planung | 296,25 €, 2 Entscheidungen, 3 Aufgaben | Welche Fragen brauchen einen Termin, und was kann vorher geklärt werden? |
| Incident-Entscheidung | 120,83 €, 3 Entscheidungen, 4 Aufgaben | Welcher kurze Live-Termin verhindert, dass eine dringende Entscheidung liegen bleibt? |

Die Fallbeispiele vergleichen unterschiedliche Zwecke. Die Anzahl der Entscheidungen allein sagt wenig über ihre Tragweite aus. Auch Meetings für Abstimmung, Lernen oder sensible Gespräche können sinnvoll sein, wenn keine Aufgabe im Beleg steht.

## Wie ein Team einen kleinen Pilot prüfen kann

Erfasst zwei Wochen lang für eine Terminserie Dauer, Teilnehmerrollen und die erwartete Entscheidung. Vergleicht danach einen schriftlichen Statusbericht plus kürzeren Folgetermin mit dem bisherigen Ablauf. Messt auch die Zeit für Vorbereitung und Lesen, damit die frei werdenden Personenstunden nicht überschätzt werden. Lasst die Beteiligten prüfen, welche Entscheidungen erledigt wurden und welche Fragen später wieder auftauchten.

Für den Einstieg genügt der Browser-Rechner. Für die spätere Transkriptanalyse hilft eine Person aus dem Team dabei, Aufgaben, Zuständigkeiten und Bewertung vor einer Weitergabe zu prüfen. MeetingTax bewertet das Format und den Inhalt eines Treffens. Die Auswertung sollte als Diskussionsgrundlage für den Prozess dienen.

## Warum die technische Trennung zählt

Die Eurobeträge rechnen JavaScript und Python deterministisch. Das Modell liest den Text und liefert daraus eine strukturierte Einschätzung. In den dokumentierten Modellläufen kam die Standardvariante bei der Stempelklasse öfter zur handgeschriebenen Referenz, ließ aber Aufgaben aus. Ein übereinstimmender Stempel beweist deshalb keine vollständige Mitschrift. [Modellläufe und Rohdaten](../demo/MODELLLAEUFE.md)

| Für wen | Wo weiterlesen |
|---|---|
| Projektleitung und Geschäftsführung | [Live-Rechner ausprobieren](https://callmeludii.github.io/meeting-tax/web/#meetings) |
| Technische Partner | [CLI, Eingaben und Ausgabeformate](CLI.md) |
| Workflow-Verantwortliche | [n8n-Import und Start im Testbetrieb](../n8n/README.md) |
