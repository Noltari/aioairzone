"""Airzone Local API IAQ Sensor."""

from __future__ import annotations

from typing import Any

from .common import EntityType, get_system_device, parse_float, parse_int, parse_str
from .const import (
    API_CO2_VALUE,
    API_IAQ_INDEX,
    API_IAQ_SCORE,
    API_NAME,
    API_PM2_5_VALUE,
    API_PM10_VALUE,
    API_PRESSURE_VALUE,
    API_TVOC_VALUE,
    AZD_CO2,
    AZD_FULL_NAME,
    AZD_IAQ_INDEX,
    AZD_IAQ_SCORE,
    AZD_ID,
    AZD_NAME,
    AZD_PM2_5,
    AZD_PM10,
    AZD_PRESSURE,
    AZD_SYSTEM,
    AZD_TVOC,
)
from .entity import Entity


class IAQSensor(Entity):
    """Airzone IAQ Sensor."""

    def __init__(self, system_id: int, sensor_id: int, data: dict[str, Any]):
        """IAQ Sensor init."""
        super().__init__(EntityType.IAQ, system_id, sensor_id)

        system_device = get_system_device(system_id, sensor_id)

        self.co2: float | None = None
        self.iaq_index: int | None = None
        self.iaq_score: int | None = None
        self.id: int = sensor_id
        self.name: str = f"Airzone IAQ {system_device}"
        self.pm2_5: float | None = None
        self.pm10: float | None = None
        self.pressure: float | None = None
        self.system_device: str = system_device
        self.system_id: int = system_id
        self.tvoc: float | None = None

        self.update_data(data)

    def update_data(self, data: dict[str, Any]) -> None:
        """Update IAQ Sensor data."""
        name = parse_str(data.get(API_NAME))
        if name:
            self.name = name

        co2 = parse_float(data.get(API_CO2_VALUE))
        if co2 is not None:
            self.co2 = co2

        iaq_index = parse_int(data.get(API_IAQ_INDEX))
        if iaq_index is not None:
            self.iaq_index = iaq_index

        iaq_score = parse_int(data.get(API_IAQ_SCORE))
        if iaq_score is not None:
            self.iaq_score = iaq_score

        pm2_5 = parse_float(data.get(API_PM2_5_VALUE))
        if pm2_5 is not None:
            self.pm2_5 = pm2_5

        pm10 = parse_float(data.get(API_PM10_VALUE))
        if pm10 is not None:
            self.pm10 = pm10

        pressure = parse_float(data.get(API_PRESSURE_VALUE))
        if pressure is not None:
            self.pressure = pressure

        tvoc = parse_float(data.get(API_TVOC_VALUE))
        if tvoc is not None:
            self.tvoc = tvoc

    def data(self) -> dict[str, Any]:
        """Return Airzone IAQ Sensor data."""
        data: dict[str, Any] = {
            AZD_FULL_NAME: self.get_full_name(),
            AZD_ID: self.get_id(),
            AZD_NAME: self.get_name(),
            AZD_SYSTEM: self.get_system_id(),
        }

        co2 = self.get_co2()
        if co2 is not None:
            data[AZD_CO2] = co2

        iaq_index = self.get_iaq_index()
        if iaq_index is not None:
            data[AZD_IAQ_INDEX] = iaq_index

        iaq_score = self.get_iaq_score()
        if iaq_score is not None:
            data[AZD_IAQ_SCORE] = iaq_score

        pm2_5 = self.get_pm2_5()
        if pm2_5 is not None:
            data[AZD_PM2_5] = pm2_5

        pm10 = self.get_pm10()
        if pm10 is not None:
            data[AZD_PM10] = pm10

        pressure = self.get_pressure()
        if pressure is not None:
            data[AZD_PRESSURE] = pressure

        tvoc = self.get_tvoc()
        if tvoc is not None:
            data[AZD_TVOC] = tvoc

        return data

    def get_co2(self) -> float | None:
        """Return IAQ Sensor IAQ CO2."""
        return self.co2

    def get_full_name(self) -> str:
        """Return IAQ Sensor full name."""
        return f"Airzone IAQ [{self.get_system_device()}] {self.get_name()}"

    def get_iaq_index(self) -> int | None:
        """Return IAQ Sensor IAQ index."""
        return self.iaq_index

    def get_iaq_score(self) -> int | None:
        """Return IAQ Sensor IAQ score."""
        return self.iaq_score

    def get_id(self) -> int:
        """Return IAQ Sensor ID."""
        return self.id

    def get_name(self) -> str:
        """Return IAQ Sensor name."""
        return self.name

    def get_pm2_5(self) -> float | None:
        """Return IAQ Sensor PM[2.5]."""
        return self.pm10

    def get_pm10(self) -> float | None:
        """Return IAQ Sensor PM[10]."""
        return self.pm10

    def get_pressure(self) -> float | None:
        """Return IAQ Sensor pressure."""
        return self.pressure

    def get_system_device(self) -> str:
        """Return combined system and device ID."""
        return self.system_device

    def get_system_id(self) -> int:
        """Return IAQ Sensor system ID."""
        return self.system_id

    def get_tvoc(self) -> float | None:
        """Return IAQ Sensor TVOC."""
        return self.tvoc
