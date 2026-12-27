"""Preview of the last label."""

from datetime import datetime

from homeassistant.components.image import ImageEntity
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
    async_add_entities([NelkoPreview(hass, entry.runtime_data)])


class NelkoPreview(NelkoEntity, ImageEntity):
    """The label rendered last, printed or not."""

    _attr_content_type = "image/png"

    def __init__(self, hass: HomeAssistant, coordinator: NelkoCoordinator) -> None:
        """Set the key."""
        NelkoEntity.__init__(self, coordinator, "preview")
        ImageEntity.__init__(self, hass)

    @property
    def image_last_updated(self) -> datetime | None:
        """Return when the label was rendered."""
        return self.coordinator.preview_time

    async def async_image(self) -> bytes | None:
        """Return the PNG."""
        return self.coordinator.preview
