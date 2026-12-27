# Hardware-Empfehlung

Der Drucker braucht eine Gegenstelle, die sich mit ihm **verbinden** kann. Nur Daten zu empfangen
reicht nicht. Entscheidend ist außerdem, dass sie nah am Drucker steht.

| Situation | Empfehlung |
|---|---|
| Netzwerkkabel am Standort vorhanden | [ESPHome-Proxy mit Ethernet](#proxy-mit-ethernet) |
| Nur WLAN am Standort | [ESP32 als WLAN-Proxy](#proxy-mit-wlan) |
| Drucker steht neben dem Home-Assistant-Rechner | [USB-Adapter](#usb-adapter) |
| Home Assistant läuft in einer virtuellen Maschine | Proxy, denn durchgereichte USB-Adapter machen oft Probleme |

::: info
Die Empfehlungen folgen den Angaben von
[Home Assistant](https://www.home-assistant.io/connectivity/bluetooth/) und
[ESPHome](https://esphome.io/components/bluetooth_proxy/), Stand Dezember 2026. Mit einem echten
Nelko P21 ist noch keines der Geräte geprüft.
:::

## Proxy mit Ethernet

**Olimex ESP32-POE-ISO-EA**: Die Entwickler von Home Assistant testen selbst mit diesem Gerät. Das
Kabel hält den Funk für Bluetooth frei, die Antenne ist extern. Mit PoE genügt ein einziges Kabel.
Nimm nicht die Variante **WROVER-EA**, die fertige ESPHome-Firmware passt nicht dazu.

Ebenfalls mit fertiger ESPHome-Firmware: GL.iNet GL-S10, LilyGO T-ETH-POE und Wireless-Tag
WT32-ETH01.

Ohne Aufspielen von Firmware kommt der **Home Assistant Connect AUX-2** aus (59 €, Ethernet mit PoE
oder WLAN). Ob er Verbindungen aufbaut oder nur empfängt, geben die Produktseiten nicht ausdrücklich
an. Kläre das vor dem Kauf.

## Proxy mit WLAN

Ein einfaches ESP32-Board mit USB-Netzteil ist der günstigste Einstieg und für einen gelegentlich
genutzten Drucker ausreichend. Es gibt fertige Firmware für ESP32, ESP32-S3, ESP32-C3 und ESP32-C6.

::: warning Nicht mit dem ESP8266 verwechseln
Der ESP8266 (z. B. D1 mini, NodeMCU v2) und der ESP32-S2 haben kein Bluetooth.
:::

## Proxy einrichten

1. Den Proxy per USB an einen Computer anschließen.
2. In Chrome oder Edge die [fertigen ESPHome-Projekte](https://esphome.io/projects/?type=bluetooth)
   öffnen, das Gerät wählen und die Firmware installieren.
3. Den Proxy nahe am Drucker aufstellen und mit Strom und Netzwerk verbinden.
4. In Home Assistant unter **Einstellungen > Geräte & Dienste** das gefundene ESPHome-Gerät
   hinzufügen.
5. Den [Drucker einrichten](./installation#drucker-einrichten).

Die fertige Firmware erlaubt Verbindungen bereits. In einer eigenen Konfiguration gehört dazu:

```yaml
esp32_ble_tracker:

bluetooth_proxy:
  active: true
```

## USB-Adapter

Gut geeignet sind Adapter mit dem Chipsatz **CSR8510A10**, zum Beispiel der **Feasycom FSC-BP119**
mit externer Antenne. Sie verbinden sich laut Home Assistant am schnellsten und brauchen keine
zusätzlichen Treiber. Namenlose Nachbauten mit der Aufschrift „CSR 4.0“ sind dagegen als nicht
unterstützt gelistet.

Adapter mit Realtek RTL8761BU, etwa ASUS USB-BT500 oder Plugable USB-BT5, funktionieren ebenfalls.
Der Verbindungsaufbau kann aber 30 Sekunden oder länger dauern, und nach einem Fehler muss man sie
eventuell neu einstecken.

Stecke den Adapter über ein kurzes, geschirmtes Verlängerungskabel in einen USB-2.0-Anschluss. USB
3.0 stört Bluetooth.

## Nicht geeignet

| Gerät | Grund |
|---|---|
| Shelly (ab Gen2) als Proxy | empfängt nur, baut keine Verbindungen auf |
| SMLIGHT SLZB-U als Proxy | empfängt nur, baut keine Verbindungen auf |
| tp-link UB400 und UB500 | von Home Assistant als nicht unterstützt gelistet |
