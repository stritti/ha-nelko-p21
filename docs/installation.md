# Installation

Prüfe zuerst, ob deine [Bluetooth-Hardware](./voraussetzungen#bluetooth-hardware) geeignet ist.

## Über HACS

[![In HACS öffnen](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=stritti&repository=ha-nelko-p21&category=integration)

1. Den Button anklicken und das Repository in HACS hinzufügen.
2. **Herunterladen** wählen und Home Assistant neu starten.

Ohne Button: In HACS das Menü oben rechts öffnen, **Benutzerdefinierte Repositories** wählen und
`https://github.com/stritti/ha-nelko-p21` mit dem Typ **Integration** hinzufügen.

## Von Hand

1. Das [Repository als ZIP](https://github.com/stritti/ha-nelko-p21/releases) herunterladen.
2. Den Ordner `custom_components/nelko_p21` nach `/config/custom_components/nelko_p21` kopieren.
3. Home Assistant neu starten.

## Drucker einrichten

1. Drucker einschalten und vom Handy trennen.
2. **Einstellungen > Geräte & Dienste** öffnen. Der Drucker erscheint dort meist von selbst.
3. Sonst den Button anklicken oder **Integration hinzufügen > Nelko P21** wählen und den Drucker auswählen oder seine
   Bluetooth-Adresse eingeben.

   [![Integration einrichten](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=nelko_p21)

Verlangt ein lokaler Adapter eine Kopplung, hilft einmalig dieser Befehl im Terminal des Hosts. Eine
PIN gibt es nicht.

```bash
bluetoothctl pair AA:BB:CC:DD:EE:FF
```
