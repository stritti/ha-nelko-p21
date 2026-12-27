# Nelko P21 für Home Assistant

[English](README.md) | **Deutsch**

Integration für die Etikettendrucker Nelko P21 und P22. Sie druckt Texte, QR-Codes und Bilder
lokal über Bluetooth, ohne Hersteller-App und Cloud.

> **Stand:** Die Integration ist mit einem simulierten Drucker getestet, der die Antworten aus dem
> Bluetooth-Mitschnitt des Ausgangsprojekts liefert. Ein Test mit einem echten Gerät steht aus.

**[Dokumentation](https://stritti.github.io/ha-nelko-p21/de/)**

## Voraussetzungen

- Home Assistant 2026.10 oder neuer
- Eine Bluetooth-Verbindung in Reichweite des Druckers:

| Hardware | Geeignet |
|---|---|
| Bluetooth-Adapter am Home-Assistant-Rechner | ja (Classic und LE) |
| ESPHome-Bluetooth-Proxy mit aktiven Verbindungen | ja (LE) |
| Shelly als Bluetooth-Proxy | nein, leitet nur Empfangenes weiter |

Geeignete Geräte nennt die [Hardware-Empfehlung](https://stritti.github.io/ha-nelko-p21/de/hardware).
Der Drucker nimmt nur eine Verbindung an. Solange das Handy verbunden ist, erreicht Home Assistant
ihn nicht.

## Installation

1. Repository im Marketplace von Home Assistant öffnen und **Installieren** wählen:

   [![Im Marketplace öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=stritti&repository=ha-nelko-p21&category=integration)

2. Drucker einschalten, vom Handy trennen und die Integration einrichten:

   [![Integration einrichten](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=nelko_p21)

Der Marketplace gehört seit Version 2026.11 zu Home Assistant und ersetzt HACS. Die Installation mit
2026.10, die Installation von Hand und Hinweise zum Koppeln stehen in der
[Dokumentation](https://stritti.github.io/ha-nelko-p21/de/installation).

## Drucken

```yaml
action: nelko_p21.print_text
data:
  text: |
    Erdbeermarmelade
    {{ now().strftime('%d.%m.%Y') }}
  qr_code: https://example.org/vorrat/42
```

```yaml
action: nelko_p21.print_image
data:
  image_entity: image.mein_logo   # oder file_path: /config/www/logo.png
  dither: false                   # für Logos und Strichzeichnungen
```

Alle Felder stehen unter [Drucken](https://stritti.github.io/ha-nelko-p21/de/printing), die Entitäten
und Optionen unter [Entitäten und Optionen](https://stritti.github.io/ha-nelko-p21/de/entities).

## Entwicklung

```bash
pip install -r requirements_test.txt
pytest
```

Mehr unter [Entwicklung](https://stritti.github.io/ha-nelko-p21/de/development).

## Herkunft und Lizenz

Protokoll und Teile des Codes stammen aus
[merlinschumacher/nelko-p21-print](https://github.com/merlinschumacher/nelko-p21-print) und wurden im
Dezember 2026 für Home Assistant angepasst. Lizenz: AGPL-3.0, siehe `LICENSE`. Die Schrift DejaVu
Sans hat eine eigene Lizenz (`custom_components/nelko_p21/fonts/LICENSE_DEJAVU`).
