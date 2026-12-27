# Entitäten und Optionen

| Entität | Bedeutung |
|---|---|
| Status | Bereit, Deckel offen, Papier leer und weitere |
| Etikettenrolle | Größe der eingelegten Rolle, Farbe und Papierart als Attribute |
| Letztes Etikett | Bild des zuletzt gedruckten oder als Vorschau erzeugten Etiketts |
| Akku, Lädt | Ladestand. Beim Laden meldet der Drucker immer 99 %. |
| Signalton | Piepen ein- oder ausschalten |
| Automatisch ausschalten | Nie, nach 15, 30 oder 60 Minuten |
| Aktualisieren | Liest den Zustand sofort |
| Testseite drucken | Druckt die eingebaute Testseite |

## Wann der Drucker abgefragt wird

Der Drucker piept bei jeder Verbindung. Home Assistant verbindet sich deshalb nur beim Drucken, beim
Ändern einer Einstellung, über **Aktualisieren** und beim Start, falls der Drucker in Reichweite ist.
Dazwischen zeigen die Entitäten den letzten bekannten Stand.

## Optionen

| Option | Standard | Bedeutung |
|---|---|---|
| Verbindung | Automatisch | Bluetooth LE oder Classic erzwingen |
| Abfrageintervall | 0 Minuten | Regelmäßig abfragen, 0 schaltet es aus |
| Etikettengröße ohne Chip | leer | Größe für Rollen, die der Drucker nicht erkennt |
