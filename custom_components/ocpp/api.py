"""API Placeholder.

You should create your api seperately and have it hosted on PYPI.  This is included here for the sole purpose
of making this example code executable.
"""

from dataclasses import dataclass
from enum import StrEnum
# import requests
import logging
import aiohttp
import asyncio
from random import choice, randrange

_LOGGER = logging.getLogger(__name__)


class DeviceType(StrEnum):
    """Device types."""

    TEMP_SENSOR = "temp_sensor"
    DOOR_SENSOR = "door_sensor"
    CURRENT_SENSOR = "current_sensor"
    CHARGE_SWITCH = "charge_switch"
    OTHER = "other"


DEVICES = [
    {"id": 1, "type": DeviceType.CURRENT_SENSOR},
    {"id": 2, "type": DeviceType.CHARGE_SWITCH},
]


@dataclass
class Device:
    """API device."""

    device_id: int
    device_unique_id: str
    device_type: DeviceType
    name: str
    state: int | bool | float


class API:
    """Class for example API."""

    def __init__(self, host: str, charger: str, connectors: int) -> None:
        """Initialise."""
        self.host = host
        self.charger = charger
        self.connectors = connectors
        self.connected: bool = False

    @property
    def controller_name(self) -> str:
        """Return the name of the controller."""
        return self.host.replace(".", "_")

    def connect(self) -> bool:
        """Connect to api."""
        self.connected = True
        return True

    def disconnect(self) -> bool:
        """Disconnect from api."""
        self.connected = False
        return True

    def get_devices(self) -> list[Device]:
        """Get devices on api."""
        return [
            Device(
                device_id=device.get("id"),
                device_unique_id=self.get_device_unique_id(
                    device.get("id"), device.get("type")
                ),
                device_type=device.get("type"),
                name=self.get_device_name(
                    device.get("id"), device.get("type")),
                state=self.get_device_value(
                    device.get("id"), device.get("type")),
            )
            for device in DEVICES
        ]

    def get_device_unique_id(self, device_id: str, device_type: DeviceType) -> str:
        """Return a unique device id."""
        if device_type == DeviceType.DOOR_SENSOR:
            return f"{self.controller_name}_D{device_id}"
        if device_type == DeviceType.TEMP_SENSOR:
            return f"{self.controller_name}_T{device_id}"
        if device_type == DeviceType.CURRENT_SENSOR:
            return f"{self.controller_name}_C{device_id}"
        if device_type == DeviceType.CHARGE_SWITCH:
            return f"{self.controller_name}_S{device_id}"
        return f"{self.controller_name}_Z{device_id}"

    def get_device_name(self, device_id: str, device_type: DeviceType) -> str:
        """Return the device name."""
        if device_type == DeviceType.DOOR_SENSOR:
            return f"DoorSensor{device_id}"
        if device_type == DeviceType.TEMP_SENSOR:
            return f"TempSensor{device_id}"
        if device_type == DeviceType.CURRENT_SENSOR:
            return f"CurrentSensor{device_id}"
        if device_type == DeviceType.CHARGE_SWITCH:
            return f"ChargeSwitch{device_id}"
        return f"OtherSensor{device_id}"

    def get_device_value(self, device_id: str, device_type: DeviceType) -> int | bool | float:
        """Get device value."""

        if device_type == DeviceType.DOOR_SENSOR:
            return choice([True, False])
        if device_type == DeviceType.TEMP_SENSOR:
            return randrange(15, 28)
        if device_type == DeviceType.CURRENT_SENSOR:
            # return randrange(15, 28)
            # response = self.get_occp_values()
            response = asyncio.run(self.get_occp_values())
            _LOGGER.debug("json response: %s", response)
            current_offered = response["connectors"]["1"]["current_offered"]
            # _LOGGER.warning("current_offered: %s", current_offered)
            return current_offered
        return randrange(1, 10)

    async def get_occp_values(self):
        """Get connector values on connector"""
        url = "http://{host}/status".format(host=self.host)
        headers = {
            "Content-Type": "application/json",
        }
        async with aiohttp.ClientSession() as session:
            async with session.get(url, headers=headers) as response:
                response_json = await response.json()
                response.raise_for_status()
            return response_json
        # requests.post(url, json, headers)

    async def start(self, connector_id: int) -> None:
        """Start charging on connector"""
        url = "http://{host}/start".format(host=self.host)
        headers = {
            "Content-Type": "application/json",
        }
        json = {'connector_id': connector_id}
        _LOGGER.debug("Sending POST to %s with payload: %s", url, json)
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=json, headers=headers) as response:
                response_text = await response.text()
                _LOGGER.debug("API response: %s", response_text)
                response.raise_for_status()
        # requests.post(url, json, headers)
        return None

    async def stop(self, connector_id: int) -> None:
        """Stop charging on connector"""
        url = "http://{host}/stop".format(host=self.host)
        headers = {
            "Content-Type": "application/json",
        }
        json = {'connector_id': connector_id}
        _LOGGER.debug("Sending POST to %s with payload: %s", url, json)
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=json, headers=headers) as response:
                response_text = await response.text()
                _LOGGER.debug("API response: %s", response_text)
                response.raise_for_status()
        # requests.post(url, json, headers)
        return None

    async def set_current_limit(self, connector_id: int, current_limit: int) -> None:
        """Set charging current limit on connector"""
        url = "http://{host}/profile".format(host=self.host)
        headers = {
            "Content-Type": "application/json",
        }
        json = {'connector_id': connector_id, 'limit': current_limit * 10}
        _LOGGER.debug("Sending POST to %s with payload: %s", url, json)
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=json, headers=headers) as response:
                response_text = await response.text()
                _LOGGER.debug("API response: %s", response_text)
                response.raise_for_status()
        # requests.post(url, json, headers)
        return None


class APIAuthError(Exception):
    """Exception class for auth error."""


class APIConnectionError(Exception):
    """Exception class for connection error."""
