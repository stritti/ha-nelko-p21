"""Tests inside Home Assistant."""

import io
from unittest.mock import patch

from PIL import Image
import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.nelko_p21.const import DOMAIN
from custom_components.nelko_p21.protocol import P21ConnectionError
from custom_components.nelko_p21.transport import NoRouteError
from homeassistant.config_entries import SOURCE_BLUETOOTH, SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr

from .conftest import ADDRESS

OTHER_ADDRESS = "11:22:33:44:55:66"


async def _call(hass, service, **data):
    await hass.services.async_call(DOMAIN, service, data, blocking=True)
    await hass.async_block_till_done()


async def _press(hass, domain, service, entity_id, **data):
    await hass.services.async_call(domain, service, {"entity_id": entity_id, **data}, blocking=True)
    await hass.async_block_till_done()


async def test_print_text_updates_entities(hass, entry, printer, hass_client):
    assert hass.states.get("sensor.nelko_p21_battery").state == "unknown"
    await _call(hass, "print_text", text="Größe M4", qr_code="abc", copies=2.0, density=10)
    [job] = printer.jobs
    assert job[:6] == (b"14", b"40", b"5", b"10", b"12", b"320")
    assert len(job[6]) == 3840
    assert job[7] == b"2"
    assert printer.closed == 1
    assert hass.states.get("sensor.nelko_p21_battery").state == "87"
    assert hass.states.get("sensor.nelko_p21_status").state == "ready"
    assert hass.states.get("sensor.nelko_p21_label_roll").state == "14 × 40 mm"
    client = await hass_client()
    response = await client.get("/api/image_proxy/image.nelko_p21_last_label")
    assert Image.open(io.BytesIO(await response.read())).size == (640, 192)


async def test_preview_does_not_connect(hass, entry, printer):
    await _call(hass, "print_text", text="Test", preview=True)
    assert not printer.jobs
    assert printer.closed == 0
    assert hass.states.get("image.nelko_p21_last_label").state != "unknown"


async def test_not_ready_prints_nothing(hass, entry, printer):
    printer.status = 0x01
    with pytest.raises(HomeAssistantError) as err:
        await _call(hass, "print_text", text="Test")
    assert err.value.translation_key == "status_lid_open"
    assert not printer.jobs
    assert printer.closed == 1
    assert hass.states.get("sensor.nelko_p21_status").state == "lid_open"


async def test_waits_while_busy(hass, entry, printer):
    printer.status_after_job = [0x20, 0x02, 0x00]
    await _call(hass, "print_text", text="Test")
    assert not printer.status_after_job


async def test_paper_runs_out_while_printing(hass, entry, printer):
    printer.status_after_job = [0x20, 0x24]
    with pytest.raises(HomeAssistantError) as err:
        await _call(hass, "print_text", text="Test")
    assert err.value.translation_key == "status_out_of_paper"
    assert len(printer.jobs) == 1
    assert hass.states.get("sensor.nelko_p21_status").state == "out_of_paper"


async def test_fault_during_self_test_updates_status(hass, entry, printer):
    await _press(hass, "button", "press", "button.nelko_p21_refresh")
    printer.status_after_job = [0x01]
    with pytest.raises(HomeAssistantError):
        await _press(hass, "button", "press", "button.nelko_p21_print_test_page")
    assert hass.states.get("sensor.nelko_p21_status").state == "lid_open"


async def test_versions_reach_the_device_and_survive_a_reload(hass, entry, printer):
    def versions():
        [device] = dr.async_entries_for_config_entry(dr.async_get(hass), entry.entry_id)
        return device.sw_version, device.hw_version

    assert versions() == (None, None)
    await _press(hass, "button", "press", "button.nelko_p21_refresh")
    assert versions() == ("4.2.4", "0.0.3")
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert versions() == ("4.2.4", "0.0.3")


async def test_own_label_size_keeps_the_gap_of_the_roll(hass, entry, printer):
    printer.roll = bytes.fromhex("0c0122030003010312152811") + bytes([14])
    await _call(hass, "print_text", text="Test", label_width=12, label_length=30)
    assert printer.jobs[0][:3] == (b"12", b"30", b"3")


async def test_roll_without_tag(hass, entry, printer):
    printer.roll = bytes([12]) + bytes(12)
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "print_text", text="Test")
    assert err.value.translation_key == "label_size_unknown"
    await _call(hass, "print_text", text="Test", label_width=12, label_length=30)
    assert printer.jobs[-1][:2] == (b"12", b"30")

    flow = await hass.config_entries.options.async_init(entry.entry_id)
    options = {"connection": "auto", "poll_minutes": 0, "label_width": 14, "label_length": 50}
    result = await hass.config_entries.options.async_configure(flow["flow_id"], options)
    assert result["type"] is FlowResultType.CREATE_ENTRY
    await hass.async_block_till_done()
    await _call(hass, "print_text", text="Test")
    assert printer.jobs[-1][:2] == (b"14", b"50")


async def test_print_image_file(hass, entry, printer, tmp_path):
    path = tmp_path / "label.png"
    Image.new("L", (320, 96), 0).save(path)
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "print_image", file_path=str(path))
    assert err.value.translation_key == "path_not_allowed"
    hass.config.allowlist_external_dirs = {str(tmp_path)}
    await _call(hass, "print_image", file_path=str(path), dither=False)
    assert set(printer.jobs[0][6]) == {0}


async def test_print_image_entity(hass, entry, printer):
    await _call(hass, "print_text", text="Test", preview=True)
    await _call(hass, "print_image", image_entity="image.nelko_p21_last_label", dither=False)
    assert len(printer.jobs) == 1


async def test_settings_and_buttons(hass, entry, printer):
    await _press(hass, "button", "press", "button.nelko_p21_refresh")
    assert hass.states.get("switch.nelko_p21_beep").state == "on"
    await _press(hass, "switch", "turn_off", "switch.nelko_p21_beep")
    assert printer.beep == 0
    assert hass.states.get("switch.nelko_p21_beep").state == "off"
    await _press(
        hass, "select", "select_option", "select.nelko_p21_auto_power_off", option="min_60"
    )
    assert printer.timer == 3
    assert hass.states.get("select.nelko_p21_auto_power_off").state == "min_60"
    await _press(hass, "button", "press", "button.nelko_p21_print_test_page")
    assert printer.jobs == [("selftest",)]


async def test_unreachable_printer(hass, entry):
    with (
        patch(
            "custom_components.nelko_p21.transport.async_connect",
            side_effect=P21ConnectionError("off"),
        ),
        pytest.raises(HomeAssistantError) as err,
    ):
        await _call(hass, "print_text", text="Test")
    assert err.value.translation_key == "communication_failed"


async def test_unload(hass, entry):
    assert await hass.config_entries.async_unload(entry.entry_id)
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "print_text", text="Test")
    assert err.value.translation_key == "printer_not_found"


@pytest.mark.parametrize(
    ("error", "key"), [(P21ConnectionError("x"), "cannot_connect"), (NoRouteError("x"), "no_route")]
)
async def test_user_flow(hass, printer, error, key):
    flow = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
    configure = hass.config_entries.flow.async_configure
    result = await configure(flow["flow_id"], {"address": "nonsense"})
    assert result["errors"] == {"address": "invalid_address"}
    with patch("custom_components.nelko_p21.transport.async_connect", side_effect=error):
        result = await configure(flow["flow_id"], {"address": ADDRESS})
    assert result["errors"] == {"base": key}
    result = await configure(flow["flow_id"], {"address": ADDRESS.lower()})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["data"] == {"address": ADDRESS}
    await hass.async_block_till_done()


async def test_bluetooth_flow(hass, printer):
    from homeassistant.components.bluetooth import BluetoothServiceInfo

    info = BluetoothServiceInfo(
        name="P21",
        address=ADDRESS,
        rssi=-60,
        manufacturer_data={},
        service_data={},
        service_uuids=["0000af30-0000-1000-8000-00805f9b34fb"],
        source="local",
    )
    flow = await hass.config_entries.flow.async_init(
        DOMAIN, context={"source": SOURCE_BLUETOOTH}, data=info
    )
    assert flow["step_id"] == "confirm"
    result = await hass.config_entries.flow.async_configure(flow["flow_id"], {})
    assert result["type"] is FlowResultType.CREATE_ENTRY
    assert result["title"] == "Nelko P21"
    await hass.async_block_till_done()


async def test_choosing_between_two_printers(hass, entry, printer):
    other = MockConfigEntry(
        domain=DOMAIN,
        title="Second",
        unique_id="11:22:33:44:55:66",
        data={"address": "11:22:33:44:55:66"},
    )
    other.add_to_hass(hass)
    assert await hass.config_entries.async_setup(other.entry_id)
    await hass.async_block_till_done()

    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "print_text", text="Test", preview=True)
    assert err.value.translation_key == "printer_ambiguous"
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, "print_text", text="Test", preview=True, device_id="unknown")
    assert err.value.translation_key == "printer_not_found"

    [device] = dr.async_entries_for_config_entry(dr.async_get(hass), other.entry_id)
    await _call(hass, "print_text", text="Test", preview=True, device_id=device.id)
    assert hass.states.get("image.second_last_label").state != "unknown"
    assert hass.states.get("image.nelko_p21_last_label").state == "unknown"


@pytest.mark.parametrize(
    ("service", "data", "key"),
    [
        ("print_text", {"text": "  "}, "nothing_to_print"),
        ("print_text", {"text": "wort " * 200}, "text_too_long"),
        ("print_image", {"file_path": "/allowed/missing.png"}, "file_not_readable"),
    ],
)
async def test_invalid_content(hass, entry, printer, service, data, key):
    hass.config.allowlist_external_dirs = {"/allowed"}
    with pytest.raises(ServiceValidationError) as err:
        await _call(hass, service, **data)
    assert err.value.translation_key == key
    assert not printer.jobs


async def test_failed_refresh_keeps_the_last_state(hass, entry, printer):
    await entry.runtime_data.async_refresh()
    assert hass.states.get("sensor.nelko_p21_battery").state == "87"
    with patch(
        "custom_components.nelko_p21.transport.async_connect", side_effect=P21ConnectionError("off")
    ):
        await entry.runtime_data.async_refresh()
    assert not entry.runtime_data.last_update_success
    assert hass.states.get("sensor.nelko_p21_battery").state == "87"
