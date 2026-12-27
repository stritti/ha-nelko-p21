# Recommended hardware

The printer needs a counterpart that can **connect** to it. Receiving data is not enough. It also has
to be close to the printer.

| Situation | Recommendation |
|---|---|
| Network cable available near the printer | [ESPHome proxy with Ethernet](#ethernet-proxy) |
| Only Wi-Fi near the printer | [ESP32 as a Wi-Fi proxy](#wi-fi-proxy) |
| Printer is next to the Home Assistant host | [USB adapter](#usb-adapter) |
| Home Assistant runs in a virtual machine | Proxy, because USB pass-through often causes problems |

::: info
These recommendations follow the information from
[Home Assistant](https://www.home-assistant.io/connectivity/bluetooth/) and
[ESPHome](https://esphome.io/components/bluetooth_proxy/) as of December 2026. None of the devices has
been verified with a real Nelko P21 yet.
:::

## Ethernet proxy

**Olimex ESP32-POE-ISO-EA**: The Home Assistant developers test with this device themselves. The cable
keeps the radio free for Bluetooth, and the antenna is external. With PoE, a single cable is enough.
Do not pick the **WROVER-EA** variant, the ready-made ESPHome firmware does not fit it.

Ready-made ESPHome firmware also exists for the GL.iNet GL-S10, LilyGO T-ETH-POE and Wireless-Tag
WT32-ETH01.

The **Home Assistant Connect AUX-2** works without flashing firmware (€59, Ethernet with PoE or
Wi-Fi). Its product pages do not state explicitly whether it can make connections or only receives.
Clarify this before you buy one.

## Wi-Fi proxy

A simple ESP32 board with a USB power supply is the cheapest way to start and sufficient for a printer
you use occasionally. Ready-made firmware exists for the ESP32, ESP32-S3, ESP32-C3 and ESP32-C6.

::: warning Do not confuse it with the ESP8266
The ESP8266 (for example D1 mini or NodeMCU v2) and the ESP32-S2 have no Bluetooth.
:::

## Setting up a proxy

1. Connect the proxy to a computer by USB.
2. Open the [ready-made ESPHome projects](https://esphome.io/projects/?type=bluetooth) in Chrome or
   Edge, choose the device and install the firmware.
3. Place the proxy close to the printer and connect it to power and the network.
4. In Home Assistant, go to **Settings > Devices & services** and add the discovered ESPHome device.
5. [Set up the printer](./installation#setting-up-the-printer).

The ready-made firmware already allows connections. Your own configuration needs:

```yaml
esp32_ble_tracker:

bluetooth_proxy:
  active: true
```

## USB adapter

Adapters with the **CSR8510A10** chipset are a good choice, for example the **Feasycom FSC-BP119** with
an external antenna. According to Home Assistant, they connect fastest and need no additional drivers.
Unbranded clones labelled "CSR 4.0", however, are listed as unsupported.

Adapters with a Realtek RTL8761BU, such as the ASUS USB-BT500 or Plugable USB-BT5, work as well. But
connecting can take 30 seconds or longer, and after a failure you may have to unplug them and plug
them in again.

Use a short, shielded extension cable and a USB 2.0 port. USB 3.0 interferes with Bluetooth.

## Not suitable

| Device | Reason |
|---|---|
| Shelly (Gen2 or newer) as a proxy | only receives, makes no connections |
| SMLIGHT SLZB-U as a proxy | only receives, makes no connections |
| tp-link UB400 and UB500 | listed as unsupported by Home Assistant |
