"""Beep setting."""

from typing import Any

from homeassistant.components.switch import SwitchEntity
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
    async_add_entities([NelkoBeep(entry.runtime_data)])


class NelkoBeep(NelkoEntity, SwitchEntity):
    """Turn the beep on or off."""

    _attr_entity_category = EntityCategory.CONFIG

    def __init__(self, coordinator: NelkoCoordinator) -> None:
        """Set the key."""
        super().__init__(coordinator, "beep")

    @property
    def is_on(self) -> bool | None:
        """Return the setting."""
        data = self.coordinator.data
        return data.config.beep if data else None

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the beep on."""
        await self.coordinator.async_execute(lambda client: client.set_beep(True))

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the beep off."""
        await self.coordinator.async_execute(lambda client: client.set_beep(False))
