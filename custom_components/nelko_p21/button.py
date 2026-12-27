"""Buttons."""

from homeassistant.components.button import ButtonEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import NelkoConfigEntry, NelkoCoordinator
from .entity import NelkoEntity
from .protocol import P21Client

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NelkoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the entities."""
    async_add_entities([NelkoRefresh(entry.runtime_data), NelkoSelfTest(entry.runtime_data)])


async def _no_action(client: P21Client) -> None:
    """Only read the state."""


class NelkoRefresh(NelkoEntity, ButtonEntity):
    """Read status, battery and label roll now."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: NelkoCoordinator) -> None:
        """Set the key."""
        super().__init__(coordinator, "refresh")

    async def async_press(self) -> None:
        """Read the state and report failures."""
        await self.coordinator.async_execute(_no_action)


class NelkoSelfTest(NelkoEntity, ButtonEntity):
    """Print the built-in test page."""

    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: NelkoCoordinator) -> None:
        """Set the key."""
        super().__init__(coordinator, "self_test")

    async def async_press(self) -> None:
        """Print the test page."""
        await self.coordinator.async_execute(lambda client: client.self_test())
