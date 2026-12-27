# Entities and options

| Entity | Meaning |
|---|---|
| Status | Ready, lid open, out of paper and more |
| Label roll | Size of the loaded roll, with colour and paper type as attributes |
| Last label | Image of the label printed or previewed last |
| Battery, Charging | Charge level. The printer always reports 99 % while charging. |
| Beep | Turn the beep on or off |
| Auto power-off | Never, or after 15, 30 or 60 minutes |
| Refresh | Reads the state immediately |
| Print test page | Prints the built-in test page |

## When the printer is queried

The printer beeps on every connection. Home Assistant therefore only connects when you print, change a
setting or press **Refresh**, and at startup if the printer is in range. In between, the entities show
the last known state.

## Options

| Option | Default | Meaning |
|---|---|---|
| Connection | Automatic | Force Bluetooth LE or Classic |
| Query interval | 0 minutes | Query regularly, 0 turns this off |
| Label size without tag | empty | Size for rolls the printer does not recognise |
