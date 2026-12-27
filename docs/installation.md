# Installation

First check that your [Bluetooth hardware](./requirements#bluetooth-hardware) is suitable.

## From the Marketplace

[![Open in the Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=stritti&repository=ha-nelko-p21&category=integration)

1. Click the button. It opens the repository in your own Home Assistant.
2. Select **Install** and restart Home Assistant if it asks you to.

Without the button: go to **Settings > Marketplace**, select **Add from link** in the upper-right
corner and enter `stritti/ha-nelko-p21`.

::: tip Home Assistant 2026.10
The Marketplace has been part of Home Assistant since version 2026.11 and replaces HACS. On 2026.10,
add `https://github.com/stritti/ha-nelko-p21` to HACS as a custom repository of the type
**Integration**.
:::

## Manually

1. Download the [repository as a ZIP file](https://github.com/stritti/ha-nelko-p21/releases).
2. Copy the folder `custom_components/nelko_p21` to `/config/custom_components/nelko_p21`.
3. Restart Home Assistant.

## Setting up the printer

1. Switch the printer on and disconnect it from your phone.
2. Go to **Settings > Devices & services**. The printer usually shows up there by itself.
3. If it does not, click the button or select **Add integration > Nelko P21**. Then choose the printer
   or enter its Bluetooth address.

   [![Set up the integration](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=nelko_p21)

If a local adapter requires pairing, run this command once in a terminal on the host. There is no PIN.

```bash
bluetoothctl pair AA:BB:CC:DD:EE:FF
```
