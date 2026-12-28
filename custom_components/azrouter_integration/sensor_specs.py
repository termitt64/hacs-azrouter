# Copyright (c) 2024-2026 Martin Petera
"""Spec dataclasses and value interpreters for azrouter_integration entities."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import TYPE_CHECKING

from .const import LOGGER

if TYPE_CHECKING:
    from typing import Any

    from homeassistant.components.binary_sensor import BinarySensorEntityDescription
    from homeassistant.components.sensor import SensorEntityDescription
    from homeassistant.components.switch import SwitchEntityDescription
    from homeassistant.helpers.device_registry import DeviceInfo

    from .api_request_composer import ApiRequestComposer
    from .data_value_accessor import DataValueAccessor


# ── Value interpreters ────────────────────────────────────────────────────────


class RawValueInterpreter:
    """Converts a raw coordinator value into a sensor native value."""

    def interpret(self, raw: Any) -> Any:
        """Return the native value for the given raw value."""
        return raw


class EnumValueInterpreter[EnumT: Enum](RawValueInterpreter):
    """Interprets a raw int as the name of the matching member of EnumT."""

    def __init__(self, enum_class: type[EnumT]) -> None:
        """Store the enum class used for interpretation."""
        self._enum_class = enum_class
        self._reported: set[str] = set()

    def interpret(self, raw: Any) -> str | None:
        """
        Return the enum member name for the given int value, or None if unknown.

        Each unknown value is logged once. A missing value (None) is not logged.
        """
        if raw is None:
            return None
        try:
            return self._enum_class(raw).name
        except (ValueError, TypeError):
            value = repr(raw)
            if value not in self._reported:
                self._reported.add(value)
                LOGGER.warning("Unknown %s value %s", self._enum_class.__name__, value)
            return None


# ── Spec dataclasses ──────────────────────────────────────────────────────────


@dataclass
class SensorSpec:
    """Bundles a SensorEntityDescription with its data path and device."""

    description: SensorEntityDescription
    path: str
    device_info: DeviceInfo

    def get_value_interpreter(self) -> RawValueInterpreter | None:
        """Return the value interpreter for this spec, or None if not applicable."""
        return None


@dataclass
class EnumSensorSpec(SensorSpec):
    """SensorSpec that pairs a raw int sensor with an enum-based interpreter."""

    value_interpreter: RawValueInterpreter

    def get_value_interpreter(self) -> RawValueInterpreter:
        """Return the interpreter that converts raw values for this enum sensor."""
        return self.value_interpreter


@dataclass
class BinarySensorSpec:
    """Bundles a BinarySensorEntityDescription with its data path and device."""

    description: BinarySensorEntityDescription
    path: str
    device_info: DeviceInfo


@dataclass
class SwitchSpec:
    """Bundles a SwitchEntityDescription with its accessor, request, and device info."""

    description: SwitchEntityDescription
    reader: DataValueAccessor
    writer: ApiRequestComposer
    device_info: DeviceInfo
