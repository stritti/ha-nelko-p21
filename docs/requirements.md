# Requirements

- Nelko P21 or P22
- Home Assistant 2026.10 or newer
- Bluetooth hardware that can connect to the printer

::: warning Not yet verified on a real device
The integration is tested with a simulated printer. It answers with data from a Bluetooth recording
of the original project. Feedback on real devices is welcome.
:::

## Bluetooth hardware

| Hardware | Suitable | Connection |
|---|---|---|
| Adapter on the Home Assistant host | yes | Classic and LE |
| ESPHome proxy with active connections | yes | LE |
| Shelly as a proxy | no | only forwards what it receives |

The adapter or proxy must be within range of the printer. See
[Recommended hardware](./hardware) for devices to choose from.

## One device at a time

The printer accepts a single connection. Home Assistant cannot reach it while your phone is
connected.
