# AZRouter Integration

[![GitHub Release][releases-shield]][releases]
[![GitHub Activity][commits-shield]][commits]
[![License][license-shield]](LICENSE)

![Project Maintenance][maintenance-shield]

[![HA Version][ha-version-shield]][ha-version]

_Home Assistant integration for the [A-Z Traders Router SMART][aztraders-azrouter] — a smart EV charging router that manages connected chargers. Polls the router locally over its REST API._

## Table of Contents

- [Installation](#installation)
- [Configuration](#configuration)
- [Entities](#entities)
  - [Router](#router)
  - [Charger](#charger-per-connected-charger)
- [Polling Intervals](#polling-intervals)
- [Contributions](#contributions-are-welcome)

## Installation

### Option A — HACS (recommended)

1. Make sure [HACS](https://hacs.xyz) is installed in your Home Assistant instance.
1. In the HA UI go to **HACS** → **Integrations**, click the **⋮** menu in the top-right corner, and choose **Custom repositories**.
1. Add `https://github.com/termitt64/hacs-azrouter` as a repository of category **Integration** and click **Add**.
1. Search for **AZRouter Integration** in HACS and click **Download**.
1. Restart Home Assistant.

### Option B — Manual

1. Download the latest release archive from the [Releases](https://github.com/termitt64/hacs-azrouter/releases) page.
1. Unpack the archive and copy the `azrouter_integration` folder into the `custom_components` directory of your HA configuration (the same directory that contains `configuration.yaml`). Create `custom_components` if it does not exist yet.
1. Restart Home Assistant.

## Configuration

The integration is configured entirely through the Home Assistant UI — no `configuration.yaml` edits are needed.

1. In the HA UI go to **Settings** → **Devices & Services** → **Integrations**, click **+ Add Integration**, and search for **AZRouter Integration**.
2. Enter the following details:

   | Field | Description |
   | -- | -- |
   | **URL** | Base URL of the router (e.g. `http://192.168.1.1`) |
   | **Username** | Router admin username |
   | **Password** | Router admin password |

3. HA will verify the credentials by connecting to the router. If successful, the integration is ready.

> Only one instance of this integration can be configured at a time (`single_config_entry`).

## Entities

### Router

Platform | Entity | Description
-- | -- | --
`sensor` | Uptime | Router system uptime (reported in days)
`sensor` | Temperature | Router board temperature in °C
`sensor` | Active Device Max Power | Maximum power of the currently active device in W
`sensor` | Cloud Status | Status string returned by the cloud endpoint
`sensor` | Input Power L1 / L2 / L3 | Per-phase input power in W
`sensor` | Input Voltage L1 / L2 / L3 | Per-phase input voltage in V
`sensor` | Input Current L1 / L2 / L3 | Per-phase input current in A
`sensor` | Output Power L1 / L2 / L3 | Per-phase output power in W
`sensor` | Output Energy 0 – 3 | Per-output energy counter in kWh
`sensor` | Regulation Target Power | Configured regulation target power in W
`binary_sensor` | Cloud | Whether the router can reach the A-Z cloud (`connectivity`)
`binary_sensor` | Cloud Registered | Whether the router is registered with the cloud
`binary_sensor` | HDO | State of the HDO (ripple control) signal
`switch` | Master Boost | Enable/disable global boost mode on the router

### Charger (per connected charger)

Platform | Entity | Description
-- | -- | --
`sensor` | Charging Power | Total charging power in W
`sensor` | WiFi Signal | Charger WiFi signal strength in dBm
`sensor` | Boost Source | Active boost source — one of `NoSource`, `Solar`, `Master`, `Manual`, `Hdo`, `Window`, `WindowAndHdo`, `Local`, `Cloud`
`sensor` | Charge Status | Charger state — one of `Disconnected`, `Waiting`, `Charging`, `Overheated`, `Error`, `Unavailable`
`sensor` | Temperature | Charger temperature in °C
`sensor` | Current L1 / L2 / L3 | Per-phase charging current in A
`binary_sensor` | Connected | Whether the charger is connected to the router
`switch` | Boost | Enable/disable boost mode on this charger

## Polling Intervals

Resource | Interval
-- | --
Status, Power, Devices | Every 1 second
Cloud Status, Settings | Every 60 seconds

## Contributions are welcome!

If you want to contribute to this please read the [Contribution guidelines](CONTRIBUTING.md)

***

[aztraders-azrouter]: https://www.aztraders.eu/a-z-router-smart-master
[commits-shield]: https://img.shields.io/github/commit-activity/y/termitt64/hacs-azrouter.svg?style=for-the-badge
[commits]: https://github.com/termitt64/hacs-azrouter/commits/main
[forum-shield]: https://img.shields.io/badge/community-forum-brightgreen.svg?style=for-the-badge
[forum]: https://community.home-assistant.io/
[ha-version-shield]: https://img.shields.io/badge/HA-2026.12%2B-blue.svg?style=for-the-badge
[ha-version]: https://www.home-assistant.io/
[license-shield]: https://img.shields.io/github/license/termitt64/hacs-azrouter.svg?style=for-the-badge
[maintenance-shield]: https://img.shields.io/badge/maintainer-Martin%20Petera-blue.svg?style=for-the-badge
[releases-shield]: https://img.shields.io/github/release/termitt64/hacs-azrouter.svg?style=for-the-badge
[releases]: https://github.com/termitt64/hacs-azrouter/releases
