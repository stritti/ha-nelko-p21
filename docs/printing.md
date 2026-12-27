# Printing

## Text and QR code

![Label with the text Screws M4 × 20](/label-text-en.png)

```yaml
action: nelko_p21.print_text
data:
  text: Screws M4 × 20
```

With `qr_code`, a QR code is placed to the left of the text. Without `text`, it is printed on its own.

![Label with a QR code and two lines of text](/label-qr-en.png)

```yaml
action: nelko_p21.print_text
data:
  text: |
    Strawberry jam
    2026-08-12
  qr_code: https://example.org/pantry/42
```

| Field | Default | Meaning |
|---|---|---|
| `text` | | Text to print, can have several lines |
| `qr_code` | | Content of the QR code |
| `font_size` | largest that fits | Font size in dots, 8 dots are 1 mm |
| `align` | `center` | `left`, `center` or `right` |

## Images

```yaml
action: nelko_p21.print_image
data:
  file_path: /config/www/logo.png
  dither: false
```

| Field | Default | Meaning |
|---|---|---|
| `image_entity` | | Image or camera entity |
| `file_path` | | File on the Home Assistant host, instead of an entity |
| `dither` | `true` | Renders halftones. Turn it off for logos and line art. |

Landscape images are rotated. Files must be in a folder Home Assistant is allowed to read
(`allowlist_external_dirs`). `/config/www` is always allowed.

## Common fields

| Field | Default | Meaning |
|---|---|---|
| `copies` | `1` | Number of labels, 1 to 50 |
| `density` | `15` | Print darkness, 1 to 15 |
| `label_width`, `label_length` | from the roll | Label size in mm, only together |
| `preview` | `false` | Only updates **Last label**, without printing |
| `device_id` | | Only needed with more than one printer |

The print head is 12 mm wide. Labels that are 14 mm wide therefore keep a margin.
