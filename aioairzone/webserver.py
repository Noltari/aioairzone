"""Airzone Local API WebServer."""

from __future__ import annotations

from asyncio import Lock
from typing import Any

from packaging.version import Version

from .common import (
    ApiFeature,
    EntityType,
    IaqSupport,
    WebServerInterface,
    WebServerType,
    parse_bool,
    parse_int,
    parse_str,
)
from .const import (
    AIOHTTP_COALESCE,
    API_CLOUD_CONNECTED,
    API_INTERFACE,
    API_MAC,
    API_VERSION,
    API_WIFI,
    API_WIFI_CHANNEL,
    API_WIFI_QUALITY,
    API_WIFI_RSSI,
    API_WS_AIDOO,
    API_WS_AZ,
    API_WS_FIRMWARE,
    API_WS_TYPE,
    AZD_API_FEATURE_DHW,
    AZD_API_FEATURE_IAQ,
    AZD_API_FEATURE_SYSTEMS,
    AZD_API_FEATURE_WEBSERVER,
    AZD_API_VERSION,
    AZD_CLOUD_CONNECTED,
    AZD_FIRMWARE,
    AZD_FULL_NAME,
    AZD_HTTP_QUIRKS,
    AZD_INTERFACE,
    AZD_MAC,
    AZD_MODEL,
    AZD_MQTT_ONLINE,
    AZD_WIFI_CHANNEL,
    AZD_WIFI_QUALITY,
    AZD_WIFI_RSSI,
    HTTP_QUIRK_VERSION,
    IAQ_BROADCAST_VERSION,
    IAQ_VERSION,
    MQTT_API_ONLINE,
)
from .entity import Entity
from .mqtt import AirzoneMqttUpdate


class WebServer(Entity):
    """Airzone WebServer."""

    def __init__(self) -> None:
        """WebServer init."""
        super().__init__(EntityType.WebServer)

        self.api_features: int = ApiFeature.DEFAULT
        self.api_features_checked = False
        self.api_features_lock = Lock()
        self.api_version: str | None = None
        self.cloud_connected: bool | None = None
        self.firmware: str | None = None
        self.http_quirks: bool = not AIOHTTP_COALESCE
        self.iaq_support: IaqSupport = IaqSupport.UNKNOWN
        self.interface: WebServerInterface | None = None
        self.mac: str | None = None
        self.mqtt_online: bool | None = None
        self.type: WebServerType | None = None
        self.wifi_channel: int | None = None
        self.wifi_quality: int | None = None
        self.wifi_rssi: int | None = None

    def update_data(self, data: dict[str, Any]) -> None:
        """Update WebServer data."""
        cloud_connected = parse_bool(data.get(API_CLOUD_CONNECTED))
        if cloud_connected is not None:
            self.cloud_connected = cloud_connected

        interface = parse_str(data.get(API_INTERFACE))
        if interface == API_WIFI:
            self.interface = WebServerInterface.WIFI
        elif interface is not None:
            self.interface = WebServerInterface.ETHERNET

        mac = parse_str(data.get(API_MAC))
        if mac is not None:
            self.mac = mac

        wifi_channel = parse_int(data.get(API_WIFI_CHANNEL))
        if wifi_channel is not None:
            self.wifi_channel = wifi_channel
        wifi_quality = parse_int(data.get(API_WIFI_QUALITY))
        if wifi_quality is not None:
            self.wifi_quality = wifi_quality
        wifi_rssi = parse_int(data.get(API_WIFI_RSSI))
        if wifi_rssi is not None:
            self.wifi_rssi = wifi_rssi

        ws_firmware = parse_str(data.get(API_WS_FIRMWARE))
        if ws_firmware is not None:
            self.firmware = ws_firmware

        ws_type = parse_str(data.get(API_WS_TYPE))
        if ws_type == API_WS_AZ:
            self.type = WebServerType.AIRZONE
        elif ws_type == API_WS_AIDOO:
            self.type = WebServerType.AIDOO
        elif ws_type is not None:
            self.type = WebServerType.UNKNOWN

    def update_mqtt_online(self, update: AirzoneMqttUpdate) -> None:
        """Update WebServer MQTT online."""
        data = update.data

        online = parse_bool(data.get(MQTT_API_ONLINE))
        if online is not None:
            self.mqtt_online = online

    def update_version(self, data: dict[str, Any]) -> None:
        """Update WebServer version."""
        api_version = data.get(API_VERSION)
        if api_version is not None:
            self.api_version = api_version

            version = Version(api_version)

            self.http_quirks = not AIOHTTP_COALESCE and version < HTTP_QUIRK_VERSION

            if version >= IAQ_BROADCAST_VERSION:
                self.iaq_support = IaqSupport.BROADCAST
            elif version >= IAQ_VERSION:
                self.iaq_support = IaqSupport.SINGLE
            else:
                self.iaq_support = IaqSupport.NONE

    def data(self) -> dict[str, Any]:
        """Return WebServer data."""
        data: dict[str, Any] = {
            AZD_API_FEATURE_DHW: self.get_api_feature(ApiFeature.HOT_WATER),
            AZD_API_FEATURE_IAQ: self.get_api_feature(ApiFeature.IAQ),
            AZD_API_FEATURE_SYSTEMS: self.get_api_feature(ApiFeature.SYSTEMS),
            AZD_API_FEATURE_WEBSERVER: self.get_api_feature(ApiFeature.WEBSERVER),
            AZD_HTTP_QUIRKS: self.get_http_quirks(),
        }

        api_version = self.get_api_version()
        if api_version is not None:
            data[AZD_API_VERSION] = api_version

        cloud_connected = self.get_cloud_connected()
        if cloud_connected is not None:
            data[AZD_CLOUD_CONNECTED] = cloud_connected

        firmware = self.get_firmware()
        if firmware is not None:
            data[AZD_FIRMWARE] = firmware

        full_name = self.get_full_name()
        if full_name is not None:
            data[AZD_FULL_NAME] = full_name

        interface = self.get_interface()
        if interface is not None:
            data[AZD_INTERFACE] = interface

        mac = self.get_mac()
        if mac is not None:
            data[AZD_MAC] = mac

        model = self.get_model()
        if model is not None:
            data[AZD_MODEL] = model

        mqtt_online = self.get_mqtt_online()
        if mqtt_online is not None:
            data[AZD_MQTT_ONLINE] = mqtt_online

        wifi_channel = self.get_wifi_channel()
        if wifi_channel is not None:
            data[AZD_WIFI_CHANNEL] = wifi_channel
        wifi_quality = self.get_wifi_quality()
        if wifi_quality is not None:
            data[AZD_WIFI_QUALITY] = wifi_quality
        wifi_rssi = self.get_wifi_rssi()
        if wifi_rssi is not None:
            data[AZD_WIFI_RSSI] = wifi_rssi

        return data

    def get_api_feature(self, feature: ApiFeature) -> bool:
        """Return WebServer API features."""
        return bool(self.api_features & feature)

    def get_api_version(self) -> str | None:
        """Return WebServer API version."""
        return self.api_version

    def get_cloud_connected(self) -> bool | None:
        """Return WebServer cloud connection."""
        return self.cloud_connected

    def get_firmware(self) -> str | None:
        """Return WebServer firmware."""
        if self.firmware and "." not in self.firmware and len(self.firmware) > 2:
            return f"{self.firmware[0:1]}.{self.firmware[1:]}"
        return self.firmware

    def get_full_name(self) -> str | None:
        """Return full name."""
        return self.get_model()

    def get_http_quirks(self) -> bool:
        """Return WebServer HTTP quirks."""
        return self.http_quirks

    def get_iaq_support(self) -> IaqSupport:
        """Return WebServer IAQ support."""
        return self.iaq_support

    def get_interface(self) -> WebServerInterface | None:
        """Return WebServer network interface."""
        return self.interface

    def get_mac(self) -> str | None:
        """Return WebServer MAC address."""
        return self.mac

    def get_model(self) -> str | None:
        """Return WebServer model."""
        if self.type:
            return str(self.type)
        return None

    def get_mqtt_online(self) -> bool | None:
        """Return WebServer MQTT online status."""
        return self.mqtt_online

    def get_wifi_channel(self) -> int | None:
        """Return WebServer wifi channel."""
        return self.wifi_channel

    def get_wifi_quality(self) -> int | None:
        """Return WebServer wifi quality."""
        return self.wifi_quality

    def get_wifi_rssi(self) -> int | None:
        """Return WebServer wifi RSSI."""
        return self.wifi_rssi

    async def set_api_feature(self, feature: int) -> None:
        """Set API feature."""
        async with self.api_features_lock:
            self.api_features |= feature
