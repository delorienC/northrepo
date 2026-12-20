![Ein goldener Kompass vor einem Sternenhimmel, daneben der Schriftzug AI Compass](assets/banner.jpg)

# AI Compass (AIC)

AI Compass ist eine Erweiterung für [Claude Code](https://code.claude.com/docs). Sie gibt dir 13 Agenten, die dein Projekt aus verschiedenen Blickwinkeln prüfen, einen Satz Arbeitsregeln und einen Wächter für Git. Gedacht ist sie für Fortgeschrittene, die Claude Code schon nutzen.

Die Regeln sind Vorschläge, keine Wahrheit. Pass sie an deine Arbeit an.

## Warum der Name?

**AI Compass** steht für **Artificial Intelligence Compass**, auf Deutsch: Kompass für künstliche Intelligenz. Die Abkürzung ist **AIC**, gesprochen als einzelne Buchstaben: A, I, C.

Ein Kompass zeigt die Richtung, den Weg gehst du selbst. So ist auch dieses Projekt gedacht: Die Regeln und Agenten geben Orientierung bei der Arbeit mit KI, die Entscheidung bleibt beim Menschen.

## Installieren

In Claude Code eingeben:

```text
/plugin marketplace add delorienC/ai-compass
/plugin install ai-compass@ai-compass
```

Du brauchst `git`, `bash` und `python3`, für Issues und Pull Requests auch `gh`, das Werkzeug von GitHub für die Kommandozeile.

Danach kannst du zum Beispiel schreiben:

- „Lass Mara die Anmeldung auf Sicherheitslücken prüfen.“
- „Frag Angelo, ob dieser Plan etwas taugt.“
- „Leg einen Lösungsentwurf zu Issue 12 vor.“

## Was drin ist

| Nr. | Teil | Wozu |
|---|---|---|
| 1 | Agenten | 13 Rollen von Code bis Recht, Übersicht in [`AGENTEN.md`](AGENTEN.md) |
| 2 | Regeln | Wie Claude mit dir arbeitet: [`REGELN.md`](REGELN.md), Einzelheiten in [`regeln/`](regeln/) |
| 3 | Skills | `solution` (erst entwerfen, dann bauen), `pr-aktualisieren` (Pull Request auf den neuesten Stand bringen), `sitzung-schliessen` (nichts geht verloren) |
| 4 | Git-Wächter | Sperrt Pushes auf `main` und Force-Pushes; fragt nach, bevor Claude einen Pull Request mergt, ein Issue anlegt oder Arbeit verwirft |

## Anpassen

Bitte Claude, die Regeln mit dir durchzugehen:

> Lies die Regeln von AI Compass und geh sie mit mir durch. Speichere meine Fassung unter `~/.claude/ai-compass/REGELN.md`.

Liegt dort eine eigene `REGELN.md` oder `AGENTEN.md`, gilt sie statt der mitgelieferten und bleibt bei Updates erhalten. Die `CLAUDE.md` deines Projekts geht immer vor.

Heißt dein geschützter Branch nicht `main` oder `master`, setze die Umgebungsvariable `AIC_PROTECTED_BRANCHES`, zum Beispiel auf `main,develop`. Mit `AIC_GUARD=off` schaltest du den Wächter ab. Beides gehört in den Abschnitt `env` deiner `~/.claude/settings.json`.

## Bitte vorher lesen

- **Claude führt Befehle auf deinem Rechner aus.** Arbeite mit einem Backup und probiere AI Compass zuerst in einer Testumgebung aus.
- **Der Wächter ist kein vollständiger Schutz.** Er sieht zum Beispiel keine Befehle in Skripten. Schütze deinen Hauptbranch zusätzlich auf GitHub.
- **Du bist verantwortlich** für das, was du mit AI Compass machst, und prüfst die Ergebnisse selbst. KI macht Fehler.
- **Keine Rechtsberatung.** Konstantin und Themis sind Prüfhilfen für dein eigenes Projekt. Sie ersetzen keine Anwältin und keinen Anwalt.
- **Sicherheitstests nur an eigenen Systemen.** Für fremde brauchst du vorher die schriftliche Erlaubnis des Eigentümers.
- **Keine vertraulichen Daten eingeben,** vor allem keine Mandanten-, Patienten- oder Kundendaten.
- **Kosten:** AI Compass ist kostenlos. Was du für Claude an Anthropic zahlst, trägst du selbst; mehrere Agenten verbrauchen mehr Kontingent als einer.
- **Unabhängig:** AI Compass ist ein privates Projekt und nicht mit Anthropic verbunden. Claude ist eine Marke von Anthropic.

## Lizenz

AI Compass steht unter der [PolyForm Noncommercial License 1.0.0](LICENSE.md). Kurz gesagt, maßgeblich ist der Lizenztext:

- **Erlaubt:** nutzen, ändern und weitergeben für nicht kommerzielle Zwecke. Dazu gehören privates Lernen, Hobby, Forschung und Test sowie die Nutzung durch gemeinnützige Organisationen, Bildungs- und Forschungseinrichtungen und Behörden.
- **Nicht erlaubt:** verkaufen oder für kommerzielle Zwecke nutzen, zum Beispiel im Geschäftsbetrieb eines Unternehmens oder für bezahlte Aufträge. Das geht nur nach schriftlicher Erlaubnis.
- **Beim Weitergeben:** Der Lizenztext oder sein Link und der Vermerk „Required Notice“ bleiben dabei. Bitte gib AI Compass nicht als dein eigenes Werk aus.

Es gilt die gesetzliche Haftung.

---

Erarbeitet von [delorienC](https://github.com/delorienC) zusammen mit Claude, dem KI-Assistenten von Anthropic.
