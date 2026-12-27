# Beispiele

## Haltbarkeitsdatum

Das Skript fragt nach dem Inhalt und druckt ihn mit dem heutigen Datum.

```yaml
script:
  vorrat_etikett:
    alias: Vorratsetikett drucken
    fields:
      inhalt:
        name: Inhalt
        required: true
        selector:
          text:
    sequence:
      - action: nelko_p21.print_text
        data:
          text: |
            {{ inhalt }}
            {{ now().strftime('%d.%m.%Y') }}
```

## Drucken vom Dashboard

Lege unter **Einstellungen > Geräte & Dienste > Helfer** einen Texthelfer
`input_text.etikett` an und füge diese Karte ein:

```yaml
type: vertical-stack
cards:
  - type: entities
    entities:
      - input_text.etikett
  - type: button
    name: Etikett drucken
    icon: mdi:printer
    tap_action:
      action: perform-action
      perform_action: script.etikett_drucken
```

Aktionen auf Karten werten keine Vorlagen aus. Deshalb liest ein Skript den Helfer:

```yaml
script:
  etikett_drucken:
    alias: Etikett drucken
    sequence:
      - action: nelko_p21.print_text
        data:
          text: "{{ states('input_text.etikett') }}"
```

## WLAN-Zugang für Gäste

```yaml
action: nelko_p21.print_text
data:
  text: Gäste-WLAN
  qr_code: WIFI:T:WPA;S:MeinGastnetz;P:MeinPasswort;;
```
