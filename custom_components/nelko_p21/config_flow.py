"""Setup and options dialogs."""

import logging
import re
from typing import Any

import voluptuous as vol

from homeassistant.components.bluetooth import (
    BluetoothServiceInfoBleak,
    async_discovered_service_info,
)
from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_ADDRESS
from homeassistant.core import callback
from homeassistant.helpers import selector

from .const import (
    CONF_CONNECTION,
    CONF_LABEL_LENGTH,
    CONF_LABEL_WIDTH,
    CONF_POLL_MINUTES,
    CONNECTION_AUTO,
    CONNECTIONS,
    DOMAIN,
)
from .protocol import P21Client, P21Error
from .transport import NoRouteError, async_connect

_LOGGER = logging.getLogger(__name__)

ADDRESS = re.compile(r"([0-9A-F]{2}:){5}[0-9A-F]{2}")


def _number(low: int, high: int, unit: str) -> selector.NumberSelector:
    return selector.NumberSelector(
        selector.NumberSelectorConfig(
            min=low,
            max=high,
            step=1,
            unit_of_measurement=unit,
            mode=selector.NumberSelectorMode.BOX,
        )
    )


OPTIONS_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_CONNECTION, default=CONNECTION_AUTO): selector.SelectSelector(
            selector.SelectSelectorConfig(options=CONNECTIONS, translation_key=CONF_CONNECTION)
        ),
        vol.Required(CONF_POLL_MINUTES, default=0): _number(0, 1440, "min"),
        vol.Inclusive(CONF_LABEL_WIDTH, "size"): _number(6, 16, "mm"),
        vol.Inclusive(CONF_LABEL_LENGTH, "size"): _number(10, 150, "mm"),
    }
)


class NelkoConfigFlow(ConfigFlow, domain=DOMAIN):
    """Set up a printer that is switched on."""

    VERSION = 1

    def __init__(self) -> None:
        """Start without a discovered printer."""
        self._name = "Nelko P21"
        self._address = ""

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Return the options dialog."""
        return NelkoOptionsFlow()

    async def async_step_bluetooth(
        self, discovery_info: BluetoothServiceInfoBleak
    ) -> ConfigFlowResult:
        """Handle a discovered printer."""
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()
        self._address = discovery_info.address
        self._name = f"Nelko {discovery_info.name}"
        self.context["title_placeholders"] = {"name": self._name}
        return await self.async_step_confirm()

    async def async_step_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Confirm a discovered printer."""
        errors: dict[str, str] = {}
        if user_input is not None:
            if not (error := await self._async_test()):
                return self._create()
            errors["base"] = error
        return self.async_show_form(
            step_id="confirm",
            description_placeholders={"name": self._name, "address": self._address},
            errors=errors,
        )

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Choose a printer in range or enter an address."""
        found = {
            info.address: info.name
            for info in async_discovered_service_info(self.hass, connectable=False)
            if info.name.startswith(("P21", "P22"))
        }
        errors: dict[str, str] = {}
        if user_input is not None:
            self._address = user_input[CONF_ADDRESS].strip().upper().replace("-", ":")
            if not ADDRESS.fullmatch(self._address):
                errors[CONF_ADDRESS] = "invalid_address"
            else:
                await self.async_set_unique_id(self._address, raise_on_progress=False)
                self._abort_if_unique_id_configured()
                self._name = f"Nelko {found.get(self._address, 'P21')}"
                if not (error := await self._async_test()):
                    return self._create()
                errors["base"] = error
        configured = self._async_current_ids()
        schema = vol.Schema(
            {
                vol.Required(CONF_ADDRESS): selector.SelectSelector(
                    selector.SelectSelectorConfig(
                        options=[
                            selector.SelectOptionDict(value=address, label=f"{name} ({address})")
                            for address, name in found.items()
                            if address not in configured
                        ],
                        custom_value=True,
                        mode=selector.SelectSelectorMode.DROPDOWN,
                    )
                )
            }
        )
        return self.async_show_form(
            step_id="user",
            data_schema=self.add_suggested_values_to_schema(schema, user_input),
            errors=errors,
        )

    async def _async_test(self) -> str | None:
        """Talk to the printer and return an error key on failure."""
        try:
            transport = await async_connect(self.hass, self._address, CONNECTION_AUTO)
            try:
                await P21Client(transport).get_config()
            finally:
                await transport.close()
        except NoRouteError as err:
            _LOGGER.warning("No Bluetooth route to the printer: %s", err)
            return "no_route"
        except P21Error as err:
            _LOGGER.warning("Could not talk to the printer: %s", err)
            return "cannot_connect"
        return None

    def _create(self) -> ConfigFlowResult:
        return self.async_create_entry(title=self._name, data={CONF_ADDRESS: self._address})


class NelkoOptionsFlow(OptionsFlow):
    """Change connection, polling and the size of rolls without a tag."""

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        """Show the options."""
        if user_input is not None:
            return self.async_create_entry(data=user_input)
        return self.async_show_form(
            step_id="init",
            data_schema=self.add_suggested_values_to_schema(
                OPTIONS_SCHEMA, self.config_entry.options
            ),
        )
