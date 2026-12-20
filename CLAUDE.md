# CLAUDE.md

Dieses Repo enthält AI Compass, ein Plugin für Claude Code: Agenten, Regeln, Skills und einen Git-Wächter. Hier liegt kein App-Code.

@REGELN.md

## Aufbau

| Nr. | Pfad | Inhalt |
|---|---|---|
| 1 | `REGELN.md`, `regeln/` | Regeln für die Zusammenarbeit und ihre Einzelheiten |
| 2 | `AGENTEN.md`, `.claude/agents/` | Aufgaben und Pflichten der Agenten, je Agent eine Datei |
| 3 | `.claude/skills/` | Wiederkehrende Abläufe |
| 4 | `.claude/hooks/` | Git-Wächter: `guard-git.sh` ruft `guard_git.py` auf |
| 5 | `.claude-plugin/` | Plugin, Marktplatz und Hinweis beim Sitzungsstart |
| 6 | `scripts/`, `tests/` | Prüfungen und ihre Tests |

## Änderungen

- Ein Branch, ein Thema. Commits konventionell: `feat:`, `fix:`, `chore:`, `docs:`.
- Vor jedem Pull Request läuft `bash scripts/check.sh` grün.
- Kommt ein Agent dazu, steht seine Datei auch in `.claude-plugin/plugin.json`; `scripts/check-agenten.sh` prüft das.
- **Versionierung:** SemVer-Tags (`vX.Y.Z`) und `CHANGELOG.md`. Jeder Pull Request trägt seine Änderung unter „Unveröffentlicht“ ein. Die Version in `plugin.json` wird mit dem Tag angehoben.
