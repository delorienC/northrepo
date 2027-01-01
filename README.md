![Ein Wegweiser aus Holz mit einer Laterne in einer verschneiten Berglandschaft, daneben der Schriftzug „Northrepo: Zeigt deinem Repo, wo Norden ist“](assets/banner.jpg)

# Northrepo

Northrepo ist eine Erweiterung für [Claude Code](https://code.claude.com/docs). Sie gibt dir 13 Agenten, die dein Projekt aus verschiedenen Blickwinkeln prüfen, einen Satz Arbeitsregeln und einen Wächter für Git. Gedacht ist sie für Fortgeschrittene, die Claude Code schon nutzen.

Die Regeln sind Vorschläge, keine Wahrheit. Pass sie an deine Arbeit an.

## Warum der Name?

**Northrepo zeigt deinem Repo, wo Norden ist.**

Ein Wegweiser zeigt die Richtung, den Weg gehst du selbst. So ist auch dieses Projekt gedacht: Die Regeln und Agenten geben Orientierung bei der Arbeit mit KI, die Entscheidung bleibt beim Menschen.

## Installieren

In Claude Code eingeben:

```text
/plugin marketplace add delorienC/northrepo
/plugin install northrepo@northrepo
```

Du brauchst `git`, `bash` und `python3`, für Issues und Pull Requests auch `gh`, das Werkzeug von GitHub für die Kommandozeile.

Danach lädt Northrepo seine Regeln bei jedem Start einer Sitzung, in jedem Projekt, und der Wächter prüft jeden Bash-Befehl, bevor Claude ihn ausführt. Mit `/plugin disable northrepo@northrepo` schaltest du beides ab.

Du kannst zum Beispiel schreiben:

- „Lass Mara die Anmeldung auf Sicherheitslücken prüfen.“
- „Frag Angelo, ob dieser Plan etwas taugt.“
- „Leg einen Lösungsentwurf zu Issue 12 vor.“

## Was drin ist

| Nr. | Teil | Wozu |
|---|---|---|
| 1 | Agenten | 13 Rollen von Code bis Recht, Übersicht in [`AGENTEN.md`](AGENTEN.md). Sie sollen nur prüfen. Die Werkzeuge zum Bearbeiten von Dateien sind bei den Prüfern gesperrt, über die Kommandozeile wäre es technisch trotzdem möglich |
| 2 | Regeln | Wie Claude mit dir arbeitet: [`REGELN.md`](REGELN.md), Einzelheiten in [`regeln/`](regeln/) |
| 3 | Skills | `solution` (erst entwerfen, dann bauen), `pr-aktualisieren` (Pull Request auf den neuesten Stand bringen), `sitzung-schliessen` (nichts geht verloren) |
| 4 | Git-Wächter | Sperrt Pushes auf `main` und Force-Pushes; fragt nach, wenn ein Push nicht eindeutig lesbar ist und bevor Claude einen Pull Request mergt, ein Issue anlegt oder Arbeit verwirft |

## Anpassen

Bitte Claude, die Regeln mit dir durchzugehen:

> Lies die Regeln von Northrepo und geh sie mit mir durch. Speichere meine Fassung unter `~/.claude/northrepo/REGELN.md`.

Liegt dort eine eigene `REGELN.md` oder `AGENTEN.md`, gilt sie statt der mitgelieferten und bleibt bei Updates erhalten. Die `CLAUDE.md` deines Projekts geht immer vor.

Heißt dein geschützter Branch nicht `main` oder `master`, setze die Umgebungsvariable `NORTHREPO_PROTECTED_BRANCHES`, zum Beispiel auf `main,develop`. Mit `NORTHREPO_GUARD=off` schaltest du den Wächter ab; das steht dann beim Start jeder Sitzung da. Beides gehört in den Abschnitt `env` deiner `~/.claude/settings.json`.

## Empfehlung: ein eigenes Konto für Claude

Gib Claude ein eigenes GitHub-Konto. Dann siehst du auch später noch, was du entschieden hast und was Claude getan hat. So entsteht auch Northrepo: Commits und Pull Requests kommen vom Konto für Claude, die Entscheidungen von [delorienC](https://github.com/delorienC).

1. Leg das Konto selbst auf GitHub an, mit eigener E-Mail-Adresse. Schreib in das Profil, dass hier eine KI arbeitet und wem das Konto gehört.
2. Lade es in dein Repo ein, nur mit Schreibrechten.
3. Melde es getrennt von deinem eigenen an: `GH_CONFIG_DIR=~/.config/gh-claude gh auth login`. Wähle HTTPS und beantworte die Frage, ob `git` diese Anmeldung nutzen soll, mit Ja. Dein Repo muss über eine `https`-Adresse verbunden sein, sonst lädt `git` mit deinem eigenen SSH-Schlüssel hoch.
4. Trag `GH_CONFIG_DIR` mit dem vollen Pfad zu diesem Ordner im Abschnitt `env` deiner `~/.claude/settings.json` ein, damit Claude dieses Konto benutzt.
5. Bitte Claude, auch seine Commits unter Name und E-Mail-Adresse dieses Kontos zu schreiben.

GitHub nennt das ein Maschinenkonto. Erlaubt ist **ein** kostenloses zusätzlich zu deinem persönlichen Konto. Es darf nur für automatisierte Arbeit da sein, und du bist für alles verantwortlich, was es tut. Ob dein Einsatz darunter fällt, prüfe bitte selbst. Maßgeblich sind die [Nutzungsbedingungen von GitHub](https://docs.github.com/en/site-policy/github-terms/github-terms-of-service), Abschnitt B.3 (Stand: 27. April 2026).

## Bitte vorher lesen

- **Claude führt Befehle auf deinem Rechner aus.** Arbeite mit einem Backup und probiere Northrepo zuerst in einer Testumgebung aus.
- **Der Wächter ist kein vollständiger Schutz.** Er liest nur den Text eines Befehls. Befehle in Skripten, gespeicherten Aliasen oder anderen Programmiersprachen sieht er nicht. Schütze deinen Hauptbranch deshalb immer auch auf GitHub.
- **Vorsicht bei fremden Projekten.** Ein Projekt kann eigene Einstellungen und Hooks mitbringen und damit auch den Wächter abschalten. Sieh sie dir an, bevor du Claude dort startest.
- **Du bist verantwortlich** für das, was du mit Northrepo machst, und prüfst die Ergebnisse selbst. KI macht Fehler.
- **Keine Rechtsberatung.** Konstantin und Themis sind Prüfhilfen für dein eigenes Projekt. Sie ersetzen keine Anwältin und keinen Anwalt.
- **Sicherheitstests nur an eigenen Systemen.** Für fremde brauchst du vorher die schriftliche Erlaubnis des Eigentümers.
- **Keine vertraulichen Daten eingeben,** vor allem keine Mandanten-, Patienten- oder Kundendaten.
- **Kosten:** Northrepo ist kostenlos. Was du für Claude an Anthropic zahlst, trägst du selbst; mehrere Agenten verbrauchen mehr Kontingent als einer.
- **Unabhängig:** Northrepo ist ein privates Projekt und nicht mit Anthropic verbunden. Claude ist eine Marke von Anthropic.

## Lizenz

Northrepo steht unter der [PolyForm Noncommercial License 1.0.0](LICENSE.md). Kurz gesagt, maßgeblich ist der Lizenztext:

- **Erlaubt:** nutzen, ändern und weitergeben für nicht kommerzielle Zwecke. Dazu gehören privates Lernen, Hobby, Forschung und Test sowie die Nutzung durch gemeinnützige Organisationen, Bildungs- und Forschungseinrichtungen und Behörden.
- **Nicht erlaubt:** verkaufen oder für kommerzielle Zwecke nutzen, zum Beispiel im Geschäftsbetrieb eines Unternehmens oder für bezahlte Aufträge. Eine Erlaubnis dafür biete ich nicht an, Northrepo ist mein privates Experiment.
- **Beim Weitergeben:** Der Lizenztext oder sein Link und der Vermerk „Required Notice“ bleiben dabei. Bitte gib Northrepo nicht als dein eigenes Werk aus.

Es gilt die gesetzliche Haftung.

---

Erarbeitet von [delorienC](https://github.com/delorienC) zusammen mit Claude, dem KI-Assistenten von Anthropic. Das Titelbild wurde mit KI erzeugt.
