# Development

```bash
pip install -r requirements_test.txt
pytest          # tests with a simulated printer
ruff check .

npm ci
npm run docs:dev   # these pages on your computer
```

## Languages

The documentation exists in English (`docs/`) and German (`docs/de/`) with the same file names. The
texts shown in Home Assistant are in `custom_components/nelko_p21/translations/`. Change both languages
together.

## Versions

[Release Please](https://github.com/googleapis/release-please) collects the changes on `main` in a
release pull request. Merging it creates the tag, the GitHub release and `CHANGELOG.md`, and raises the
version in `manifest.json`. Commits follow the
[Conventional Commits](https://www.conventionalcommits.org/en/):

| Prefix | Effect before 1.0 |
|---|---|
| `fix:` | 0.1.0 becomes 0.1.1 |
| `feat:` | 0.1.0 becomes 0.2.0 |
| `feat!:` | 0.1.0 becomes 0.2.0, marked as breaking |
| `docs:`, `chore:`, `ci:` | no release |

GitHub does not run checks for the release pull request, because it is created with the default token.
The changes in it have already been checked on `main`.

## Protocol

The printer protocol is described in
[nelko-p21-print](https://github.com/merlinschumacher/nelko-p21-print). The protocol and parts of the
code come from there. The integration therefore has the same licence, AGPL-3.0.
