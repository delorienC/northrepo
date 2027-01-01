# Changelog

Alle nennenswerten Änderungen an Northrepo. Aufbau nach [Keep a Changelog](https://keepachangelog.com/de/1.1.0/), Versionen nach [SemVer](https://semver.org/lang/de/).

## Unveröffentlicht

- README sagt klar, dass keine Erlaubnis für kommerzielle Nutzung angeboten wird. Die Lizenz ist unverändert.

## 0.1.0 — 20.12.2026

- Git-Wächter: erkennt auch ungewöhnlich geschriebene Pushes (`ma""in`, `m\ain`) und fragt nach, wenn ein Push nicht eindeutig lesbar ist (Variablen, Muster, Aliase, `xargs`). Ist er abgeschaltet oder geändert, steht das beim Start der Sitzung da.
- README nennt die Grenzen von Wächter und Agenten genauer.
- README empfiehlt ein eigenes GitHub-Konto für Claude.
- Name Northrepo und Banner mit Wegweiser.
- Erste Fassung: 13 Agenten, anpassbare Regeln, drei Skills und ein Git-Wächter als Plugin für Claude Code.
