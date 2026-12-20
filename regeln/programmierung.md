# Programmierung

Zu lesen, bevor Code geschrieben oder geprüft wird. Die `CLAUDE.md` des Projekts darf diese Regeln genauer fassen oder ersetzen.

## Vor der Änderung

- **Erst beschreiben, dann ändern.** Vor einer größeren Änderung steht schriftlich, was geändert wird und was unberührt bleibt. Dann wird auf Zustimmung gewartet.
- Der Lösungsentwurf steht im Issue (Skill `solution`).

## Tests

- **Jede Änderung bekommt einen Test.** Ein behobener Fehler bekommt einen Test, der genau diesen Fehler abfängt und vorher rot war.
- **Ein Testlauf ist still oder rot.** Unerwartete Warnungen gelten als Fehler.
- **Abdeckung sinkt nicht.** Richtwert für Logik und Daten: 80 % der Zeilen, 70 % der Verzweigungen.
- **Attrappen (Mocks) täuschen nichts vor.** Simuliert wird nur, was in der Testumgebung nicht existieren kann.

## Lesbarer Code

- Bezeichner, Kommentare und Branches sind englisch.
- Eine Funktion, eine Aufgabe. Namen sagen, was die Sache tut.
- Formatieren und Umrechnen stehen in reinen Funktionen ohne Nebenwirkungen.
- Toter Code wird entfernt, nichts bleibt auskommentiert stehen.
- **Höchstens 400 Zeilen je Datei.** Ältere, längere Dateien dürfen nicht weiter wachsen.

## Aufbau

- **Drei Schichten:** Oberfläche, Logik, Daten. Die Logik kennt die Oberfläche nicht. Zugriffe auf Datenbank und Netz stehen in eigenen Modulen.
- Die Oberfläche blockiert nie. Fehler werden abgefangen und protokolliert.
- Geheimnisse stehen nie im Code, sondern im sicheren Speicher der Plattform.
- Nutzertexte stehen in Übersetzungsdateien, nicht im Code.

## Automatisch durchsetzen

- Was sich als Muster fassen lässt, wird eine Lint-Regel. Eine Regel, die nur im Text steht, gilt nicht als durchgesetzt.
- Schon eine Warnung lässt die Prüfung scheitern.
- **Ein Befehl prüft alles:** Lint, Typen, Tests und Abhängigkeiten. Er ist vor jedem Pull Request grün.
