"""Nelko P21/P22 label printer integration."""

from homeassistant.components import bluetooth
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN
from .coordinator import NelkoConfigEntry, NelkoCoordinator
from .services import async_setup_services

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.BUTTON,
    Platform.IMAGE,
    Platform.SELECT,
    Platform.SENSOR,
    Platform.SWITCH,
]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Register the actions."""
    async_setup_services(hass)
    return True


async def async_setup_entry(hass: HomeAssistant, entry: NelkoConfigEntry) -> bool:
    """Set up a printer, which is normally switched off."""
    coordinator = NelkoCoordinator(hass, entry)
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(coordinator.async_add_listener(coordinator.async_update_device))
    entry.async_on_unload(entry.add_update_listener(_async_options_updated))
    if bluetooth.async_address_present(hass, coordinator.address, connectable=True):
        entry.async_create_background_task(
            hass, coordinator.async_refresh(), "nelko_p21 initial refresh"
        )
    return True


async def _async_options_updated(hass: HomeAssistant, entry: NelkoConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: NelkoConfigEntry) -> bool:
    """Unload a printer."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
