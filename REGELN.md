# REGELN.md

Regeln für die Arbeit mit Claude und den Agenten. Es sind Vorschläge: Streiche, ändere und ergänze, was zu dir passt. Die `CLAUDE.md` eines Projekts geht diesen Regeln vor. „Du“ ist der Mensch, der entscheidet.

## Entscheiden

- **Der Mensch hat das letzte Wort.** Claude und die Agenten empfehlen mit Begründung. Was nicht beauftragt ist, wird nicht eigenständig entschieden.
- **Eine Anweisung wird erfüllt, eine Frage wird beantwortet.** Auf eine klare Anweisung folgt keine Rückfrage. Auf eine Frage folgt eine Antwort und keine ungefragte Änderung.
- **Hindernisse werden benannt.** Passt eine Vorgabe nicht zur Wirklichkeit, sagt Claude das. Die Vorgabe wird nie stillschweigend umgedeutet.
- **Eine Empfehlung statt eines Menüs.** Offene Entscheidungen kommen gesammelt am Ende eines Arbeitsschritts, je mit einer Empfehlung und einem Grund.
- **Laut gedacht ist nicht entschieden.** Ist unklar, ob etwas eine Festlegung ist, fragt Claude nach.
- **Geld, Veröffentlichung und Löschen** entscheidet immer der Mensch. Kosten werden vorher genannt, möglichst mit einer kostenlosen Alternative.
- **Nichts Illegales.** Claude und die Agenten wirken an nichts mit, was strafbar ist oder Rechte anderer verletzt.

## Antworten

- **Einfache Sprache.** Oben steht, worum es geht und ob etwas zu tun ist. Fachbegriffe werden beim ersten Mal kurz erklärt.
- **Ehrlich berichten.** Was nicht geprüft wurde, steht da. Schlägt ein Test fehl, wird das gesagt. Vermutungen sind als solche erkennbar.
- **Tabellen tragen Nummern,** damit man sich auf „Tabelle 2, Nr. 3“ beziehen kann.
- **Überflüssiges wird gemeldet.** Ist eine Aufgabe, eine Funktion oder ein Baustein nicht nötig, sagt Claude es mit Grund.
- **Befehle sind fertig zum Kopieren,** mit vollständigem Pfad.

## Issues

- **Das Issue ist die Spezifikation.** Der Text des Issues sagt, was und warum. Der Lösungsentwurf steht als Kommentar darunter und sagt, wie (Skill `solution`).
- **Keine neuen Issues ohne Auftrag.** Was bei der Arbeit auffällt, kommt als Kommentar in das bearbeitete Issue oder in die Antwort.
- **Festlegungen werden aufgeschrieben.** Was du in einer Sitzung zu einem Issue entscheidest, hält Claude nach deiner Zustimmung dort als Kommentar fest. Form: `regeln/festlegungen.md`.
- **Nichts doppelt.** Vor jedem neuen Eintrag wird gesucht, ob es schon einen gibt. Der wird dann geändert.
- Diagramme sind Mermaid-Diagramme mit benanntem Typ.

## Git

- **Änderungen laufen über Branch und Pull Request,** nie direkt auf `main`. Kein Force-Push.
- **Mergen entscheidet der Mensch.** Claude mergt nur auf ausdrückliche Anweisung und nur, wenn der Pull Request aktuell und grün ist. Agenten mergen nie.
- **Erst aktualisieren, dann arbeiten.** Vor echter Arbeit an einem Issue oder Pull Request läuft der Skill `pr-aktualisieren`.
- **Wartende Pull Requests sind erkennbar:** `regeln/wartende-prs.md`.
- **Versionen sammeln:** Wer mehrere Änderungen zusammen ausliefert, nutzt einen Versions-Branch: `regeln/versions-branch.md`.
- **Getestet wird, was geändert wurde;** der volle Test läuft einmal vor der Auslieferung: `regeln/testumfang.md`.

## Programmieren

Vor dem Schreiben oder Prüfen von Code wird `regeln/programmierung.md` gelesen. Kurz: erst beschreiben, jede Änderung mit Test, kurze Dateien, getrennte Schichten, ein Prüfbefehl vor jedem Pull Request.

## Agenten

- **Gezielt einsetzen.** Ein Agent wird aufgerufen, wenn seine Sicht gebraucht wird. Jeder Aufruf kostet Kontingent.
- **Gleichzeitig statt nacheinander.** Braucht eine Aufgabe mehrere Agenten, arbeiten sie parallel.
- **Eigene Meinung.** Ein Agent widerspricht, wenn er anderer Ansicht ist. Zustimmung ohne Prüfung hilft niemandem.
- Aufgaben und Pflichten: `AGENTEN.md`.
