"""Airzone library common code."""

from __future__ import annotations

from enum import Enum, IntEnum, StrEnum, auto
import json
import re
from typing import Any

from .const import MQTT_DEV_TYPES_HOT_WATER, MQTT_DEV_TYPES_SYSTEM, MQTT_DEV_TYPES_ZONE


class AirzoneStages(IntEnum):
    """Airzone stages."""

    UNKNOWN = -1

    Off = 0
    Air = 1
    Radiant = 2
    Combined = 3

    @classmethod
    def _missing_(cls, value: Any) -> AirzoneStages:
        return cls.UNKNOWN

    def exists(self) -> bool:
        """Return if Airzone Stage exits."""
        return self.value != self.Off

    def to_list(self) -> list[AirzoneStages]:
        """Convert AirzoneStages value to list."""
        if self.value == self.Combined:
            return [
                AirzoneStages.Off,
                AirzoneStages.Air,
                AirzoneStages.Radiant,
                AirzoneStages.Combined,
            ]
        if self.value in (self.Air, self.Radiant):
            return [AirzoneStages.Off, self]
        return []


class ApiFeature(IntEnum):
    """Supported features of the Airzone Local API."""

    DEFAULT = 0
    SYSTEMS = 1
    WEBSERVER = 2
    HOT_WATER = 4
    IAQ = 8


class EcoAdapt(StrEnum):
    """Airzone Eco-Adapt."""

    OFF = "off"
    MANUAL = "manual"
    A = "a"
    A_PLUS = "a_p"
    A_PLUS_PLUS = "a_pp"

    @classmethod
    def _missing_(cls, value: Any) -> EcoAdapt:
        return cls.OFF


class EntityType(Enum):
    """Airzone Entity type."""

    HotWater = auto()
    IAQ = auto()
    System = auto()
    Unknown = auto()
    WebServer = auto()
    Zone = auto()

    @classmethod
    def from_mqtt(cls, device_type: str | None) -> EntityType:
        """Airzone MQTT device type to entity type."""
        if device_type in MQTT_DEV_TYPES_HOT_WATER:
            entity_type = EntityType.HotWater
        elif device_type in MQTT_DEV_TYPES_SYSTEM:
            entity_type = EntityType.System
        elif device_type in MQTT_DEV_TYPES_ZONE:
            entity_type = EntityType.Zone
        else:
            entity_type = EntityType.Unknown
        return entity_type

    def type_str(self) -> str:
        """Convert entity type to string."""
        type_str: str
        if self.value == self.HotWater.value:
            type_str = "dhw"
        elif self.value == self.IAQ.value:
            type_str = "iaq"
        elif self.value == self.System.value:
            type_str = "system"
        elif self.value == self.WebServer.value:
            type_str = "webserver"
        elif self.value == self.Zone.value:
            type_str = "zone"
        else:
            type_str = "unknown"
        return type_str


class GrilleAngle(IntEnum):
    """Airzone grille angles."""

    DEG_90 = 0
    DEG_50 = 1
    DEG_45 = 2
    DEG_40 = 3

    @classmethod
    def _missing_(cls, value: Any) -> GrilleAngle:
        return cls.DEG_90


class HotWaterOperation(IntEnum):
    """Airzone Hot Water operations."""

    UNKNOWN = -1

    Off = 0
    On = 1
    Powerful = 2

    @classmethod
    def _missing_(cls, value: Any) -> HotWaterOperation:
        return cls.UNKNOWN


class IaqSupport(Enum):
    """Airzone IAQ support."""

    UNKNOWN = auto()
    NONE = auto()
    SINGLE = auto()
    BROADCAST = auto()

    def valid(self) -> bool:
        """Check if IAQ is supported."""
        return self.value in [self.BROADCAST.value, self.SINGLE.value]


class OperationAction(IntEnum):
    """Airzone operation actions."""

    COOLING = 1
    DRYING = 2
    FAN = 3
    HEATING = 4
    IDLE = 5
    OFF = 6


class OperationMode(IntEnum):
    """Airzone operation modes."""

    UNKNOWN = -1

    STOP = 1
    COOLING = 2
    HEATING = 3
    FAN = 4
    DRY = 5
    AUX_HEATING = 6
    AUTO = 7

    @classmethod
    def _missing_(cls, value: Any) -> OperationMode:
        return cls.UNKNOWN


class OperationModeMqtt(IntEnum):
    """Airzone MQTT operation modes."""

    UNKNOWN = -1

    STOP = 0
    AUTO = 1
    COOLING = 2
    HEATING = 3
    FAN = 4
    DRY = 5
    EMERGENCY_HEATING = 6
    HEAT_MODE = 7
    HEAT_RADIANT_MODE = 8
    HEAT_COMBINED_MODE = 9
    COOL_MODE = 10
    COOL_RADIANT_MODE = 11
    COOL_COMBINED_MODE = 12
    BYPASS_MODE = 13
    RECOVERY_MODE = 14
    REGULATION_TEMP_MODE = 15
    PURIFICATION_MODE = 16
    FAN_PURIFICATION_MODE = 17
    FAN_ENERGY_MODE = 18

    @classmethod
    def _missing_(cls, value: Any) -> OperationModeMqtt:
        return cls.UNKNOWN

    def to_local(self) -> OperationMode:
        """Convert MQTT mode to local."""
        local_mode: OperationMode
        if self.value in [
            self.STOP,
        ]:
            local_mode = OperationMode.STOP
        elif self.value in [
            self.AUTO,
        ]:
            local_mode = OperationMode.AUTO
        elif self.value in [
            self.COOLING,
            self.COOL_MODE,
            self.COOL_RADIANT_MODE,
            self.COOL_COMBINED_MODE,
        ]:
            local_mode = OperationMode.COOLING
        elif self.value in [
            self.EMERGENCY_HEATING,
            self.HEATING,
            self.HEAT_MODE,
            self.HEAT_RADIANT_MODE,
            self.HEAT_COMBINED_MODE,
        ]:
            local_mode = OperationMode.HEATING
        elif self.value in [
            self.FAN,
            self.FAN_PURIFICATION_MODE,
            self.FAN_ENERGY_MODE,
        ]:
            local_mode = OperationMode.FAN
        elif self.value in [
            self.DRY,
        ]:
            local_mode = OperationMode.DRY
        else:
            local_mode = OperationMode.UNKNOWN
        return local_mode


class QAdapt(IntEnum):
    """Airzone Q-Adapt."""

    UNKNOWN = -1

    STANDARD = 0
    POWER = 1
    SILENCE = 2
    MINIMUM = 3
    MAXIMUM = 4

    @classmethod
    def _missing_(cls, value: Any) -> QAdapt:
        return cls.UNKNOWN

    def __str__(self) -> str:
        """Convert QAdapt value to string."""
        models: dict[int, str] = {
            self.UNKNOWN: "Unknown",
            self.STANDARD: "Standard",
            self.POWER: "Power",
            self.SILENCE: "Silence",
            self.MINIMUM: "Minimum",
            self.MAXIMUM: "Maximum",
        }
        return models[self.value]


class SleepTimeout(IntEnum):
    """Airzone sleep timeouts."""

    SLEEP_OFF = 0
    SLEEP_30 = 30
    SLEEP_60 = 60
    SLEEP_90 = 90

    @classmethod
    def _missing_(cls, value: Any) -> SleepTimeout:
        return cls.SLEEP_OFF


class SystemType(IntEnum):
    """Airzone System Types."""

    UNKNOWN = -1

    C6 = 1
    AQUAGLASS = 2
    DZK = 3
    RADIANT = 4
    C3 = 5
    ZBS = 6
    ZS6 = 7

    @classmethod
    def _missing_(cls, value: Any) -> SystemType:
        return cls.UNKNOWN

    def __str__(self) -> str:
        """Convert ThermostatType value to string."""
        models: dict[int, str] = {
            self.UNKNOWN: "Unknown",
            self.C6: "C6",
            self.AQUAGLASS: "AQUAGLASS",
            self.DZK: "DZK",
            self.RADIANT: "Radiant",
            self.C3: "C3",
            self.ZBS: "ZBS",
            self.ZS6: "ZS6",
        }
        return models[self.value]


class TemperatureUnit(IntEnum):
    """Airzone temperature units."""

    CELSIUS = 0
    FAHRENHEIT = 1


class ThermostatType(IntEnum):
    """Airzone Thermostat Types."""

    UNKNOWN = -1

    Blueface = 1
    BluefaceZero = 2
    Lite = 3
    Think = 4

    @classmethod
    def _missing_(cls, value: Any) -> ThermostatType:
        return cls.UNKNOWN

    def __str__(self) -> str:
        """Convert ThermostatType value to string."""
        models: dict[int, str] = {
            self.UNKNOWN: "Unknown",
            self.Blueface: "Blueface",
            self.BluefaceZero: "Blueface Zero",
            self.Lite: "Lite",
            self.Think: "Think",
        }
        return models[self.value]

    def exists_radio(self) -> bool:
        """Return if a radio version of the Thermostat exists."""
        models: dict[int, bool] = {
            self.UNKNOWN: False,
            self.Blueface: False,
            self.BluefaceZero: False,
            self.Lite: True,
            self.Think: True,
        }
        return models[self.value]


class WebServerInterface(IntEnum):
    """Airzone WebServer Interface type."""

    UNKNOWN = -1

    ETHERNET = 1
    WIFI = 2

    @classmethod
    def _missing_(cls, value: Any) -> WebServerInterface:
        return cls.UNKNOWN


class WebServerType(IntEnum):
    """Airzone WebServer Types."""

    UNKNOWN = -1

    AIRZONE = 1
    AIDOO = 2

    @classmethod
    def _missing_(cls, value: Any) -> WebServerType:
        return cls.UNKNOWN

    def __str__(self) -> str:
        """Convert WebServerType value to string."""
        models: dict[int, str] = {
            self.UNKNOWN: "Unknown",
            self.AIRZONE: "Airzone WebServer",
            self.AIDOO: "Aidoo WebServer",
        }
        return models[self.value]


def get_system_device(system_id: int, device_id: int) -> str:
    """Combine system and device IDs."""
    return f"{system_id}:{device_id}"


def json_dumps(data: Any) -> Any:
    """Convert data to JSON."""
    if data is not None:
        return json.dumps(data)
    return None


def parse_bool(data: Any) -> bool | None:
    """Convert data to bool."""
    if data is not None:
        return bool(data)
    return None


def parse_float(data: Any) -> float | None:
    """Convert data to float."""
    if data is not None:
        return float(data)
    return None


def parse_int(data: Any) -> int | None:
    """Convert data to int."""
    if data is not None:
        return int(data)
    return None


def parse_str(data: Any) -> str | None:
    """Convert data to string."""
    if data is not None:
        return str(data)
    return None


def validate_mac_address(mac_addr: str | None) -> bool:
    """Validate MAC address."""
    if mac_addr is None:
        return False
    return (
        re.match("[0-9a-f]{2}([-:]?)[0-9a-f]{2}(\\1[0-9a-f]{2}){4}$", mac_addr.lower())
        is not None
    )
