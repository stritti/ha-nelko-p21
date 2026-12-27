"""Actions of the Nelko P21 integration."""

from functools import partial
from pathlib import Path
from typing import Any

import voluptuous as vol

from homeassistant.components import camera, image
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import ATTR_DEVICE_ID
from homeassistant.core import HomeAssistant, ServiceCall, callback
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers import device_registry as dr

from .const import DOMAIN
from .coordinator import NelkoCoordinator
from .render import render_image, render_text

COMMON_FIELDS: dict[vol.Marker, Any] = {
    vol.Optional(ATTR_DEVICE_ID): cv.string,
    vol.Inclusive("label_width", "size"): vol.All(vol.Coerce(int), vol.Range(6, 16)),
    vol.Inclusive("label_length", "size"): vol.All(vol.Coerce(int), vol.Range(10, 150)),
    vol.Optional("density", default=15): vol.All(vol.Coerce(int), vol.Range(1, 15)),
    vol.Optional("copies", default=1): vol.All(vol.Coerce(int), vol.Range(1, 50)),
    vol.Optional("preview", default=False): cv.boolean,
}

PRINT_TEXT_SCHEMA = vol.All(
    vol.Schema(
        {
            **COMMON_FIELDS,
            vol.Optional("text", default=""): cv.string,
            vol.Optional("qr_code"): cv.string,
            vol.Optional("font_size"): vol.All(vol.Coerce(int), vol.Range(8, 96)),
            vol.Optional("align", default="center"): vol.In(["left", "center", "right"]),
        }
    ),
)

PRINT_IMAGE_SCHEMA = vol.All(
    vol.Schema(
        {
            **COMMON_FIELDS,
            vol.Exclusive("image_entity", "source"): cv.entity_domain(["image", "camera"]),
            vol.Exclusive("file_path", "source"): cv.string,
            vol.Optional("dither", default=True): cv.boolean,
        }
    ),
    cv.has_at_least_one_key("image_entity", "file_path"),
)


def _error(key: str, **placeholders: str) -> ServiceValidationError:
    return ServiceValidationError(
        translation_domain=DOMAIN, translation_key=key, translation_placeholders=placeholders
    )


@callback
def _get_coordinator(call: ServiceCall) -> NelkoCoordinator:
    """Return the chosen printer, or the only one."""
    entries = [
        entry
        for entry in call.hass.config_entries.async_entries(DOMAIN)
        if entry.state is ConfigEntryState.LOADED
    ]
    if device_id := call.data.get(ATTR_DEVICE_ID):
        device = dr.async_get(call.hass).async_get(device_id)
        entries = [entry for entry in entries if device and entry.entry_id in device.config_entries]
        if not entries:
            raise _error("printer_not_found")
    if not entries:
        raise _error("printer_not_found")
    if len(entries) > 1:
        raise _error("printer_ambiguous")
    return entries[0].runtime_data


def _print_options(call: ServiceCall) -> dict[str, Any]:
    return {
        "width_mm": call.data.get("label_width"),
        "length_mm": call.data.get("label_length"),
        "density": call.data["density"],
        "copies": call.data["copies"],
        "preview": call.data["preview"],
    }


async def _async_print_text(call: ServiceCall) -> None:
    text = call.data["text"]
    qr_code = call.data.get("qr_code")
    if not text.strip() and not qr_code:
        raise _error("nothing_to_print")
    renderer = partial(
        render_text,
        text=text,
        qr_code=qr_code,
        font_size=call.data.get("font_size"),
        align=call.data["align"],
    )
    await _get_coordinator(call).async_print(renderer, **_print_options(call))


async def _async_print_image(call: ServiceCall) -> None:
    coordinator = _get_coordinator(call)
    if entity_id := call.data.get("image_entity"):
        component = camera if entity_id.startswith("camera.") else image
        data = (await component.async_get_image(call.hass, entity_id)).content
    else:
        path = call.data["file_path"]
        if not await call.hass.async_add_executor_job(call.hass.config.is_allowed_path, path):
            raise _error("path_not_allowed", path=path)
        try:
            data = await call.hass.async_add_executor_job(Path(path).read_bytes)
        except OSError as err:
            raise _error("file_not_readable", path=path) from err
    renderer = partial(render_image, data=data, dither=call.data["dither"])
    await coordinator.async_print(renderer, **_print_options(call))


@callback
def async_setup_services(hass: HomeAssistant) -> None:
    """Register all actions."""
    hass.services.async_register(DOMAIN, "print_text", _async_print_text, PRINT_TEXT_SCHEMA)
    hass.services.async_register(DOMAIN, "print_image", _async_print_image, PRINT_IMAGE_SCHEMA)
