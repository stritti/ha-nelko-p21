# Troubleshooting

## No Bluetooth hardware can connect

Home Assistant does not receive the printer, or only through a proxy that cannot make connections, such
as a Shelly. You need [suitable hardware](./hardware) within range.

## Could not connect

- Is the printer switched on? It switches itself off after a while.
- Is your phone still connected? Disconnect it in the Bluetooth settings.
- Does it help to choose Bluetooth LE or Classic in the options?

## The label size is unknown

The roll has no readable tag. Set `label_width` and `label_length` in the action, or enter the size in
the options.

## Enabling the log

```yaml
logger:
  logs:
    custom_components.nelko_p21: debug
```

Report problems with the log as an [issue on GitHub](https://github.com/stritti/ha-nelko-p21/issues).
Remove the Bluetooth address first.
