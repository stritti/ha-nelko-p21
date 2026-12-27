"""Auto power-off setting."""

from homeassistant.components.select import SelectEntity
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import NelkoConfigEntry, NelkoCoordinator
from .entity import NelkoEntity
from .protocol import TIMER_MINUTES

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NelkoConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Add the entities."""
    async_add_entities([NelkoPowerOff(entry.runtime_data)])


class NelkoPowerOff(NelkoEntity, SelectEntity):
    """Minutes until the printer switches itself off."""

    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = [f"min_{minutes}" for minutes in TIMER_MINUTES]

    def __init__(self, coordinator: NelkoCoordinator) -> None:
        """Set the key."""
        super().__init__(coordinator, "auto_power_off")

    @property
    def current_option(self) -> str | None:
        """Return the setting."""
        data = self.coordinator.data
        if data is None or data.config.timer >= len(self.options):
            return None
        return self.options[data.config.timer]

    async def async_select_option(self, option: str) -> None:
        """Change the setting."""
        value = self.options.index(option)
        await self.coordinator.async_execute(lambda client: client.set_timer(value))
