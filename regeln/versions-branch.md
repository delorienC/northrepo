# Versions-Branch

Für Projekte, die mehrere Änderungen zusammen ausliefern. Wer jede Änderung sofort ausliefert, braucht ihn nicht.

1. **Anlegen:** Der Branch heißt `release/<version>` und zweigt zu Beginn von `main` ab. Die Version folgt SemVer.
2. **Fahrplan:** Ein Issue mit einer nummerierten Tabelle legt fest, in welcher Reihenfolge die Änderungen hineinkommen, mit Stand ✅ oder ❌.
3. **Sammeln:** Pull Requests gehen in dieser Reihenfolge in den Versions-Branch. Jeder ist vorher aktuell und grün und nennt sein Issue.
4. **Erst fertig, dann testen:** Ist der Fahrplan durch, wird der Versions-Branch als Ganzes getestet.
5. **Nach `main`:** nur nach ausdrücklicher Freigabe, über einen Pull Request, der jedes enthaltene Issue mit `Closes #<nr>` nennt. Vorher wird `main` gesichert, zum Beispiel als Branch `backup/main-<datum>`.
6. **Markieren:** Die ausgelieferte Version bekommt einen Tag `v<version>` und einen Eintrag im Changelog.
