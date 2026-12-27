"""Base entity."""

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import NelkoCoordinator


class NelkoEntity(CoordinatorEntity[NelkoCoordinator]):
    """Entity that keeps the last known state while the printer is off."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: NelkoCoordinator, key: str) -> None:
        """Set identity and device."""
        super().__init__(coordinator)
        self._attr_translation_key = key
        self._attr_unique_id = f"{coordinator.address}_{key}"
        config = coordinator.data.config if coordinator.data else None
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, coordinator.address)},
            connections={(dr.CONNECTION_BLUETOOTH, coordinator.address)},
            manufacturer="Nelko",
            name=coordinator.config_entry.title,
            sw_version=config.firmware_version if config else None,
            hw_version=config.hardware_version if config else None,
        )

    @property
    def available(self) -> bool:
        """Stay available, the printer is usually switched off."""
        return True
