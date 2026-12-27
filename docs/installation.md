# Installation

Prüfe zuerst, ob deine [Bluetooth-Hardware](./voraussetzungen#bluetooth-hardware) geeignet ist.

## Über HACS

1. In HACS das Menü oben rechts öffnen und **Benutzerdefinierte Repositories** wählen.
2. `https://github.com/stritti/ha-nelko-p21` mit dem Typ **Integration** hinzufügen.
3. **Nelko P21 Label Printer** herunterladen und Home Assistant neu starten.

## Von Hand

1. Das [Repository als ZIP](https://github.com/stritti/ha-nelko-p21/releases) herunterladen.
2. Den Ordner `custom_components/nelko_p21` nach `/config/custom_components/nelko_p21` kopieren.
3. Home Assistant neu starten.

## Drucker einrichten

1. Drucker einschalten und vom Handy trennen.
2. **Einstellungen > Geräte & Dienste** öffnen. Der Drucker erscheint dort meist von selbst.
3. Sonst **Integration hinzufügen > Nelko P21** wählen und den Drucker auswählen oder seine
   Bluetooth-Adresse eingeben.

Verlangt ein lokaler Adapter eine Kopplung, hilft einmalig dieser Befehl im Terminal des Hosts. Eine
PIN gibt es nicht.

```bash
bluetoothctl pair AA:BB:CC:DD:EE:FF
```
