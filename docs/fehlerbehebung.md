# Fehlerbehebung

## Keine Bluetooth-Hardware kann sich verbinden

Home Assistant empfängt den Drucker nicht oder nur über einen Proxy, der keine Verbindungen aufbauen
kann, etwa einen Shelly. Nötig ist [geeignete Hardware](./voraussetzungen#bluetooth-hardware) in
Reichweite.

## Keine Verbindung möglich

- Ist der Drucker eingeschaltet? Er schaltet sich nach einiger Zeit selbst aus.
- Ist das Handy noch verbunden? Trenne es in den Bluetooth-Einstellungen.
- Hilft es, in den Optionen Bluetooth LE oder Classic fest einzustellen?

## Die Etikettengröße ist unbekannt

Die Rolle hat keinen lesbaren Chip. Gib `label_width` und `label_length` in der Aktion an oder trage
die Größe in den Optionen ein.

## Protokoll einschalten

```yaml
logger:
  logs:
    custom_components.nelko_p21: debug
```

Melde Fehler mit dem Protokoll als
[Issue auf GitHub](https://github.com/stritti/ha-nelko-p21/issues). Entferne vorher die
Bluetooth-Adresse.
