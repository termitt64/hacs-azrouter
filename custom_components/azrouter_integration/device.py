# Copyright (c) 2024-2026 Martin Petera
"""
Representation of AZ Router and linked devices.

Main purpose is to ease creation of DeviceInfo.
"""

from abc import ABC, abstractmethod
from collections.abc import Callable, Mapping
from typing import Any

from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo

from .const import DOMAIN, LOGGER
from .coordinator import AZRouterDataUpdateCoordinator
from .data_value_accessor import DataValueAccessor

# Registry mapping deviceType strings to device classes.
# Register new device types with @register_device_type("<type>").
_DEVICE_TYPE_REGISTRY: dict[str, type] = {}


def _as_str(value: Any) -> str | None:
    """
    Convert a device registry field to str (or None).

    HA 2026.12+ rejects non-string values (e.g. int hw_version) in DeviceInfo.
    """
    return None if value is None else str(value)


def register_device_type(device_type: str) -> Callable[[type], type]:
    """Register a device class for a given deviceType string - Decorator."""

    def decorator(cls: type) -> type:
        _DEVICE_TYPE_REGISTRY[device_type] = cls
        return cls

    return decorator


class AZDeviceBase(ABC):
    """Base class for AZ Devices."""

    def __init__(self, dev_data: Mapping[str, Any]) -> None:
        """Initialize common Device structure (raw_data)."""
        self._raw_data = dev_data

    @abstractmethod
    def get_device_info(self) -> DeviceInfo:
        """Create HA DeviceInfo object."""


class AZRouter(AZDeviceBase):
    """Representation of A-Z Router."""

    def __init__(self, dev_data: Mapping[str, Any]) -> None:
        """Construct root AZRouter device."""
        super().__init__(dev_data)

    @property
    def mac(self) -> str:
        """Return the MAC address, which identifies the router in the registry."""
        return self._raw_data["mac"]

    def get_device_info(self) -> DeviceInfo:
        """Create HA DeviceInfo object."""
        d = self._raw_data
        mac = self.mac
        serial = "{} (mac: {})".format(d["sn"], mac)
        sw = "{}; {}".format(d["fw"], d["www"])
        return DeviceInfo(
            identifiers={(DOMAIN, mac)},
            name="A-Z Router SMART",
            manufacturer="A-Z Traders",
            model="Router SMART",
            serial_number=serial,
            sw_version=sw,
            hw_version=_as_str(d.get("hw")),
        )


@register_device_type("4")
class AZCharger(AZDeviceBase):
    """Representation of an AZ Charger device linked to the router."""

    def __init__(
        self,
        dev_data: Mapping[str, Any],
        router_mac: str,
        router_device_id: str,
    ) -> None:
        """Construct AZCharger device."""
        super().__init__(dev_data)
        self._router_mac = router_mac
        self._router_device_id = router_device_id

    @property
    def device_id(self) -> int:
        """Return the device id."""
        return self._raw_data["common"]["id"]

    def get_device_info(self) -> DeviceInfo:
        """Create HA DeviceInfo object."""
        c = self._raw_data["common"]
        identifier = f"{self._router_mac}_{c['id']}"
        return DeviceInfo(
            identifiers={(DOMAIN, identifier)},
            name=c["name"],
            manufacturer="A-Z Traders",
            model="AZ Charger",
            sw_version=_as_str(c.get("fw")),
            hw_version=_as_str(c.get("hw")),
            via_device_id=self._router_device_id,
        )


class AZDeviceFactory:
    """Factory to create devices."""

    def __init__(self, coordinator: AZRouterDataUpdateCoordinator) -> None:
        """Initialize Factory with Coordinator."""
        self._coordinator = coordinator

    def _extract_data(self, path: str) -> Mapping[str, Any]:
        """Extract a value from coordinator data at the given dot-separated path."""
        return DataValueAccessor(path).extract(self._coordinator.data)

    def create_router(self) -> AZRouter:
        """Create the root AZRouter object from data provided by coordinator."""
        return AZRouter(self._extract_data("status.system"))

    def create_devices(self) -> list[AZDeviceBase]:
        """
        Create AZDevice objects from data provided by coordinator.

        The router must already be in the device registry (see async_setup_entry),
        because linked devices refer to it by its registry id.
        """
        router = self.create_router()
        devices: list[AZDeviceBase] = [router]

        router_mac = router.mac
        router_device_id = dr.async_get_device_id_by_identifier(
            self._coordinator.hass,
            (DOMAIN, router_mac),
            config_entry_id=self._coordinator.config_entry.entry_id,
        )
        for dev_data in self._coordinator.data.get("devices", []):
            device_type = str(dev_data.get("deviceType", ""))
            cls = _DEVICE_TYPE_REGISTRY.get(device_type)
            if cls is not None:
                devices.append(cls(dev_data, router_mac, router_device_id))
            else:
                LOGGER.warning("Unknown device type %s — skipping", device_type)

        return devices
