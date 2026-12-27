# Nelko P21 for Home Assistant

**English** | [Deutsch](README.de.md)

Integration for the Nelko P21 and P22 label printers. It prints text, QR codes and images locally over
Bluetooth, without the vendor app or a cloud.

> **Status:** The integration is tested with a simulated printer that answers with data from the
> Bluetooth recording of the original project. A test with a real device is still pending.

**[Documentation](https://stritti.github.io/ha-nelko-p21/)**

## Requirements

- Home Assistant 2026.10 or newer
- A Bluetooth connection within range of the printer:

| Hardware | Suitable |
|---|---|
| Bluetooth adapter on the Home Assistant host | yes (Classic and LE) |
| ESPHome Bluetooth proxy with active connections | yes (LE) |
| Shelly as a Bluetooth proxy | no, only forwards what it receives |

See [Recommended hardware](https://stritti.github.io/ha-nelko-p21/hardware) for devices to choose from.
The printer accepts a single connection. Home Assistant cannot reach it while your phone is connected.

## Installation

1. Open the repository in the Marketplace of Home Assistant and select **Install**:

   [![Open in the Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=stritti&repository=ha-nelko-p21&category=integration)

2. Switch the printer on, disconnect it from your phone and set up the integration:

   [![Set up the integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=nelko_p21)

The Marketplace has been part of Home Assistant since version 2026.11 and replaces HACS. See the
[documentation](https://stritti.github.io/ha-nelko-p21/installation) for installing on 2026.10,
installing manually and pairing.

## Printing

```yaml
action: nelko_p21.print_text
data:
  text: |
    Strawberry jam
    {{ now().strftime('%Y-%m-%d') }}
  qr_code: https://example.org/pantry/42
```

```yaml
action: nelko_p21.print_image
data:
  image_entity: image.my_logo   # or file_path: /config/www/logo.png
  dither: false                 # for logos and line art
```

All fields are described under [Printing](https://stritti.github.io/ha-nelko-p21/printing), and the
entities and options under [Entities and options](https://stritti.github.io/ha-nelko-p21/entities).

## Development

```bash
pip install -r requirements_test.txt
pytest
```

More under [Development](https://stritti.github.io/ha-nelko-p21/development).

## Origin and licence

The protocol and parts of the code come from
[merlinschumacher/nelko-p21-print](https://github.com/merlinschumacher/nelko-p21-print) and were adapted
for Home Assistant in December 2026. Licence: AGPL-3.0, see `LICENSE`. The DejaVu Sans font has its own
licence (`custom_components/nelko_p21/fonts/LICENSE_DEJAVU`).
