# Examples

## Storage date

This script asks for the content and prints it with today's date.

```yaml
script:
  pantry_label:
    alias: Print pantry label
    fields:
      content:
        name: Content
        required: true
        selector:
          text:
    sequence:
      - action: nelko_p21.print_text
        data:
          text: |
            {{ content }}
            {{ now().strftime('%Y-%m-%d') }}
```

## Printing from a dashboard

Create a text helper `input_text.label` under **Settings > Devices & services > Helpers** and add this
card:

```yaml
type: vertical-stack
cards:
  - type: entities
    entities:
      - input_text.label
  - type: button
    name: Print label
    icon: mdi:printer
    tap_action:
      action: perform-action
      perform_action: script.print_label
```

Actions on cards do not evaluate templates. A script reads the helper instead:

```yaml
script:
  print_label:
    alias: Print label
    sequence:
      - action: nelko_p21.print_text
        data:
          text: "{{ states('input_text.label') }}"
```

## Guest Wi-Fi

```yaml
action: nelko_p21.print_text
data:
  text: Guest Wi-Fi
  qr_code: WIFI:T:WPA;S:MyGuestNetwork;P:MyPassword;;
```
