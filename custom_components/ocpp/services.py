
import logging
from typing import cast


from homeassistant.const import ATTR_DEVICE_ID
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import ServiceCall, callback, HomeAssistant
from .coordinator import OCPPCoordinator
from homeassistant.helpers import device_registry

from .const import DOMAIN

SERVICE_START = "start"
SERVICE_STOP = "stop"
SERVICE_SET_CURRENT_LIMIT = "set_current_limit"

SUPPORTED_SERVICES = (
    SERVICE_START,
    SERVICE_STOP,
    SERVICE_SET_CURRENT_LIMIT,
)

_LOGGER = logging.getLogger(__name__)


@callback
def async_setup_services(hass: HomeAssistant) -> bool:
    """Set up services for OCPP"""

    async def async_handle_start(call):
        coordinator = _get_coordinator_from_device(hass, call)
        connector_id = call.data.get("connector_id")
        await coordinator.async_start(int(connector_id))

    async def async_handle_stop(call):
        coordinator = _get_coordinator_from_device(hass, call)
        connector_id = call.data.get("connector_id")
        await coordinator.async_stop(int(connector_id))

    async def async_handle_set_current_limit(call):
        coordinator = _get_coordinator_from_device(hass, call)
        connector_id = call.data.get("connector_id")
        current_limit = call.data.get("current_limit")
        await coordinator.async_set_current_limit(int(connector_id), int(current_limit))

    services = {
        SERVICE_START: async_handle_start,
        SERVICE_STOP: async_handle_stop,
        SERVICE_SET_CURRENT_LIMIT: async_handle_set_current_limit,
    }

    for service in SUPPORTED_SERVICES:
        hass.services.async_register(DOMAIN, service, services[service])
    return True


@callback
def async_unload_services(hass) -> None:
    for service in SUPPORTED_SERVICES:
        hass.services.async_remove(DOMAIN, service)


def _get_coordinator_from_device(
    hass: HomeAssistant, call: ServiceCall
) -> OCPPCoordinator:
    coordinators = list(hass.data[DOMAIN].keys())
    if len(coordinators) == 1:
        return hass.data[DOMAIN][coordinators[0]]
    else:
        device_entry = device_registry.async_get(hass).async_get(
            call.data[ATTR_DEVICE_ID]
        )
        config_entry_ids = device_entry.config_entries
        config_entry_id = next(
            (
                config_entry_id
                for config_entry_id in config_entry_ids
                if cast(
                    ConfigEntry,
                    hass.config_entries.async_get_entry(config_entry_id),
                ).domain
                == DOMAIN
            ),
            None,
        )
        config_entry_unique_id = hass.config_entries.async_get_entry(
            config_entry_id
        ).unique_id
        return hass.data[DOMAIN][config_entry_unique_id]
