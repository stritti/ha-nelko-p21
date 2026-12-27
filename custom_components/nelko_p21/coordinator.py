"""Printer access shared by all entities and actions."""

import asyncio
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from dataclasses import dataclass, replace
from datetime import datetime, timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_ADDRESS
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError, ServiceValidationError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    CONF_CONNECTION,
    CONF_LABEL_LENGTH,
    CONF_LABEL_WIDTH,
    CONF_POLL_MINUTES,
    CONNECTION_AUTO,
    DOMAIN,
)
from .protocol import (
    DEFAULT_DPI,
    DEFAULT_GAP_MM,
    Label,
    P21Client,
    P21Error,
    P21StatusError,
    PrinterState,
    Status,
)
from .render import Rendered, RenderError
from .transport import async_client

_LOGGER = logging.getLogger(__name__)

type NelkoConfigEntry = ConfigEntry[NelkoCoordinator]
type Renderer = Callable[[tuple[int, int]], Rendered]

STOCK_LABEL = Label(14, 40)


@dataclass(frozen=True, kw_only=True)
class PrintOptions:
    """How to print, independent of the content."""

    size: tuple[int, int] | None = None
    """Width and length in millimetres, or None for the loaded roll."""
    density: int = 15
    copies: int = 1


def _with_status(state: PrinterState, status: Status) -> PrinterState:
    return replace(state, roll=replace(state.roll, status=status))


class NelkoCoordinator(DataUpdateCoordinator[PrinterState | None]):
    """Connect on demand, because every connection makes the printer beep."""

    config_entry: NelkoConfigEntry

    def __init__(self, hass: HomeAssistant, entry: NelkoConfigEntry) -> None:
        """Read the options."""
        minutes = int(entry.options.get(CONF_POLL_MINUTES, 0))
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=entry.title,
            update_interval=timedelta(minutes=minutes) if minutes else None,
        )
        self.address: str = entry.data[CONF_ADDRESS]
        self.preview: bytes | None = None
        self.preview_time: datetime | None = None
        self._lock = asyncio.Lock()

    @asynccontextmanager
    async def _client(self) -> AsyncIterator[P21Client]:
        async with self._lock:
            connection = self.config_entry.options.get(CONF_CONNECTION, CONNECTION_AUTO)
            async with async_client(self.hass, self.address, connection) as client:
                yield client

    async def _async_update_data(self) -> PrinterState:
        try:
            async with self._client() as client:
                return await client.get_state()
        except P21Error as err:
            raise UpdateFailed(str(err)) from err

    async def async_execute(self, action: Callable[[P21Client], Awaitable[None]]) -> None:
        """Run an action on the printer and read the state afterwards."""
        try:
            async with self._client() as client:
                await action(client)
                state = await client.get_state()
        except P21Error as err:
            if isinstance(err, P21StatusError) and self.data:
                self.async_set_updated_data(_with_status(self.data, err.status))
            raise self._error(err) from err
        self.async_set_updated_data(state)

    @callback
    def async_update_device(self) -> None:
        """Copy the versions to the device once the printer has reported them."""
        registry = dr.async_get(self.hass)
        device = registry.async_get_device(identifiers={(DOMAIN, self.address)})
        if self.data and device:
            registry.async_update_device(
                device.id,
                sw_version=self.data.config.firmware_version,
                hw_version=self.data.config.hardware_version,
            )

    async def async_preview(self, renderer: Renderer, options: PrintOptions) -> None:
        """Render for the last known label without connecting to the printer."""
        dpi = self.data.config.dpi if self.data else DEFAULT_DPI
        label = self._choose_label(self.data, options.size) or STOCK_LABEL
        await self._async_render(renderer, label.dots(dpi))

    async def async_print(self, renderer: Renderer, options: PrintOptions) -> None:
        """Render for the loaded label and print."""
        state: PrinterState | None = None
        try:
            async with self._client() as client:
                state = await client.get_state()
                if state.roll.status is not Status.READY:
                    raise P21StatusError(state.roll.status)
                label = self._choose_label(state, options.size)
                if label is None:
                    raise ServiceValidationError(
                        translation_domain=DOMAIN, translation_key="label_size_unknown"
                    )
                rendered = await self._async_render(renderer, label.dots(state.config.dpi))
                await client.print_bitmap(
                    label, state.config.dpi, rendered.bitmap, options.density, options.copies
                )
        except P21Error as err:
            if isinstance(err, P21StatusError) and state:
                state = _with_status(state, err.status)
            raise self._error(err) from err
        finally:
            if state is not None:
                self.async_set_updated_data(state)

    async def _async_render(self, renderer: Renderer, size: tuple[int, int]) -> Rendered:
        try:
            rendered = await self.hass.async_add_executor_job(renderer, size)
        except RenderError as err:
            raise ServiceValidationError(
                translation_domain=DOMAIN, translation_key=err.translation_key
            ) from err
        self.preview = rendered.preview
        self.preview_time = dt_util.utcnow()
        self.async_update_listeners()
        return rendered

    def _choose_label(
        self, state: PrinterState | None, size: tuple[int, int] | None
    ) -> Label | None:
        """Prefer the explicit size, then the tag of the roll, then the options.

        An explicit size does not change the gap, which still comes from the tag.
        """
        roll_label = state.roll.label if state else None
        if size:
            return Label(*size, gap_mm=roll_label.gap_mm if roll_label else DEFAULT_GAP_MM)
        if roll_label:
            return roll_label
        options = self.config_entry.options
        width, length = options.get(CONF_LABEL_WIDTH), options.get(CONF_LABEL_LENGTH)
        return Label(int(width), int(length)) if width and length else None

    @staticmethod
    def _error(err: P21Error) -> HomeAssistantError:
        if isinstance(err, P21StatusError):
            return HomeAssistantError(
                translation_domain=DOMAIN, translation_key=f"status_{err.status.name.lower()}"
            )
        return HomeAssistantError(
            translation_domain=DOMAIN,
            translation_key="communication_failed",
            translation_placeholders={"error": str(err)},
        )
