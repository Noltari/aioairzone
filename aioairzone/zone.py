"""Airzone Local API Device."""

from __future__ import annotations

from typing import Any

from .common import (
    AirzoneStages,
    EcoAdapt,
    EntityType,
    GrilleAngle,
    OperationAction,
    OperationMode,
    OperationModeMqtt,
    SleepTimeout,
    TemperatureUnit,
    get_system_zone_id,
    parse_bool,
    parse_float,
    parse_int,
    parse_str,
)
from .const import (
    API_AIR_DEMAND,
    API_ANTI_FREEZE,
    API_BUG_MAX_TEMP_FAH,
    API_BUG_MIN_TEMP_FAH,
    API_COLD_ANGLE,
    API_COLD_DEMAND,
    API_COLD_STAGE,
    API_COLD_STAGES,
    API_COOL_MAX_TEMP,
    API_COOL_MIN_TEMP,
    API_COOL_SET_POINT,
    API_DOUBLE_SET_POINT,
    API_DOUBLE_SET_POINT_PARAMS,
    API_ECO_ADAPT,
    API_ERROR_LOW_BATTERY,
    API_ERRORS,
    API_EXT_TEMP,
    API_FLOOR_DEMAND,
    API_HEAT_ANGLE,
    API_HEAT_DEMAND,
    API_HEAT_MAX_TEMP,
    API_HEAT_MIN_TEMP,
    API_HEAT_SET_POINT,
    API_HEAT_STAGE,
    API_HEAT_STAGES,
    API_HUMIDITY,
    API_MASTER_ZONE_ID,
    API_MAX_TEMP,
    API_MIN_TEMP,
    API_MODE,
    API_MODES,
    API_NAME,
    API_ON,
    API_ROOM_TEMP,
    API_SET_POINT,
    API_SLEEP,
    API_SPEED,
    API_SPEEDS,
    API_TEMP_RETURN,
    API_TEMP_STEP,
    API_UNITS,
    AZD_ABS_TEMP_MAX,
    AZD_ABS_TEMP_MIN,
    AZD_ACTION,
    AZD_AIR_DEMAND,
    AZD_ANTI_FREEZE,
    AZD_AVAILABLE,
    AZD_BATTERY_LOW,
    AZD_COLD_ANGLE,
    AZD_COLD_DEMAND,
    AZD_COLD_STAGE,
    AZD_COLD_STAGES,
    AZD_CONNECTED,
    AZD_COOL_TEMP_MAX,
    AZD_COOL_TEMP_MIN,
    AZD_COOL_TEMP_SET,
    AZD_DEMAND,
    AZD_DOUBLE_SET_POINT,
    AZD_ECO_ADAPT,
    AZD_ERRORS,
    AZD_FLOOR_DEMAND,
    AZD_FULL_NAME,
    AZD_HEAT_ANGLE,
    AZD_HEAT_DEMAND,
    AZD_HEAT_STAGE,
    AZD_HEAT_STAGES,
    AZD_HEAT_TEMP_MAX,
    AZD_HEAT_TEMP_MIN,
    AZD_HEAT_TEMP_SET,
    AZD_HUMIDITY,
    AZD_ID,
    AZD_MASTER,
    AZD_MASTER_ZONE,
    AZD_MODE,
    AZD_MODES,
    AZD_NAME,
    AZD_ON,
    AZD_PROBLEMS,
    AZD_SLEEP,
    AZD_SPEED,
    AZD_SPEEDS,
    AZD_SYSTEM,
    AZD_TEMP,
    AZD_TEMP_EXT,
    AZD_TEMP_MAX,
    AZD_TEMP_MIN,
    AZD_TEMP_RET,
    AZD_TEMP_SET,
    AZD_TEMP_STEP,
    AZD_TEMP_UNIT,
    AZD_THERMOSTAT_BATTERY,
    AZD_THERMOSTAT_FW,
    AZD_THERMOSTAT_MODEL,
    AZD_THERMOSTAT_RADIO,
    AZD_THERMOSTAT_SIGNAL,
    DEFAULT_TEMP_MAX_CELSIUS,
    DEFAULT_TEMP_MAX_FAHRENHEIT,
    DEFAULT_TEMP_MIN_CELSIUS,
    DEFAULT_TEMP_MIN_FAHRENHEIT,
    DEFAULT_TEMP_STEP_CELSIUS,
    DEFAULT_TEMP_STEP_FAHRENHEIT,
    ERROR_ZONE,
    MQTT_API_AIR_ACTIVE,
    MQTT_API_HUMIDITY,
    MQTT_API_IS_CONNECTED,
    MQTT_API_MAX,
    MQTT_API_MIN,
    MQTT_API_MODE,
    MQTT_API_PARAMETERS,
    MQTT_API_POWER,
    MQTT_API_RAD_ACTIVE,
    MQTT_API_RANGE_SP,
    MQTT_API_RANGE_SP_COOL,
    MQTT_API_RANGE_SP_HEAT,
    MQTT_API_SETPOINT,
    MQTT_API_SETPOINT_COOL,
    MQTT_API_SETPOINT_HEAT,
    MQTT_API_SPEED_CONF,
    MQTT_API_ZONE_WORK_TEMP,
)
from .entity import Entity
from .thermostat import Thermostat


class Zone(Entity):
    """Airzone Zone."""

    def __init__(self, system_id: int, zone_id: int, zone_data: dict[str, Any]):
        """Zone init."""
        super().__init__(EntityType.Zone, system_id, zone_id)

        self.air_demand: bool | None = None
        self.anti_freeze: bool | None = None
        self.available: bool = True
        self.cold_angle: GrilleAngle | None = None
        self.cold_demand: bool | None = None
        self.cold_stage: AirzoneStages | None = None
        self.cold_stages: list[AirzoneStages] = []
        self.connected: bool | None = None
        self.cool_temp_max: float | None = None
        self.cool_temp_min: float | None = None
        self.cool_temp_set: float | None = None
        self.double_set_point: bool | None = None
        self.eco_adapt: EcoAdapt | None = None
        self.errors: list[str] = []
        self.floor_demand: bool | None = None
        self.heat_angle: GrilleAngle | None = None
        self.heat_demand: bool | None = None
        self.heat_temp_max: float | None = None
        self.heat_temp_min: float | None = None
        self.heat_temp_set: float | None = None
        self.heat_stage: AirzoneStages | None = None
        self.heat_stages: list[AirzoneStages] = []
        self.humidity: int | None = None
        self.id = zone_id
        self.master_zone: int | None = None
        self.mode: OperationMode
        self.modes: list[OperationMode] = []
        self.on: bool
        self.sleep: SleepTimeout | None = None
        self.speed: int | None = None
        self.speeds: list[int] = []
        self.system_id: int = system_id
        self.system_zone_id: str = get_system_zone_id(system_id, zone_id)
        self.temp_ext: float | None = None
        self.temp_ret: float | None = None
        self.temp_set: float | None = None

        self.name: str = f"Airzone {self.get_system_zone_id()}"

        self.update_data(zone_data)

    def update_data(self, zone_data: dict[str, Any]) -> None:
        """Update Zone data."""
        self.available = True

        self.double_set_point_params: bool = (
            zone_data.keys() >= API_DOUBLE_SET_POINT_PARAMS
        )
        self.master = bool(API_MODES in zone_data)
        self.on = bool(zone_data[API_ON])
        self.temp = float(zone_data[API_ROOM_TEMP])
        self.temp_max = float(zone_data[API_MAX_TEMP])
        self.temp_min = float(zone_data[API_MIN_TEMP])
        self.temp_step: float | None = None
        self.temp_unit = TemperatureUnit(zone_data[API_UNITS])
        self.thermostat = Thermostat(zone_data)

        master_zone_id = parse_int(zone_data.get(API_MASTER_ZONE_ID))
        if master_zone_id is not None:
            self.master_zone = master_zone_id

        air_demand = parse_bool(zone_data.get(API_AIR_DEMAND))
        if air_demand is not None:
            self.air_demand = air_demand
        floor_demand = parse_bool(zone_data.get(API_FLOOR_DEMAND))
        if floor_demand is not None:
            self.floor_demand = floor_demand

        anti_freeze = parse_bool(zone_data.get(API_ANTI_FREEZE))
        if anti_freeze is not None:
            self.anti_freeze = anti_freeze

        cold_demand = parse_bool(zone_data.get(API_COLD_DEMAND))
        if cold_demand is not None:
            self.cold_demand = cold_demand
        heat_demand = parse_bool(zone_data.get(API_HEAT_DEMAND))
        if heat_demand is not None:
            self.heat_demand = heat_demand

        double_set_point = parse_bool(zone_data.get(API_DOUBLE_SET_POINT))
        if double_set_point is not None:
            self.double_set_point = double_set_point

        eco_adapt = parse_str(zone_data.get(API_ECO_ADAPT))
        if eco_adapt is not None:
            self.eco_adapt = EcoAdapt(eco_adapt)

        humidity = parse_int(zone_data.get(API_HUMIDITY))
        if humidity is not None:
            self.humidity = humidity

        cold_angle = parse_int(zone_data.get(API_COLD_ANGLE))
        if cold_angle is not None:
            self.cold_angle = GrilleAngle(cold_angle)
        heat_angle = parse_int(zone_data.get(API_HEAT_ANGLE))
        if heat_angle is not None:
            self.heat_angle = GrilleAngle(heat_angle)

        cold_stage = parse_int(zone_data.get(API_COLD_STAGE))
        if cold_stage is not None:
            self.cold_stage = AirzoneStages(cold_stage)
        cold_stages = parse_int(zone_data.get(API_COLD_STAGES))
        if cold_stages is not None:
            self.cold_stages = AirzoneStages(cold_stages).to_list()
        elif self.cold_stage is not None and self.cold_stage.exists():
            self.cold_stages = [self.cold_stage]

        heat_stage = parse_int(zone_data.get(API_HEAT_STAGE))
        if heat_stage is not None:
            self.heat_stage = AirzoneStages(heat_stage)
        heat_stages = parse_int(zone_data.get(API_HEAT_STAGES))
        if heat_stages is not None:
            self.heat_stages = AirzoneStages(heat_stages).to_list()
        elif self.heat_stage is not None and self.heat_stage.exists():
            self.heat_stages = [self.heat_stage]

        cool_temp_max = parse_float(zone_data.get(API_COOL_MAX_TEMP))
        if cool_temp_max is not None:
            self.cool_temp_max = cool_temp_max
        cool_temp_min = parse_float(zone_data.get(API_COOL_MIN_TEMP))
        if cool_temp_min is not None:
            self.cool_temp_min = cool_temp_min
        cool_set_point = parse_float(zone_data.get(API_COOL_SET_POINT))
        if cool_set_point is not None:
            cool_temp_set = self.validate_temp_set(cool_set_point, self.cool_temp_max)
            if cool_temp_set is not None:
                self.cool_temp_set = cool_temp_set

        heat_temp_max = parse_float(zone_data.get(API_HEAT_MAX_TEMP))
        if heat_temp_max is not None:
            self.heat_temp_max = heat_temp_max
        heat_temp_min = parse_float(zone_data.get(API_HEAT_MIN_TEMP))
        if heat_temp_min is not None:
            self.heat_temp_min = heat_temp_min
        heat_set_point = parse_float(zone_data.get(API_HEAT_SET_POINT))
        if heat_set_point is not None:
            heat_temp_set = self.validate_temp_set(heat_set_point, self.heat_temp_max)
            if heat_temp_set is not None:
                self.heat_temp_set = heat_temp_set

        errors: list[dict[str, str]] | None = zone_data.get(API_ERRORS)
        if errors is not None:
            self.errors = []
            for error in errors:
                for key, val in error.items():
                    self.add_error(key, val)

        mode = parse_int(zone_data.get(API_MODE))
        if mode is not None:
            self.mode = OperationMode(mode)
        else:
            self.master = True
            self.mode = OperationMode.AUTO
            self.modes = [self.mode]

        if self.master:
            modes = zone_data.get(API_MODES)
            if modes is not None:
                mode_list = []
                for cur_mode in modes:
                    mode_list += [OperationMode(cur_mode)]
                self.modes = mode_list

        name = parse_str(zone_data.get(API_NAME))
        if name is not None:
            self.name = name

        sleep = parse_int(zone_data.get(API_SLEEP))
        if sleep is not None:
            self.sleep = SleepTimeout(sleep)

        speed = parse_int(zone_data.get(API_SPEED))
        if speed is not None:
            self.speed = speed
        speeds = parse_int(zone_data.get(API_SPEEDS))
        if speeds is not None:
            self.speeds = list(range(0, speeds + 1))

        set_point = parse_float(zone_data.get(API_SET_POINT))
        if set_point is not None:
            temp_set = self.validate_temp_set(set_point, self.temp_max)
            if temp_set is not None:
                self.temp_set = temp_set
        temp_step = parse_float(zone_data.get(API_TEMP_STEP))
        if temp_step is not None:
            self.temp_step = temp_step
        else:
            if self.temp_unit == TemperatureUnit.FAHRENHEIT:
                self.temp_step = DEFAULT_TEMP_STEP_FAHRENHEIT
            else:
                self.temp_step = DEFAULT_TEMP_STEP_CELSIUS

        temp_ext = parse_float(zone_data.get(API_EXT_TEMP))
        if temp_ext is not None:
            self.temp_ext = temp_ext

        temp_ret = parse_float(zone_data.get(API_TEMP_RETURN))
        if temp_ret is not None:
            self.temp_ret = temp_ret

    def update_mqtt(self, data: dict[str, Any]) -> None:
        """Perform Entity MQTT update."""
        params = data.get(MQTT_API_PARAMETERS)
        if params is None:
            return

        air_active = parse_bool(params.get(MQTT_API_AIR_ACTIVE))
        if air_active is not None:
            self.air_demand = air_active

        humidity = parse_int(params.get(MQTT_API_HUMIDITY))
        if humidity is not None:
            self.humidity = humidity

        is_connected = parse_bool(params.get(MQTT_API_IS_CONNECTED))
        if is_connected is not None:
            self.connected = is_connected

        mode = parse_int(params.get(MQTT_API_MODE))
        if mode is not None:
            mqtt_mode = OperationModeMqtt(mode)
            local_mode = mqtt_mode.to_local()
            if local_mode != OperationMode.UNKNOWN:
                self.mode = local_mode

        power = parse_bool(params.get(MQTT_API_POWER))
        if power is not None:
            self.on = power

        rad_active = parse_bool(params.get(MQTT_API_RAD_ACTIVE))
        if rad_active is not None:
            self.floor_demand = rad_active

        range_sp: dict[str, Any] | None = params.get(MQTT_API_RANGE_SP)
        if range_sp is not None:
            range_sp_max = parse_float(range_sp.get(MQTT_API_MAX))
            if range_sp_max is not None:
                self.temp_max = range_sp_max

            range_sp_min = parse_float(range_sp.get(MQTT_API_MIN))
            if range_sp_min is not None:
                self.temp_min = range_sp_min

        range_sp_cool: dict[str, Any] | None = params.get(MQTT_API_RANGE_SP_COOL)
        if range_sp_cool is not None:
            range_sp_cool_max = parse_float(range_sp_cool.get(MQTT_API_MAX))
            if range_sp_cool_max is not None:
                self.cool_temp_max = range_sp_cool_max

            range_sp_cool_min = parse_float(range_sp_cool.get(MQTT_API_MIN))
            if range_sp_cool_min is not None:
                self.cool_temp_min = range_sp_cool_min

        range_sp_heat: dict[str, Any] | None = params.get(MQTT_API_RANGE_SP_HEAT)
        if range_sp_heat is not None:
            range_sp_heat_max = parse_float(range_sp_heat.get(MQTT_API_MAX))
            if range_sp_heat_max is not None:
                self.heat_temp_max = range_sp_heat_max

            range_sp_heat_min = parse_float(range_sp_heat.get(MQTT_API_MIN))
            if range_sp_heat_min is not None:
                self.heat_temp_min = range_sp_heat_min

        setpoint = parse_float(params.get(MQTT_API_SETPOINT))
        if setpoint is not None:
            temp_set = self.validate_temp_set(setpoint, self.temp_max)
            if temp_set is not None:
                self.temp_set = temp_set

        setpoint_cool = parse_float(params.get(MQTT_API_SETPOINT_COOL))
        if setpoint_cool is not None:
            cool_temp_set = self.validate_temp_set(setpoint_cool, self.cool_temp_max)
            if cool_temp_set is not None:
                self.cool_temp_set = cool_temp_set

        setpoint_heat = parse_float(params.get(MQTT_API_SETPOINT_HEAT))
        if setpoint_heat is not None:
            heat_temp_set = self.validate_temp_set(setpoint_heat, self.heat_temp_max)
            if heat_temp_set is not None:
                self.heat_temp_set = heat_temp_set

        speed_conf = parse_int(params.get(MQTT_API_SPEED_CONF))
        if speed_conf is not None:
            self.speed = speed_conf

        zone_work_temp = parse_float(params.get(MQTT_API_ZONE_WORK_TEMP))
        if zone_work_temp is not None:
            self.temp = zone_work_temp

    def data(self) -> dict[str, Any]:
        """Return Airzone zone data."""
        data: dict[str, Any] = {
            AZD_ABS_TEMP_MAX: self.get_abs_temp_max(),
            AZD_ABS_TEMP_MIN: self.get_abs_temp_min(),
            AZD_ACTION: self.get_action(),
            AZD_AVAILABLE: self.get_available(),
            AZD_CONNECTED: self.get_connected(),
            AZD_DEMAND: self.get_demand(),
            AZD_DOUBLE_SET_POINT: self.get_double_set_point(),
            AZD_ID: self.get_id(),
            AZD_MASTER: self.get_master(),
            AZD_MODE: self.get_mode(),
            AZD_NAME: self.get_name(),
            AZD_ON: self.get_on(),
            AZD_PROBLEMS: self.get_problems(),
            AZD_SYSTEM: self.get_system_id(),
            AZD_TEMP: self.get_temp(),
            AZD_TEMP_MAX: self.get_temp_max(),
            AZD_TEMP_MIN: self.get_temp_min(),
            AZD_TEMP_UNIT: self.get_temp_unit(),
        }

        air_demand = self.get_air_demand()
        if air_demand is not None:
            data[AZD_AIR_DEMAND] = air_demand

        floor_demand = self.get_floor_demand()
        if floor_demand is not None:
            data[AZD_FLOOR_DEMAND] = floor_demand

        anti_freeze = self.get_anti_freeze()
        if anti_freeze is not None:
            data[AZD_ANTI_FREEZE] = anti_freeze

        eco_adapt = self.get_eco_adapt()
        if eco_adapt is not None:
            data[AZD_ECO_ADAPT] = eco_adapt

        full_name = self.get_full_name()
        if full_name is not None:
            data[AZD_FULL_NAME] = full_name

        humidity = self.get_humidity()
        if humidity is not None:
            data[AZD_HUMIDITY] = humidity

        cool_temp_max = self.get_cool_temp_max()
        if cool_temp_max:
            data[AZD_COOL_TEMP_MAX] = cool_temp_max
        cool_temp_min = self.get_cool_temp_min()
        if cool_temp_min:
            data[AZD_COOL_TEMP_MIN] = cool_temp_min
        cool_temp_set = self.get_cool_temp_set()
        if cool_temp_set:
            data[AZD_COOL_TEMP_SET] = cool_temp_set
        heat_temp_max = self.get_heat_temp_max()
        if heat_temp_max:
            data[AZD_HEAT_TEMP_MAX] = heat_temp_max
        heat_temp_min = self.get_heat_temp_min()
        if heat_temp_min:
            data[AZD_HEAT_TEMP_MIN] = heat_temp_min
        heat_temp_set = self.get_heat_temp_set()
        if heat_temp_set:
            data[AZD_HEAT_TEMP_SET] = heat_temp_set

        cold_angle = self.get_cold_angle()
        if cold_angle is not None:
            data[AZD_COLD_ANGLE] = cold_angle
        heat_angle = self.get_heat_angle()
        if heat_angle is not None:
            data[AZD_HEAT_ANGLE] = heat_angle

        cold_demand = self.get_cold_demand()
        if cold_demand is not None:
            data[AZD_COLD_DEMAND] = cold_demand
        heat_demand = self.get_heat_demand()
        if heat_demand is not None:
            data[AZD_HEAT_DEMAND] = heat_demand

        cold_stage = self.get_cold_stage()
        if cold_stage is not None:
            data[AZD_COLD_STAGE] = cold_stage
        cold_stages = self.get_cold_stages()
        if cold_stages is not None:
            data[AZD_COLD_STAGES] = cold_stages

        heat_stage = self.get_heat_stage()
        if heat_stage is not None:
            data[AZD_HEAT_STAGE] = heat_stage
        heat_stages = self.get_heat_stages()
        if heat_stages is not None:
            data[AZD_HEAT_STAGES] = heat_stages

        sleep = self.get_sleep()
        if sleep is not None:
            data[AZD_SLEEP] = sleep

        speed = self.get_speed()
        if speed is not None:
            data[AZD_SPEED] = speed
        speeds = self.get_speeds()
        if speeds is not None:
            data[AZD_SPEEDS] = speeds

        errors = self.get_errors()
        if len(errors) > 0:
            data[AZD_ERRORS] = errors

        master_zone = self.get_master_zone()
        if master_zone is not None:
            data[AZD_MASTER_ZONE] = master_zone

        modes = self.get_modes()
        if modes is not None:
            data[AZD_MODES] = modes

        temp_ext = self.get_temp_ext()
        if temp_ext is not None:
            data[AZD_TEMP_EXT] = temp_ext
        temp_ret = self.get_temp_ret()
        if temp_ret is not None:
            data[AZD_TEMP_RET] = temp_ret
        temp_set = self.get_temp_set()
        if temp_set is not None:
            data[AZD_TEMP_SET] = temp_set
        temp_step = self.get_temp_step()
        if temp_step is not None:
            data[AZD_TEMP_STEP] = temp_step

        thermostat_battery = self.thermostat.get_battery()
        if thermostat_battery is not None:
            data[AZD_THERMOSTAT_BATTERY] = thermostat_battery
        thermostat_firmware = self.thermostat.get_firmware()
        if thermostat_firmware is not None:
            data[AZD_THERMOSTAT_FW] = thermostat_firmware
        thermostat_model = self.thermostat.get_model()
        if thermostat_model is not None:
            data[AZD_THERMOSTAT_MODEL] = thermostat_model
        thermostat_radio = self.thermostat.get_radio()
        if thermostat_radio is not None:
            data[AZD_THERMOSTAT_RADIO] = thermostat_radio
        thermostat_signal = self.thermostat.get_signal()
        if thermostat_signal is not None:
            data[AZD_THERMOSTAT_SIGNAL] = thermostat_signal

        battery_low = self.get_battery_low()
        if battery_low is not None:
            data[AZD_BATTERY_LOW] = battery_low

        return data

    def add_error(self, key: str, val: str) -> None:
        """Add zone error."""
        _key = key.casefold()
        if _key == ERROR_ZONE and val not in self.errors:
            self.errors += [val]

    def fix_max_temp(self, max_temp: float) -> float:
        """Fix possibly bugged max temperatures."""
        temp_unit = self.get_temp_unit()
        if temp_unit == TemperatureUnit.FAHRENHEIT:
            if max_temp >= API_BUG_MAX_TEMP_FAH:
                max_temp = max_temp / 10
            elif max_temp <= API_BUG_MIN_TEMP_FAH:
                max_temp = max_temp * 10
        if max_temp == 0.0:
            if temp_unit == TemperatureUnit.FAHRENHEIT:
                max_temp = DEFAULT_TEMP_MAX_FAHRENHEIT
            else:
                max_temp = DEFAULT_TEMP_MAX_CELSIUS
        return round(max_temp, 1)

    def fix_min_temp(self, min_temp: float) -> float:
        """Fix possibly bugged min temperatures."""
        temp_unit = self.get_temp_unit()
        if temp_unit == TemperatureUnit.FAHRENHEIT:
            if min_temp <= API_BUG_MIN_TEMP_FAH:
                min_temp = min_temp * 10
        if min_temp == 0.0:
            if temp_unit == TemperatureUnit.FAHRENHEIT:
                min_temp = DEFAULT_TEMP_MIN_FAHRENHEIT
            else:
                min_temp = DEFAULT_TEMP_MIN_CELSIUS
        return round(min_temp, 1)

    def get_abs_temp_max(self) -> float:
        """Return absolute max temp."""
        temps = [
            self.get_cool_temp_max(),
            self.get_heat_temp_max(),
            self.get_temp_max(),
        ]
        return max(list(temp for temp in temps if temp is not None))

    def get_abs_temp_min(self) -> float:
        """Return absolute min temp."""
        temps = [
            self.get_cool_temp_min(),
            self.get_heat_temp_min(),
            self.get_temp_min(),
        ]
        return min(list(temp for temp in temps if temp is not None))

    def get_action(self) -> OperationAction:
        """Return zone action."""

        if self.get_on():
            if self.get_demand():
                mode = self.get_mode()
                if mode == OperationMode.COOLING:
                    action = OperationAction.COOLING
                elif mode in [OperationMode.AUX_HEATING, OperationMode.HEATING]:
                    action = OperationAction.HEATING
                elif mode == OperationMode.FAN:
                    action = OperationAction.FAN
                elif mode == OperationMode.DRY:
                    action = OperationAction.DRYING
                elif mode == OperationMode.AUTO:
                    action = self.get_auto_mode()
                else:
                    action = OperationAction.OFF
            else:
                action = OperationAction.IDLE
        else:
            action = OperationAction.OFF

        return action

    def get_air_demand(self) -> bool | None:
        """Return zone air demand."""
        if self.air_demand is not None and self.is_stage_supported(AirzoneStages.Air):
            return self.air_demand
        return None

    def get_anti_freeze(self) -> bool | None:
        """Return zone anti freeze."""
        return self.anti_freeze

    def get_auto_mode(self) -> OperationAction:
        """Return action from auto mode."""
        temp_sp = self.get_temp_set()
        temp_min = self.get_temp_min()
        temp_max = self.get_temp_max()
        cool_sp = self.get_cool_temp_set()
        cool_max = self.get_cool_temp_max()
        cool_min = self.get_cool_temp_min()
        heat_sp = self.get_heat_temp_set()
        heat_max = self.get_heat_temp_max()
        heat_min = self.get_heat_temp_min()

        if (
            cool_max is not None
            and cool_min is not None
            and heat_max is not None
            and heat_min is not None
        ):
            cool_match = cool_max == temp_max and cool_min == temp_min
            heat_match = heat_max == temp_max and heat_min == temp_min

            if cool_match and not heat_match:
                return OperationAction.COOLING
            if heat_match and not cool_match:
                return OperationAction.HEATING

        if cool_sp is not None and heat_sp is not None:
            cool_match = cool_sp == temp_sp
            heat_match = heat_sp == temp_sp

            if cool_match and not heat_match:
                return OperationAction.COOLING
            if heat_match and not cool_match:
                return OperationAction.HEATING

        return OperationAction.IDLE

    def get_available(self) -> bool:
        """Return availability."""
        return self.available

    def get_battery_low(self) -> bool | None:
        """Return battery status."""
        battery_low = self.thermostat.get_battery_low()
        if battery_low is not None:
            return battery_low
        if self.thermostat.get_radio():
            return API_ERROR_LOW_BATTERY in self.errors
        return None

    def get_cold_angle(self) -> GrilleAngle | None:
        """Return zone cold angle."""
        return self.cold_angle

    def get_cold_demand(self) -> bool | None:
        """Return zone cold demand."""
        return self.cold_demand

    def get_cold_stage(self) -> AirzoneStages | None:
        """Return zone cold stage."""
        return self.cold_stage

    def get_cold_stages(self) -> list[AirzoneStages] | None:
        """Return zone cold stages."""
        if len(self.cold_stages) > 0:
            return self.cold_stages
        return None

    def get_connected(self) -> bool | None:
        """Return connection status."""
        return self.connected

    def get_cool_temp_max(self) -> float | None:
        """Return zone maximum cool temperature."""
        if self.cool_temp_max is not None:
            return self.fix_max_temp(self.cool_temp_max)
        return None

    def get_cool_temp_min(self) -> float | None:
        """Return zone minimum cool temperature."""
        if self.cool_temp_min is not None:
            return self.fix_min_temp(self.cool_temp_min)
        return None

    def get_cool_temp_set(self) -> float | None:
        """Return zone set cool temperature."""
        if self.cool_temp_set:
            return round(self.cool_temp_set, 1)
        return None

    def get_demand(self) -> bool:
        """Return zone demand."""
        return bool(self.air_demand) or bool(self.floor_demand)

    def get_double_set_point(self) -> bool:
        """Return zone double set point."""
        if self.double_set_point_params:
            if self.double_set_point is not None:
                return self.double_set_point
            return OperationMode.AUTO in self.get_modes()
        return False

    def get_eco_adapt(self) -> EcoAdapt | None:
        """Return zone echo adapt."""
        return self.eco_adapt

    def get_errors(self) -> list[str]:
        """Return zone errors."""
        return self.errors

    def get_floor_demand(self) -> bool | None:
        """Return zone floor demand."""
        if self.floor_demand is not None and self.is_stage_supported(
            AirzoneStages.Radiant
        ):
            return self.floor_demand
        return None

    def get_full_name(self) -> str:
        """Return full name."""
        return f"Airzone [{self.get_system_zone_id()}] {self.get_name()}"

    def get_id(self) -> int:
        """Return zone ID."""
        return self.id

    def get_heat_angle(self) -> GrilleAngle | None:
        """Return zone heat angle."""
        return self.heat_angle

    def get_heat_demand(self) -> bool | None:
        """Return zone heat demand."""
        return self.heat_demand

    def get_heat_stage(self) -> AirzoneStages | None:
        """Return zone heat stage."""
        return self.heat_stage

    def get_heat_stages(self) -> list[AirzoneStages] | None:
        """Return zone heat stages."""
        if len(self.heat_stages) > 0:
            return self.heat_stages
        return None

    def get_heat_temp_max(self) -> float | None:
        """Return zone maximum heat temperature."""
        if self.heat_temp_max is not None:
            return self.fix_max_temp(self.heat_temp_max)
        return None

    def get_heat_temp_min(self) -> float | None:
        """Return zone minimum heat temperature."""
        if self.heat_temp_min is not None:
            return self.fix_min_temp(self.heat_temp_min)
        return None

    def get_heat_temp_set(self) -> float | None:
        """Return zone set heat temperature."""
        if self.heat_temp_set:
            return round(self.heat_temp_set, 1)
        return None

    def get_humidity(self) -> int | None:
        """Return zone humidity."""
        if self.humidity is not None and self.humidity != 0:
            return self.humidity
        return None

    def get_master(self) -> bool:
        """Return zone master/slave."""
        return self.master

    def get_master_zone(self) -> int | None:
        """Return corresponding master zone."""
        return self.master_zone

    def get_mode(self) -> OperationMode:
        """Return zone mode."""
        return self.mode

    def get_modes(self) -> list[OperationMode]:
        """Return zone modes."""
        modes = self.modes

        if len(modes) == 0 and self.mode is not None:
            modes = [self.mode]

        if OperationMode.STOP not in modes:
            modes += [OperationMode.STOP]

        return modes

    def get_name(self) -> str:
        """Return zone name."""
        return self.name

    def get_on(self) -> bool:
        """Return zone on/off."""
        return self.on

    def get_problems(self) -> bool:
        """Return zone problems."""
        return bool(self.errors)

    def get_sleep(self) -> SleepTimeout | None:
        """Return zone sleep time in minutes."""
        return self.sleep

    def get_speed(self) -> int | None:
        """Return zone speed."""
        return self.speed

    def get_speeds(self) -> list[int] | None:
        """Return zone speeds."""
        if len(self.speeds) > 0:
            return self.speeds
        return None

    def get_system_id(self) -> int | None:
        """Return system ID."""
        return self.system_id

    def get_system_zone_id(self) -> str:
        """Return combined system and zone ID."""
        return self.system_zone_id

    def get_temp(self) -> float:
        """Return zone temperature."""
        return round(self.temp, 2)

    def get_temp_ext(self) -> float | None:
        """Return zone exterior temperature."""
        if self.temp_ext is not None:
            return round(self.temp_ext, 1)
        return None

    def get_temp_max(self) -> float:
        """Return zone maximum temperature."""
        return self.fix_max_temp(self.temp_max)

    def get_temp_min(self) -> float:
        """Return zone minimum temperature."""
        return self.fix_min_temp(self.temp_min)

    def get_temp_ret(self) -> float | None:
        """Return zone return temperature."""
        if self.temp_ret is not None:
            return round(self.temp_ret, 1)
        return None

    def get_temp_set(self) -> float | None:
        """Return zone set temperature."""
        if self.temp_set is not None:
            return round(self.temp_set, 1)
        return None

    def get_temp_step(self) -> float | None:
        """Return zone step temperature."""
        if self.temp_step is not None:
            return round(self.temp_step, 1)
        return None

    def get_temp_unit(self) -> TemperatureUnit:
        """Return zone temperature unit."""
        return self.temp_unit

    def is_stage_supported(self, stage: AirzoneStages) -> bool:
        """Check if Airzone Stage is supported."""
        cold_stages = self.get_cold_stages()
        if cold_stages is not None:
            if stage in cold_stages:
                return True
            if len(cold_stages) == 0:
                return True

        heat_stages = self.get_heat_stages()
        if heat_stages is not None:
            if stage in heat_stages:
                return True
            if len(heat_stages) == 0:
                return True

        return cold_stages is None and heat_stages is None

    def set_available(self, available: bool) -> None:
        """Set availability."""
        self.available = available

    def set_modes(self, modes: list[OperationMode]) -> None:
        """Set zone modes."""
        self.modes = modes

    def set_param(self, key: str, value: Any) -> None:
        """Update zone parameter by key and value."""
        if key == API_ANTI_FREEZE:
            self.anti_freeze = bool(value)
        elif key == API_COOL_SET_POINT:
            self.cool_temp_set = float(value)
        elif key == API_COLD_ANGLE:
            self.cold_angle = GrilleAngle(value)
        elif key == API_COLD_STAGE:
            self.cold_stage = AirzoneStages(value)
        elif key == API_ECO_ADAPT:
            self.eco_adapt = EcoAdapt(value)
        elif key == API_HEAT_ANGLE:
            self.heat_angle = GrilleAngle(value)
        elif key == API_HEAT_SET_POINT:
            self.heat_temp_set = float(value)
        elif key == API_HEAT_STAGE:
            self.heat_stage = AirzoneStages(value)
        elif key == API_MODE:
            self.mode = OperationMode(value)
        elif key == API_NAME:
            self.name = str(value)
        elif key == API_ON:
            self.on = bool(value)
        elif key == API_SET_POINT:
            self.temp_set = float(value)
        elif key == API_SLEEP:
            self.sleep = SleepTimeout(value)
        elif key == API_SPEED:
            self.speed = int(value)

    def validate_temp_set(self, temp_set: float, max_val: float | None) -> float | None:
        """Validate Zone temp set against its maximum value."""
        if max_val is not None and max_val != 0.0:
            if temp_set <= max_val:
                return temp_set
            return None
        return temp_set
