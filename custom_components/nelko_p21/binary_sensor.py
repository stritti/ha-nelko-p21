"""Charging state."""

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import NelkoConfigEntry, NelkoCoordinator
from .entity import NelkoEntity

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NelkoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the entities."""
    async_add_entities([NelkoCharging(entry.runtime_data)])


class NelkoCharging(NelkoEntity, BinarySensorEntity):
    """Whether the printer is charging."""

    _attr_device_class = BinarySensorDeviceClass.BATTERY_CHARGING
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: NelkoCoordinator) -> None:
        """Set the key."""
        super().__init__(coordinator, "charging")

    @property
    def is_on(self) -> bool | None:
        """Return the charging flag."""
        data = self.coordinator.data
        return data.battery.charging if data else None
