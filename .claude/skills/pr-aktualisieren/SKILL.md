---
name: pr-aktualisieren
description: Bringt einen Pull Request oder ein Issue vor der Arbeit auf den aktuellen Stand. Holt main, mergt es in den Branch, löst Konflikte, lässt die Tests laufen und prüft, ob sich die Sache erledigt hat. Aufruf mit Nummer, z. B. „/pr-aktualisieren 42“. Nicht nötig beim bloßen Ansehen.
argument-hint: "[Nummer]"
---

# Auf den aktuellen Stand bringen: $ARGUMENTS

Ob die Nummer ein Issue oder ein Pull Request ist, klären `gh pr view` und `gh issue view`. `main` steht hier für den Ziel-Branch. Kein Rebase, kein Force-Push, kein Push auf `main`, kein Merge nach `main`.

## A. Pull Request

1. **Holen:** `git fetch origin`. Gibt es ungesicherte Änderungen, abbrechen und melden.
2. **Branch:** `git switch <branch>`, dann `git merge --ff-only origin/<branch>`. Geht das nicht, hat der lokale Branch eigene Commits: melden und fragen.
3. **Was ist neu?** `git log --oneline HEAD..origin/main` und die Dateien, die beide Seiten geändert haben.
4. **Mergen:** `git merge --no-edit origin/main`. Konflikte lösen, ohne Inhalt zu verlieren. Ist eine Lösung nicht eindeutig: nicht raten, sondern fragen.
5. **Überholt?** Auch ohne Konflikt prüfen, ob das Ziel schon erreicht ist oder der Pull Request angepasst werden muss.
6. **Testen:** die betroffenen Tests, Lint und Typprüfung des Projekts.
7. **Pushen:** `git push origin <branch>`, nur wenn die Tests grün sind.
8. **Nachprüfen:** Wurde Code angepasst, schlägt Claude vor, welche Agenten noch einmal draufsehen sollten.

## B. Issue

1. `git fetch origin`, gelesen wird auf `origin/main`.
2. Gibt es einen offenen Pull Request dazu? Dann Teil A für diesen.
3. Ist das Issue schon erfüllt, oder passt es nicht mehr zur aktuellen Version?
4. Melden: offen, erledigt oder veraltet, mit Beleg. Erst danach beginnt die Arbeit.

## Ergebnis

In wenigen Zeilen: was aus `main` kam, gelöste Konflikte, überholt ja oder nein, Testergebnis, mergebar ja oder nein.
