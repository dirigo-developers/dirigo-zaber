from threading import RLock

from dirigo import units
from dirigo.hw_interfaces.scanner import ObjectiveZScanner
from dirigo.hw_interfaces.stage import StageInfo
from zaber_motion import Units
from zaber_motion.ascii import Connection
from zaber_motion.ascii.axis import Axis


class ZaberObjectiveZActuator(ObjectiveZScanner):
    def __init__(
        self,
        serial_port: str,
        device_number: int = 1,
        axis_number: int = 1,
        axis: str = "z",
        **kwargs
    ) -> None:
        
        # Check arguments
        if not serial_port:
            raise ValueError("`serial_port` must be a non-empty string.")
        if device_number < 1:
            raise ValueError("`device_number` must be >= 1.")
        if axis_number < 1:
            raise ValueError("`axis_number` must be >= 1.")

        super().__init__(axis=axis, **kwargs)

        self._lock = RLock()
        self._serial_port = serial_port
        self._device_number = device_number
        self._axis_number = axis_number

        self._connection = Connection.open_serial_port(serial_port)

        device_list = self._connection.detect_devices()
        if len(device_list) < 1:
            raise RuntimeError("No devices found on the connection")
        if len(device_list) > 1:
            raise RuntimeError("More than 1 device found on the connection")
        self._device = device_list[0]
        
        self._axis: Axis = self._device.get_axis(axis_number)

    @property
    def device_info(self) -> StageInfo:
        identity = self._device.identify()
        return StageInfo(manufacturer="Zaber", model=identity.name) # TODO get model from

    def close(self) -> None:
        with self._lock:
            self._connection.close()

    def _get_device_position_limits(self) -> units.PositionRange:
        with self._lock:
            lo = self._axis.settings.get("limit.min", Units.LENGTH_MILLIMETRES)
            hi = self._axis.settings.get("limit.max", Units.LENGTH_MILLIMETRES)
        return units.PositionRange(min=f"{lo} mm", max=f"{hi} mm")

    def _get_device_position(self) -> units.Position:
        with self._lock:
            position_mm = self._axis.get_position(Units.LENGTH_MILLIMETRES)
        return units.Position(f"{position_mm} mm")

    def _move_to_device(self, position: units.Position, blocking: bool = False) -> None:
        if not isinstance(position, units.Position):
            raise TypeError("`position` must be a Position object.")
        
        with self._lock:
            self._axis.move_absolute(
                position        = float(position),
                unit            = Units.LENGTH_METRES,
                wait_until_idle = blocking
            )

    def _move_velocity_device(self, velocity: units.Velocity) -> None:
        if not isinstance(velocity, units.Velocity):
            raise TypeError("`velocity` must be a Velocity object.")
        
        with self._lock:
            self._axis.move_velocity(
                velocity = float(velocity),
                unit     = Units.VELOCITY_METRES_PER_SECOND
            )

    @property
    def moving(self) -> bool:
        with self._lock:
            return bool(self._axis.is_busy())

    def stop(self) -> None:
        with self._lock:
            self._axis.stop()

    def home(self, blocking: bool = False) -> None:
        with self._lock:
            self._axis.home(wait_until_idle=blocking)

    @property
    def homed(self) -> bool:
        with self._lock:
            return bool(self._axis.is_homed())

    @property
    def max_velocity(self) -> units.Velocity:
        with self._lock:
            max_velocity_mm_s = float(
                self._axis.settings.get(
                    "maxspeed",
                    Units.VELOCITY_MILLIMETRES_PER_SECOND,
                )
            )
        return units.Velocity(f"{max_velocity_mm_s} mm/s")

    @max_velocity.setter
    def max_velocity(self, value: units.Velocity) -> None:
        if not isinstance(value, units.Velocity):
            raise TypeError("`max_velocity` must be set with a Velocity object.")
        
        max_velocity_mm_s = float(value) * 1e3
        with self._lock:
            self._axis.settings.set(
                "maxspeed",
                max_velocity_mm_s,
                Units.VELOCITY_MILLIMETRES_PER_SECOND,
            )

    @property
    def acceleration(self) -> units.Acceleration:
        with self._lock:
            acceleration_mm_s2 = float(
                self._axis.settings.get(
                    "accel",
                    Units.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED,
                )
            )
        return units.Acceleration(f"{acceleration_mm_s2} mm/s^2")

    @acceleration.setter
    def acceleration(self, value: units.Acceleration) -> None:
        if not isinstance(value, units.Acceleration):
            raise TypeError("`acceleration` must be set with an Acceleration object.")
        
        acceleration_mm_s2 = float(value) * 1e3
        with self._lock:
            self._axis.settings.set(
                "accel",
                acceleration_mm_s2,
                Units.ACCELERATION_MILLIMETRES_PER_SECOND_SQUARED,
            )
