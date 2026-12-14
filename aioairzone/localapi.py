"""Airzone Local API."""

from __future__ import annotations

import asyncio
from asyncio import Lock, Semaphore
from dataclasses import dataclass
from json import JSONDecodeError
import logging
from typing import Any, cast
from urllib.parse import urlparse

from aiohttp import ClientConnectorError, ClientSession, ClientTimeout
from aiohttp.client_reqrep import ClientResponse

from .common import (
    ApiFeature,
    EntityType,
    IaqSupport,
    get_system_device,
    json_dumps,
    parse_int,
    parse_str,
    validate_mac_address,
)
from .const import (
    API_ACS_MAX_TEMP,
    API_ACS_MIN_TEMP,
    API_ACS_ON,
    API_ACS_SET_POINT,
    API_ACS_TEMP,
    API_DATA,
    API_DEMO,
    API_DHW_PARAMS,
    API_ERROR_HOT_WATER_NOT_CONNECTED,
    API_ERROR_IAQ_SENSOR_ID_NOT_AVAILABLE,
    API_ERROR_METHOD_NOT_SUPPORTED,
    API_ERROR_REQUEST_MALFORMED,
    API_ERROR_SYSTEM_ID_NOT_AVAILABLE,
    API_ERROR_SYSTEM_ID_OUT_RANGE,
    API_ERROR_ZONE_ID_NOT_AVAILABLE,
    API_ERROR_ZONE_ID_NOT_PROVIDED,
    API_ERROR_ZONE_ID_OUT_RANGE,
    API_ERRORS,
    API_HVAC,
    API_IAQ,
    API_IAQ_SENSOR_ID,
    API_INTEGRATION,
    API_MAC,
    API_MASTER_PARAMS,
    API_NO_FEEDBACK_PARAMS,
    API_RENAME_PARAMS,
    API_SYSTEM_ID,
    API_SYSTEM_PARAMS,
    API_SYSTEMS,
    API_V1,
    API_VERSION,
    API_WEBSERVER,
    API_ZONE_ID,
    API_ZONE_PARAMS,
    AZD_HOT_WATER,
    AZD_IAQ_SENSORS,
    AZD_SYSTEMS,
    AZD_SYSTEMS_NUM,
    AZD_WEBSERVER,
    AZD_ZONES,
    AZD_ZONES_NUM,
    DEFAULT_SYSTEM_ID,
    HTTP_CALL_TIMEOUT,
    HTTP_MAX_REQUESTS,
    MQTT_API_BODY,
    MQTT_API_DEVICE_ID,
    MQTT_API_DEVICE_TYPE,
    MQTT_API_DEVICES,
    MQTT_API_HEADERS,
    MQTT_API_SYSTEM_ID,
    RAW_DEMO,
    RAW_DHW,
    RAW_HEADERS,
    RAW_HTTP,
    RAW_HVAC,
    RAW_IAQ,
    RAW_INTEGRATION,
    RAW_MQTT,
    RAW_REASON,
    RAW_STATUS,
    RAW_SYSTEMS,
    RAW_VERSION,
    RAW_WEBSERVER,
)
from .entity import Entity
from .exceptions import (
    APIError,
    HotWaterNotAvailable,
    IaqSensorNotAvailable,
    InvalidHost,
    InvalidMethod,
    InvalidParam,
    InvalidSystem,
    InvalidZone,
    RequestMalformed,
    SystemNotAvailable,
    SystemOutOfRange,
    ZoneNotAvailable,
    ZoneNotProvided,
    ZoneOutOfRange,
)
from .hotwater import HotWater
from .http import AirzoneHttp
from .iaqsensor import IAQSensor
from .mqtt import AirzoneMqtt, AirzoneMqttUpdate, AirzoneMqttUpdateType
from .system import System
from .webserver import WebServer
from .zone import Zone

_LOGGER = logging.getLogger(__name__)


@dataclass
class ConnectionOptions:
    """Airzone Local API options for connection."""

    url: str
    system_id: int = DEFAULT_SYSTEM_ID
    iaq_enable: bool = False


class AirzoneLocalApi:
    """Airzone Local API device representation."""

    def __init__(
        self,
        aiohttp_session: ClientSession,
        options: ConnectionOptions,
    ):
        """Device init."""
        self._api_raw_data: dict[str, Any] = {
            RAW_DEMO: {},
            RAW_DHW: {},
            RAW_HVAC: {},
            RAW_IAQ: {},
            RAW_HTTP: {},
            RAW_INTEGRATION: {},
            RAW_SYSTEMS: {},
            RAW_VERSION: {},
            RAW_WEBSERVER: {},
        }
        self._api_raw_data_lock = Lock()
        self._api_semaphore: Semaphore = Semaphore(HTTP_MAX_REQUESTS)
        self._api_timeout: ClientTimeout = ClientTimeout(total=HTTP_CALL_TIMEOUT)
        self._first_update: bool = True
        self._update_lock = Lock()
        self.aiohttp_session = aiohttp_session
        self.entities: dict[str, Entity] = {}
        self.hotwater: HotWater | None = None
        self.http = AirzoneHttp()
        self.iaq_sensors: dict[str, IAQSensor] = {}
        self.iaq_systems: dict[int, int] = {}
        self.mqtt = AirzoneMqtt()
        self.options = options
        self.systems: dict[int, System] = {}
        self.url = urlparse(options.url)
        self.webserver: WebServer = WebServer()
        self.zones: dict[str, Zone] = {}

    def handle_empty_response(self, function: str, request: str) -> None:
        """Handle Airzone API empty response."""
        error_str = f"{function}: empty {request} API response"
        if self._first_update:
            raise APIError(error_str)
        _LOGGER.error(error_str)

    @staticmethod
    def handle_errors(errors: list[dict[str, str]]) -> None:
        """Handle API errors."""
        for error in errors:
            for key, val in error.items():
                if val == API_ERROR_HOT_WATER_NOT_CONNECTED:
                    raise HotWaterNotAvailable(f"{key}: {val}")
                if val == API_ERROR_IAQ_SENSOR_ID_NOT_AVAILABLE:
                    raise IaqSensorNotAvailable(f"{key}: {val}")
                if val == API_ERROR_METHOD_NOT_SUPPORTED:
                    raise InvalidMethod(f"{key}: {val}")
                if val == API_ERROR_REQUEST_MALFORMED:
                    raise RequestMalformed(f"{key}: {val}")
                if val == API_ERROR_SYSTEM_ID_NOT_AVAILABLE:
                    raise SystemNotAvailable(f"{key}: {val}")
                if val == API_ERROR_SYSTEM_ID_OUT_RANGE:
                    raise SystemOutOfRange(f"{key}: {val}")
                if val == API_ERROR_ZONE_ID_OUT_RANGE:
                    raise ZoneOutOfRange(f"{key}: {val}")
                if val == API_ERROR_ZONE_ID_NOT_AVAILABLE:
                    raise ZoneNotAvailable(f"{key}: {val}")
                if val == API_ERROR_ZONE_ID_NOT_PROVIDED:
                    raise ZoneNotProvided(f"{key}: {val}")
                raise APIError(f"{key}: {val}")

    async def aiohttp_request(
        self, method: str, path: str, data: Any | None = None
    ) -> dict[str, Any] | None:
        """Perform aiohttp request."""
        async with self._api_semaphore:
            try:
                resp: ClientResponse = await self.aiohttp_session.request(
                    method,
                    f"{self.options.url}/{path}",
                    data=json_dumps(data),
                    headers={"Content-Type": "text/json"},
                    timeout=self._api_timeout,
                    ssl=False,
                )
            except ClientConnectorError as err:
                raise InvalidHost(err) from err

            try:
                resp_json = await resp.json(content_type=None)
            except JSONDecodeError as err:
                raise InvalidHost(err) from err

        _LOGGER.debug("aiohttp response: %s", resp_json)
        if resp.status != 200:
            if resp_json is not None:
                resp_err = resp_json.get(API_ERRORS)
            else:
                resp_err = None
            if resp_err is not None:
                self.handle_errors(resp_err)
            raise APIError(f"HTTP status: {resp.status}")

        return cast(dict[str, Any], resp_json)

    async def http_quirks_request(
        self, method: str, path: str, data: Any | None = None
    ) -> dict[str, Any] | None:
        """Perform http quirks request."""
        async with self._api_semaphore:
            resp = await self.http.request(
                method,
                f"{self.options.url}/{path}",
                data=json_dumps(data),
                headers={
                    "Content-Type": "text/json",
                },
                timeout=HTTP_CALL_TIMEOUT,
            )

            resp_json = resp.json()

        _LOGGER.debug("http_quirks response: %s", resp_json)
        if resp.status != 200:
            if resp_json is not None:
                resp_err = resp_json.get(API_ERRORS)
            else:
                resp_err = None
            if resp_err is not None:
                self.handle_errors(resp_err)
            raise APIError(f"HTTP status: {resp.status}")

        if path.endswith(API_VERSION):
            async with self._api_raw_data_lock:
                self._api_raw_data[RAW_HTTP][RAW_HEADERS] = resp.header_map
                self._api_raw_data[RAW_HTTP][RAW_REASON] = resp.reason
                self._api_raw_data[RAW_HTTP][RAW_STATUS] = resp.status
                self._api_raw_data[RAW_HTTP][RAW_VERSION] = resp.version

        return cast(dict[str, Any], resp_json)

    async def http_request(
        self, method: str, path: str, data: Any | None = None
    ) -> dict[str, Any] | None:
        """Device HTTP request."""
        _LOGGER.debug("http_request: /%s (params=%s)", path, data)

        if self.url.scheme == "http" and self.webserver.get_http_quirks():
            return await self.http_quirks_request(method, path, data)
        return await self.aiohttp_request(method, path, data)

    def update_dhw(self, data: dict[str, Any]) -> None:
        """Gather Domestic Hot Water data."""
        dhw = data.get(API_DATA, {})
        if self.hotwater is not None:
            self.hotwater.update_data(dhw)
        else:
            _dhw = HotWater(dhw)
            entity_id = _dhw.get_entity_id()
            self.entities[entity_id] = _dhw
            self.hotwater = _dhw

    def update_iaq(self, data: dict[str, Any]) -> None:
        """Gather IAQ Sensors data."""
        if self.options.system_id == DEFAULT_SYSTEM_ID:
            for system_data in data.get(API_SYSTEMS, []):
                self.parse_iaq_sensors(system_data)
        else:
            self.parse_iaq_sensors(data)

    def parse_iaq_sensors(self, system_data: dict[str, Any]) -> None:
        """Parse all IAQ Sensors from system data."""
        for sensor_data in system_data.get(API_DATA, []):
            system_id = int(sensor_data.get(API_SYSTEM_ID, 0))
            sensor_id = int(sensor_data.get(API_IAQ_SENSOR_ID, 0))
            if system_id > 0 and sensor_id > 0:
                system_device = get_system_device(system_id, sensor_id)
                if system_device in self.iaq_sensors:
                    self.iaq_sensors[system_device].update_data(sensor_data)
                else:
                    _iaq = IAQSensor(system_id, sensor_id, sensor_data)
                    entity_id = _iaq.get_entity_id()
                    self.entities[entity_id] = _iaq
                    self.iaq_sensors[system_device] = _iaq

    def update_systems(self, data: dict[str, Any] | None) -> None:
        """Gather Systems data."""
        if data is None:
            self.handle_empty_response("update_systems", "Systems")
            return
        api_systems = data.get(API_SYSTEMS)
        if api_systems is None:
            raise APIError(f"update_systems: {API_SYSTEMS} not in API response")
        for api_system in api_systems:
            system = self.get_system(api_system[API_SYSTEM_ID])
            if system:
                system.update_data(api_system)

    def update_webserver(self, data: dict[str, Any]) -> None:
        """Gather WebServer data."""
        self.webserver.update_data(data)

    def check_dhw(self, dhw: dict[str, Any]) -> bool:
        """Check Airzone Domestic Hot Water validity."""
        return all(
            [
                dhw.get(API_ACS_MAX_TEMP, 0) != 0,
                dhw.get(API_ACS_MIN_TEMP, 0) != 0,
                API_ACS_ON in dhw,
                dhw.get(API_ACS_SET_POINT, 0) != 0,
                dhw.get(API_ACS_TEMP, 0) != 0,
                dhw.get(API_SYSTEM_ID, 0) == 0,
            ]
        )

    async def check_feature_dhw(self, update: bool) -> None:
        """Check DHW feature."""
        try:
            dhw = await self.get_dhw()
            if dhw is None:
                raise APIError("check_feature_dhw: empty API response")
            if self.check_dhw(dhw.get(API_DATA, {})):
                await self.webserver.set_api_feature(ApiFeature.HOT_WATER)
                if update:
                    self.update_dhw(dhw)
        except HotWaterNotAvailable, ZoneNotProvided:
            pass

    async def check_feature_iaq_broadcast(self, update: bool) -> None:
        """Check IAQ Sensors broadcast feature."""
        try:
            iaq = await self.get_iaq()
            if iaq is None:
                raise APIError("check_feature_iaq_broadcast: empty API response")
            self.update_iaq(iaq)
            if self.iaq_sensors:
                await self.webserver.set_api_feature(ApiFeature.IAQ)
            if not update:
                self.iaq_sensors = {}
        except IaqSensorNotAvailable, InvalidMethod, SystemNotAvailable:
            pass

    async def check_feature_iaq_single_system(self, system: int) -> None:
        """Check IAQ Sensors single system feature."""
        try:
            iaq = await self.get_iaq(
                {
                    API_SYSTEM_ID: system,
                    API_IAQ_SENSOR_ID: 0,
                },
            )
            if iaq is None:
                raise APIError(
                    f"check_feature_iaq_single_system[{system}]: empty API response"
                )
            self.parse_iaq_sensors(iaq)
        except IaqSensorNotAvailable, InvalidMethod, SystemNotAvailable:
            pass

    async def check_feature_iaq_single(self, update: bool) -> None:
        """Check IAQ Sensors single feature."""
        tasks = []
        for system in self.iaq_systems:
            tasks += [asyncio.create_task(self.check_feature_iaq_single_system(system))]
        await asyncio.gather(*tasks)

        if self.iaq_sensors:
            await self.webserver.set_api_feature(ApiFeature.IAQ)
        if not update:
            self.iaq_sensors = {}

    async def check_feature_iaq(self, update: bool) -> None:
        """Check IAQ Sensors feature."""
        iaq_support = self.webserver.get_iaq_support()
        if iaq_support == IaqSupport.BROADCAST:
            await self.check_feature_iaq_broadcast(update)
        elif iaq_support == IaqSupport.SINGLE:
            await self.check_feature_iaq_single(update)

    async def check_feature_systems(self, update: bool) -> None:
        """Check Systems feature."""
        try:
            systems = await self.get_hvac_systems()
            if systems is None:
                raise APIError("check_feature_systems: empty API response")
            if API_SYSTEMS in systems:
                await self.webserver.set_api_feature(ApiFeature.SYSTEMS)
                if update:
                    self.update_systems(systems)
        except SystemOutOfRange, ZoneNotProvided:
            pass

    async def check_feature_version(self) -> None:
        """Check Version feature."""
        try:
            version_data = await self.get_version()
            if version_data is None:
                raise APIError("check_feature_version: empty API response")
            self.webserver.update_version(version_data)
        except InvalidMethod:
            pass

    async def check_feature_webserver(self) -> None:
        """Check WebServer feature."""
        try:
            webserver = await self.get_webserver()
            if webserver is None:
                raise APIError("check_feature_webserver: empty API response")
            if validate_mac_address(webserver.get(API_MAC)):
                await self.webserver.set_api_feature(ApiFeature.WEBSERVER)
                self.update_webserver(webserver)
                entity_id = self.webserver.get_entity_id()
                self.entities[entity_id] = self.webserver
        except InvalidMethod:
            pass

    async def check_features_systems_iaq(self, update: bool) -> None:
        """Check Systems and IAQ features."""
        self.iaq_systems = {}
        await self.check_feature_systems(update)

        iaq_support = self.webserver.get_iaq_support()
        if not iaq_support.valid():
            return

        for key, system in self.systems.items():
            iaq_sensors = system.get_iaq_sensors() or 0
            if iaq_sensors > 0:
                self.iaq_systems[key] = iaq_sensors

        if len(self.iaq_systems) > 0:
            _LOGGER.debug("IAQ systems: %s", self.iaq_systems)
            await self.check_feature_iaq(update)

    async def check_features(self, update: bool) -> None:
        """Check Airzone API features."""
        # Check version and toggle HTTP quirks first.
        await self.check_feature_version()

        tasks = [
            asyncio.create_task(self.check_feature_webserver()),
            asyncio.create_task(self.check_features_systems_iaq(update)),
            asyncio.create_task(self.check_feature_dhw(update)),
        ]
        await asyncio.gather(*tasks)

        self.webserver.api_features_checked = True

    async def update_feature_dhw(self) -> None:
        """Update DHW feature."""
        dhw = await self.get_dhw()
        if dhw is not None:
            self.update_dhw(dhw)
        else:
            self.handle_empty_response("update_features", "DHW")

    async def update_feature_iaq_broadcast(self) -> None:
        """Update IAQ Sensors broadcast feature."""
        iaq = await self.get_iaq()
        if iaq is not None:
            self.update_iaq(iaq)
        else:
            self.handle_empty_response("update_features", "IAQ")

    async def update_feature_iaq_single_system(self, system: int) -> None:
        """Update IAQ Sensors single system feature."""
        iaq = await self.get_iaq(
            {
                API_SYSTEM_ID: system,
                API_IAQ_SENSOR_ID: 0,
            },
        )
        if iaq is not None:
            self.parse_iaq_sensors(iaq)
        else:
            self.handle_empty_response("update_features", "IAQ")

    async def update_feature_iaq_single(self) -> None:
        """Update IAQ Sensors single feature."""
        tasks = []
        for system in self.iaq_systems:
            tasks += [
                asyncio.create_task(self.update_feature_iaq_single_system(system))
            ]
        await asyncio.gather(*tasks)

    async def update_feature_iaq(self) -> None:
        """Check IAQ Sensors feature."""
        iaq_support = self.webserver.get_iaq_support()
        if iaq_support == IaqSupport.BROADCAST:
            await self.update_feature_iaq_broadcast()
        elif iaq_support == IaqSupport.SINGLE:
            await self.update_feature_iaq_single()

    async def update_feature_systems(self) -> None:
        """Update Systems feature."""
        systems = await self.get_hvac_systems()
        if systems is not None:
            self.update_systems(systems)
        else:
            self.handle_empty_response("update_features", "Systems")

    async def update_feature_webserver(self) -> None:
        """Update WebServer feature."""
        webserver = await self.get_webserver()
        if webserver is not None:
            self.update_webserver(webserver)
        else:
            self.handle_empty_response("update_features", "WebServer")

    async def update_features(self) -> None:
        """Update Airzone features data."""
        tasks = []

        if not self.webserver.api_features_checked:
            tasks += [asyncio.create_task(self.check_features(True))]
        else:
            if self.webserver.get_api_feature(ApiFeature.HOT_WATER):
                tasks += [asyncio.create_task(self.update_feature_dhw())]

            if self.webserver.get_api_feature(ApiFeature.IAQ):
                tasks += [asyncio.create_task(self.update_feature_iaq())]

            if self.webserver.get_api_feature(ApiFeature.SYSTEMS):
                tasks += [asyncio.create_task(self.update_feature_systems())]

            if self.webserver.get_api_feature(ApiFeature.WEBSERVER):
                tasks += [asyncio.create_task(self.update_feature_webserver())]

        await asyncio.gather(*tasks)

    async def validate(self) -> str | None:
        """Validate Airzone API."""
        self._first_update = True

        await self.check_features(False)

        response = await self.get_hvac()
        if response is None:
            raise APIError("validate: empty HVAC API response")
        if self.options.system_id == DEFAULT_SYSTEM_ID:
            if API_SYSTEMS not in response:
                raise InvalidHost(f"validate: {API_SYSTEMS} not in API response")
        elif API_DATA not in response:
            raise InvalidHost(f"validate: {API_DATA} not in API response")

        return self.webserver.get_mac()

    async def update(self) -> None:
        """Gather Airzone data."""
        async with self._update_lock:
            hvac = await self.get_hvac()
            if hvac is None:
                self.handle_empty_response("update", "HVAC")
                return

            for system in self.systems.values():
                system.set_available(False)
            for zone in self.zones.values():
                zone.set_available(False)

            if self.options.system_id == DEFAULT_SYSTEM_ID:
                hvac_systems = hvac.get(API_SYSTEMS)
                if hvac_systems is None:
                    raise APIError(f"update: {API_SYSTEMS} not in API response")
                for system_data in hvac_systems:
                    self.parse_system_zones(system_data)
            else:
                self.parse_system_zones(hvac)

            await self.update_features()

            self._first_update = False

    def mqtt_update_entity(self, data: dict[str, Any]) -> None:
        """Update MQTT entity."""
        device_id = parse_int(data.get(MQTT_API_DEVICE_ID))
        device_type = parse_str(data.get(MQTT_API_DEVICE_TYPE))
        system_id = parse_int(data.get(MQTT_API_SYSTEM_ID))

        entity_type = EntityType.from_mqtt(device_type)
        if entity_type == EntityType.Unknown:
            return

        entity_id = entity_type.type_str()

        if system_id is not None and system_id > 0:
            entity_id += f"_{system_id}"

        if device_id is not None and device_id > 0:
            entity_id += f"_{device_id}"

        entity = self.entities.get(entity_id)
        if entity is None:
            return

        entity.update_mqtt(data)

    async def mqtt_update_events_status(self, update: AirzoneMqttUpdate) -> None:
        """Update MQTT events status."""
        body: dict[str, Any] | None = update.data.get(MQTT_API_BODY)
        headers: dict[str, Any] | None = update.data.get(MQTT_API_HEADERS)
        if headers is None or body is None:
            return

        async with self._update_lock:
            self.mqtt_update_entity(body)

    async def mqtt_update_get_status(self, update: AirzoneMqttUpdate) -> None:
        """Update MQTT get status."""
        body: dict[str, Any] | None = update.data.get(MQTT_API_BODY)
        headers: dict[str, Any] | None = update.data.get(MQTT_API_HEADERS)
        if headers is None or body is None:
            return

        devices: list[dict[str, Any]] | None = body.get(MQTT_API_DEVICES)
        if devices is None:
            return

        await self.set_api_raw_data(RAW_MQTT, update.data)

        async with self._update_lock:
            for device in devices:
                self.mqtt_update_entity(device)

        self.mqtt.event_status.set()

    def mqtt_update_online(self, update: AirzoneMqttUpdate) -> None:
        """Update MQTT online."""
        self.webserver.update_mqtt_online(update)

        self.mqtt.event_online.set()

    async def mqtt_update(self, update: AirzoneMqttUpdate) -> None:
        """Perform MQTT update."""
        if update.type == AirzoneMqttUpdateType.Online:
            self.mqtt_update_online(update)
        elif update.type == AirzoneMqttUpdateType.EventsStatus:
            await self.mqtt_update_events_status(update)
        elif update.type == AirzoneMqttUpdateType.GetStatus:
            await self.mqtt_update_get_status(update)
        elif update.type == AirzoneMqttUpdateType.Invoke:
            pass
        else:
            _LOGGER.debug("mqtt: topic=%s payload=%s", update.topic, update.data)

    def parse_system_zones(self, system_data: dict[str, Any]) -> None:
        """Parse all zones from system data."""

        system_zones: list[dict[str, Any]] = system_data.get(API_DATA, [])
        for zone_data in system_zones:
            system_id = int(zone_data.get(API_SYSTEM_ID, 0))
            if system_id > 0:
                if system_id not in self.systems:
                    _system = System(system_id, zone_data)
                    entity_id = _system.get_entity_id()
                    self.entities[entity_id] = _system
                    self.systems[system_id] = _system
                else:
                    self.systems[system_id].update_zone_data(zone_data)

                zone_id = int(zone_data.get(API_ZONE_ID, 0))
                if zone_id > 0:
                    system_device = get_system_device(system_id, zone_id)

                    if system_device not in self.zones:
                        _zone = Zone(system_id, zone_id, zone_data)
                        entity_id = _zone.get_entity_id()
                        self.entities[entity_id] = _zone
                        self.zones[system_device] = _zone
                        self.systems[system_id].add_zone(_zone)
                    else:
                        self.zones[system_device].update_data(zone_data)

                    self.update_system_from_zone(
                        self.systems[system_id], self.zones[system_device]
                    )

        self.update_slaves_from_masters()

    def update_system_from_zone(self, system: System, zone: Zone) -> None:
        """Update system data from zone."""
        if zone.get_master():
            if (eco_adapt := zone.get_eco_adapt()) is not None:
                system.set_eco_adapt(eco_adapt)
        else:
            if system.get_eco_adapt() is None:
                system.set_eco_adapt(zone.get_eco_adapt())

    def update_slaves_from_masters(self) -> None:
        """Update slave zones data with their master zones."""
        for system in self.systems.values():
            for slave in system.slaves.values():
                master = system.get_slave_master(slave)
                if master is None:
                    _LOGGER.error("no master for %s", slave.get_system_device())
                    continue
                modes = master.get_modes()
                if len(modes) > 0:
                    slave.set_modes(modes)

    async def get_demo(self) -> dict[str, Any] | None:
        """Return Airzone demo."""
        res = await self.http_request(
            "POST",
            f"{API_V1}/{API_DEMO}",
        )
        await self.set_api_raw_data(RAW_DEMO, res)
        return res

    async def get_dhw(
        self, params: dict[str, Any] | None = None
    ) -> dict[str, Any] | None:
        """Return Airzone DHW (Domestic Hot Water)."""
        if not params:
            params = {
                API_SYSTEM_ID: 0,
            }
        res = await self.http_request(
            "POST",
            f"{API_V1}/{API_HVAC}",
            params,
        )
        await self.set_api_raw_data(RAW_DHW, res)
        return res

    async def get_hvac_systems(
        self, params: dict[str, Any] | None = None
    ) -> dict[str, Any] | None:
        """Return Airzone HVAC systems."""
        if not params:
            params = {
                API_SYSTEM_ID: 127,
            }
        res = await self.http_request(
            "POST",
            f"{API_V1}/{API_HVAC}",
            params,
        )
        await self.set_api_raw_data(RAW_SYSTEMS, res)
        return res

    async def get_hvac(
        self, params: dict[str, Any] | None = None
    ) -> dict[str, Any] | None:
        """Return Airzone HVAC zones."""
        if not params:
            params = {
                API_SYSTEM_ID: self.options.system_id,
                API_ZONE_ID: 0,
            }
        res = await self.http_request(
            "POST",
            f"{API_V1}/{API_HVAC}",
            params,
        )
        await self.set_api_raw_data(RAW_HVAC, res)
        return res

    async def get_iaq(
        self, params: dict[str, Any] | None = None
    ) -> dict[str, Any] | None:
        """Return Airzone IAQ Sensors."""
        if not self.options.iaq_enable:
            raise IaqSensorNotAvailable("get_iaq: IAQ option disabled")
        if not params:
            params = {
                API_SYSTEM_ID: self.options.system_id,
                API_IAQ_SENSOR_ID: 0,
            }
        res = await self.http_request(
            "POST",
            f"{API_V1}/{API_IAQ}",
            params,
        )
        await self.set_api_raw_data(RAW_IAQ, res)
        return res

    async def get_integration(self) -> dict[str, Any] | None:
        """Return Airzone integration."""
        res = await self.http_request(
            "POST",
            f"{API_V1}/{API_INTEGRATION}",
        )
        await self.set_api_raw_data(RAW_INTEGRATION, res)
        return res

    async def get_version(self) -> dict[str, Any] | None:
        """Return Airzone Local API version."""
        res = await self.http_request(
            "POST",
            f"{API_V1}/{API_VERSION}",
        )
        await self.set_api_raw_data(RAW_VERSION, res)
        return res

    async def get_webserver(self) -> dict[str, Any] | None:
        """Return Airzone WebServer."""
        res = await self.http_request(
            "POST",
            f"{API_V1}/{API_WEBSERVER}",
        )
        await self.set_api_raw_data(RAW_WEBSERVER, res)
        return res

    async def put_hvac(self, params: dict[str, Any]) -> dict[str, Any] | None:
        """Perform a PUT request to update HVAC parameters."""
        return await self.http_request(
            "PUT",
            f"{API_V1}/{API_HVAC}",
            params,
        )

    async def set_api_raw_data(self, key: str, data: dict[str, Any] | None) -> None:
        """Save API raw data if not empty."""
        if data is not None:
            async with self._api_raw_data_lock:
                self._api_raw_data[key] = data

    async def set_dhw_parameters(self, params: dict[str, Any]) -> dict[str, Any]:
        """Set Airzone Hot Water parameters and handle response."""
        res = await self.put_hvac(params)

        if res is None:
            raise APIError("set_dhw: empty HVAC API response")

        if API_DATA not in res:
            if API_ERRORS in res:
                self.handle_errors(res[API_ERRORS])
            raise APIError(f"set_dhw: {API_DATA} not in API response")

        if self.hotwater is not None:
            data: dict[str, Any] = res.get(API_DATA, {})

            for key, value in data.items():
                if key in API_DHW_PARAMS:
                    self.hotwater.set_param(key, value)

        return res

    async def set_hvac_parameters(self, params: dict[str, Any]) -> dict[str, Any]:
        """Set Airzone HVAC parameters and handle response."""
        res = await self.put_hvac(params)

        if res is None:
            raise APIError("set_hvac: empty HVAC API response")

        if API_DATA not in res:
            if API_ERRORS in res:
                self.handle_errors(res[API_ERRORS])
            raise APIError(f"set_hvac: {API_DATA} not in API response")

        data: dict[str, Any] = res[API_DATA][0]

        for r_key, r_val in API_RENAME_PARAMS.items():
            if r_key in data:
                data[r_val] = data.pop(r_key)

        for param in API_NO_FEEDBACK_PARAMS:
            value = params.get(param)
            if value is not None and param not in data:
                _LOGGER.debug("set_hvac: forcing %s=%s", param, value)
                data[param] = value

        for key, value in params.items():
            if (
                key in [API_SYSTEM_ID, API_ZONE_ID]
                and value != 0
                and data.get(key) != value
            ):
                if key == API_SYSTEM_ID:
                    raise InvalidSystem(
                        f"set_hvac: System mismatch: {data.get(key)} vs {value}"
                    )
                if key == API_ZONE_ID:
                    raise InvalidZone(
                        f"set_hvac: Zone mismatch: {data.get(key)} vs {value}"
                    )

            if key not in data:
                raise InvalidParam(f"set_hvac: param not in data: {key}={value}")

        system_id: int = data[API_SYSTEM_ID]
        zone_id: int = data[API_ZONE_ID]

        system = self.get_system(system_id)
        zone = self.get_zone(system_id, zone_id)
        master_id = zone.get_master_zone()
        for key, value in data.items():
            if key in API_MASTER_PARAMS:
                system.set_master_param(master_id, key, value)
            elif key in API_ZONE_PARAMS:
                zone.set_param(key, value)

        return res

    async def set_sys_parameters(self, params: dict[str, Any]) -> dict[str, Any]:
        """Set Airzone System parameters and handle response."""
        res = await self.put_hvac(params)

        if res is None:
            raise APIError("set_sys: empty HVAC API response")

        if API_DATA not in res:
            if API_ERRORS in res:
                self.handle_errors(res[API_ERRORS])
            raise APIError(f"set_sys: {API_DATA} not in API response")

        data: dict[str, Any] = res.get(API_DATA, {})

        for key, value in params.items():
            if key in [API_SYSTEM_ID] and value != 0 and data.get(key) != value:
                if key == API_SYSTEM_ID:
                    raise InvalidSystem(
                        f"set_sys: System mismatch: {data.get(key)} vs {value}"
                    )

            if key not in data:
                raise InvalidParam(f"set_sys: param not in data: {key}={value}")

        system_id: int = data[API_SYSTEM_ID]

        system = self.get_system(system_id)
        for key, value in data.items():
            if key in API_SYSTEM_PARAMS:
                system.set_param(key, value)

        return res

    def raw_data(self) -> dict[str, Any]:
        """Return raw Airzone API data."""
        return self._api_raw_data

    def data(self) -> dict[str, Any]:
        """Return Airzone device data."""
        data: dict[str, Any] = {}

        if self.hotwater is not None:
            data[AZD_HOT_WATER] = self.hotwater.data()

        if len(self.iaq_sensors) > 0:
            data[AZD_IAQ_SENSORS] = {
                key: sensor.data() for key, sensor in self.iaq_sensors.items()
            }

        data[AZD_SYSTEMS_NUM] = self.num_systems()
        if len(self.systems) > 0:
            systems: dict[int, Any] = {}
            for system_id, system in self.systems.items():
                systems[system_id] = system.data()
            data[AZD_SYSTEMS] = systems

        data[AZD_WEBSERVER] = self.webserver.data()

        data[AZD_ZONES_NUM] = self.num_zones()
        if len(self.zones) > 0:
            zones: dict[str, Any] = {}
            for system_zone_id, zone in self.zones.items():
                zones[system_zone_id] = zone.data()
            data[AZD_ZONES] = zones

        return data

    def get_system(self, system_id: int) -> System:
        """Return Airzone system."""
        if system_id not in self.systems:
            raise InvalidSystem(f"System {system_id} not present")
        return self.systems[system_id]

    def get_zone(self, system_id: int, zone_id: int) -> Zone:
        """Return Airzone zone."""
        system_device = get_system_device(system_id, zone_id)
        if system_device not in self.zones:
            raise InvalidZone(f"Zone {system_device} not present")
        return self.zones[system_device]

    def num_systems(self) -> int:
        """Return number of systems."""
        return len(self.systems)

    def num_zones(self) -> int:
        """Return number of zones."""
        return len(self.zones)
