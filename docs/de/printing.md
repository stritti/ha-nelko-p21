# Drucken

## Text und QR-Code

![Etikett mit der Aufschrift Schrauben M4 × 20](/label-text-de.png)

```yaml
action: nelko_p21.print_text
data:
  text: Schrauben M4 × 20
```

Mit `qr_code` steht links vom Text ein QR-Code. Ohne `text` wird er allein gedruckt.

![Etikett mit QR-Code und zwei Zeilen Text](/label-qr-de.png)

```yaml
action: nelko_p21.print_text
data:
  text: |
    Erdbeermarmelade
    12.08.2026
  qr_code: https://example.org/vorrat/42
```

| Feld | Standard | Bedeutung |
|---|---|---|
| `text` | | Zu druckender Text, auch mehrzeilig |
| `qr_code` | | Inhalt des QR-Codes |
| `font_size` | größte passende | Schriftgröße in Punkten, 8 Punkte sind 1 mm |
| `align` | `center` | `left`, `center` oder `right` |

## Bilder

```yaml
action: nelko_p21.print_image
data:
  file_path: /config/www/logo.png
  dither: false
```

| Feld | Standard | Bedeutung |
|---|---|---|
| `image_entity` | | Bild- oder Kamera-Entität |
| `file_path` | | Datei auf dem Home-Assistant-Rechner, statt einer Entität |
| `dither` | `true` | Rastert Graustufen. Für Logos und Strichzeichnungen ausschalten. |

Querformatige Bilder werden gedreht. Dateien müssen in einem Ordner liegen, den Home Assistant lesen
darf (`allowlist_external_dirs`). `/config/www` ist immer erlaubt.

## Gemeinsame Felder

| Feld | Standard | Bedeutung |
|---|---|---|
| `copies` | `1` | Anzahl, 1 bis 50 |
| `density` | `15` | Druckstärke, 1 bis 15 |
| `label_width`, `label_length` | von der Rolle | Etikettengröße in mm, nur zusammen |
| `preview` | `false` | Aktualisiert nur **Letztes Etikett**, ohne zu drucken |
| `device_id` | | Nur bei mehreren Druckern nötig |

Der Druckkopf ist 12 mm breit. Auf 14 mm breiten Etiketten bleibt deshalb ein Rand.
