# Voraussetzungen

- Nelko P21 oder P22
- Home Assistant 2026.10 oder neuer
- Bluetooth-Hardware, die sich mit dem Drucker verbinden kann

::: warning Noch nicht am echten Gerät geprüft
Die Integration ist mit einem simulierten Drucker getestet. Er antwortet mit Daten aus einem
Bluetooth-Mitschnitt des Ausgangsprojekts. Rückmeldungen zu echten Geräten sind willkommen.
:::

## Bluetooth-Hardware

| Hardware | Geeignet | Verbindung |
|---|---|---|
| Adapter am Home-Assistant-Rechner | ja | Classic und LE |
| ESPHome-Proxy mit aktiven Verbindungen | ja | LE |
| Shelly als Proxy | nein | leitet nur Empfangenes weiter |

Der Adapter oder Proxy muss in Reichweite des Druckers sein. Welche Geräte sich anbieten, steht in der
[Hardware-Empfehlung](./hardware).

## Ein Gerät zur Zeit

Der Drucker nimmt nur eine Verbindung an. Solange das Handy mit ihm verbunden ist, erreicht Home
Assistant ihn nicht.
