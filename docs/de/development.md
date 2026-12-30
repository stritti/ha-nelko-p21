# Entwicklung

```bash
pip install -r requirements_test.txt
pytest          # Tests mit simuliertem Drucker
ruff check .

npm ci
npm run docs:dev   # diese Seiten lokal
```

## Sprachen

Die Dokumentation gibt es auf Englisch (`docs/`) und Deutsch (`docs/de/`) mit gleichen Dateinamen. Die
Texte in Home Assistant stehen in `custom_components/nelko_p21/translations/`. Ändere immer beide
Sprachen zusammen.

## Versionen

[Release Please](https://github.com/googleapis/release-please) sammelt die Änderungen auf `main` in
einem Release-PR. Wird er gemergt, entstehen Tag, GitHub-Release und `CHANGELOG.md`, und die Version
in `manifest.json` steigt. Dafür folgen Commits den
[Conventional Commits](https://www.conventionalcommits.org/de/):

| Präfix | Wirkung vor 1.0 |
|---|---|
| `fix:` | 0.1.0 wird 0.1.1 |
| `feat:` | 0.1.0 wird 0.2.0 |
| `feat!:` | 0.1.0 wird 0.2.0, als inkompatibel markiert |
| `docs:`, `chore:`, `ci:` | kein Release |

GitHub startet für den Release-PR keine Prüfungen, weil er mit dem Standard-Token entsteht. Die
Änderungen darin sind auf `main` bereits geprüft.

## Abhängigkeiten

Dependabot prüft einmal im Monat die GitHub Actions, die npm-Pakete der Dokumentation, `ruff` und
`segno` und öffnet Pull Requests.

- `segno` steht auch in `manifest.json`. Dependabot ändert diese Datei nicht. Deshalb schlagen die
  Tests in seinem Pull Request fehl, bis du die Version auch dort anhebst. Nimm dafür einen Commit mit
  `fix(deps):`, damit das Update veröffentlicht wird.
- Die übrigen Versionen in `requirements_test.txt` gehören zu einem Home-Assistant-Release. Hebe sie
  von Hand gemeinsam an.
- `hassfest@master` und `hacs/action@main` folgen ihren Branches und brauchen keine Updates.

## Protokoll

Das Druckerprotokoll ist im Projekt
[nelko-p21-print](https://github.com/merlinschumacher/nelko-p21-print) beschrieben. Protokoll und
Teile des Codes stammen von dort. Die Integration steht deshalb unter derselben Lizenz, AGPL-3.0.
