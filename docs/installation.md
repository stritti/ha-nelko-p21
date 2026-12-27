# Installation

Prüfe zuerst, ob deine [Bluetooth-Hardware](./voraussetzungen#bluetooth-hardware) geeignet ist.

## Über den Marketplace

[![Im Marketplace öffnen](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=stritti&repository=ha-nelko-p21&category=integration)

1. Den Button anklicken. Er öffnet das Repository im eigenen Home Assistant.
2. **Installieren** wählen und Home Assistant neu starten, falls es dazu auffordert.

Ohne Button: **Einstellungen > Marketplace** öffnen, oben rechts **Über Link hinzufügen** wählen und
`stritti/ha-nelko-p21` eingeben.

::: tip Home Assistant 2026.10
Der Marketplace gehört seit Version 2026.11 zu Home Assistant und ersetzt HACS. Mit 2026.10 fügst du
`https://github.com/stritti/ha-nelko-p21` in HACS als benutzerdefiniertes Repository vom Typ
**Integration** hinzu.
:::

## Von Hand

1. Das [Repository als ZIP](https://github.com/stritti/ha-nelko-p21/releases) herunterladen.
2. Den Ordner `custom_components/nelko_p21` nach `/config/custom_components/nelko_p21` kopieren.
3. Home Assistant neu starten.

## Drucker einrichten

1. Drucker einschalten und vom Handy trennen.
2. **Einstellungen > Geräte & Dienste** öffnen. Der Drucker erscheint dort meist von selbst.
3. Sonst den Button anklicken oder **Integration hinzufügen > Nelko P21** wählen. Dann den Drucker
   auswählen oder seine Bluetooth-Adresse eingeben.

   [![Integration einrichten](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=nelko_p21)

Verlangt ein lokaler Adapter eine Kopplung, hilft einmalig dieser Befehl im Terminal des Hosts. Eine
PIN gibt es nicht.

```bash
bluetoothctl pair AA:BB:CC:DD:EE:FF
```
