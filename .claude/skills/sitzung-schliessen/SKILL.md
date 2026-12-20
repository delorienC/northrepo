---
name: sitzung-schliessen
description: Schließt eine Sitzung sauber ab, damit keine Entscheidung und keine Aufgabe verloren geht. Sammelt Festlegungen, offene Aufgaben und ungesicherte Arbeit, bringt sie nach Zustimmung an ihren Ort und zeigt das Ergebnis als Tabelle. Aufrufen bei „Sitzung schließen“.
---

# Sitzung schließen

Nichts wird gelöscht oder verworfen.

## 1. Sammeln

Den ganzen Verlauf durchgehen:

1. **Festlegungen:** Entscheidungen, Änderungen am Umfang, Zusagen, Antworten auf offene Fragen.
2. **Gelerntes:** was in künftigen Sitzungen das Vorgehen ändert.
3. **Offene Aufgaben** und Fragen, die noch auf eine Antwort warten.
4. **Ungesicherte Arbeit** je Repo: `git status --short`, `git branch --no-merged origin/main` und Dateien in temporären Ordnern.

## 2. Zuordnen

Gibt es schon einen Eintrag, wird er geändert, nicht verdoppelt.

| Nr. | Was | Wohin |
|---|---|---|
| 1 | Festlegung zu einem Issue oder Pull Request | Kommentar dort, Form in `regeln/festlegungen.md` |
| 2 | Festlegung, die dauerhaft gilt | `CLAUDE.md` des Projekts |
| 3 | Gelerntes | Notizen (Memory) des Projekts |
| 4 | Offene Aufgabe | Kommentar im passenden Issue, sonst in die Antwort |
| 5 | Änderungen ohne Commit | Commit auf dem Arbeitsbranch |
| 6 | Branch ohne Pull Request | Pull Request, wenn fertig, sonst benennen |
| 7 | Temporäre Datei, die bleiben soll | fester Ort, sonst mit vollem Pfad nennen |

## 3. Zeigen und ablegen

Die Zuordnung als Tabelle zeigen. Was auf GitHub sichtbar wird (Nr. 1, 4 und 6 sowie jeder Push), erst nach Zustimmung ausführen. Nichts Vertrauliches in öffentliche Repos.

## 4. Ergebnis

Eine Tabelle: was, wohin, Stand. Darunter, was offen bleibt, und ein Satz, ob die Sitzung ohne Verlust geschlossen werden kann.
