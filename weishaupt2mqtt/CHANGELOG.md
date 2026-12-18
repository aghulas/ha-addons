# Changelog

Changes of the add-on itself. The bridge has its own
[changelog](https://github.com/aghulas/weishaupt2mqtt/blob/main/CHANGELOG.md); the definitions,
their [release notes](https://github.com/aghulas/ebusd-configuration/releases).

## 0.4.5

- **Definitions 3.7.0 and bridge 0.4.5: the WRSol under its new circuit.** The WRSol 2.0's
  circuit is `wrsol` (it was `sol`) and its tank temperatures `StorageTopTemp` /
  `StorageBottomTemp` (they were `BufferTopTemp` / `BufferBottomTemp`): the values move from
  `weishaupt/sol/state` to `weishaupt/wrsol/state`. The integration 2.5.0 follows the renames and
  keeps the entities' history.
- **`sol/state` kept as an alias (deprecated, removed with the bridge 0.6.0).** The WRSol's state is
  also published on `weishaupt/sol/state` under the former names, read only, and `bridge/info`
  lists `sol`: the integration 2.4 keeps its WRSol whichever is updated first.
- **Five read-only settings of the WTC-A automats**: `ga12/InstallerParameters2` and `3`,
  `ga315/InstallerParameters0`, `4` and `5`, read with the settings and published on
  `weishaupt/ga12/state` / `weishaupt/ga315/state`. Nothing is written to them.
- **Operating mode 20** (`BoilerStandby`) of the room units and heating modules.
- **Installation report, list 2**: the WRSol 2.0's memory reads, at most 120 requests, and any
  left out named.
- ebusd `v26.1-weishaupt.2` as before; `scan_addresses` as before.

## 0.4.4

- **Definitions 3.5.0 and bridge 0.4.4: the heating modules' `HcMode` with its corrected
  layout.** The room unit's part of `em1`…`em8/HcMode` is read one byte later: the requested
  flow setpoint `supplyhcsettemp` keeps its fraction (49.301 where 3.4.0 gave 49), the room
  temperature `roomtemp` is in whole degrees, and a room unit without a sensor gives exactly
  -100, published as `null`. The keys of `weishaupt/em<n>/state` are the same, so the integration
  2.4.0 shows the new values as they come. The integration 2.4.1 bundles 3.5.0 and adds the two
  settings below.
- **Two read-only settings of the WTC 25-A automat 03.15**: `ga315/InstallerParameters2` (P20,
  outside sensor correction) and `InstallerParameters3` (P30, minimum flow temperature), read
  every hour from the automat's EEPROM and published on `weishaupt/ga315/state`. Nothing is
  written to them.
- ebusd `v26.1-weishaupt.2` as before; `scan_addresses` as before.

## 0.4.3

- **Definitions 3.4.0 and bridge 0.4.3: the WRSol 2.0 solar controller.** A WRSol with software
  2522 at `15` (manufacturer TEM) is read with the file `tem/15..sol.SW2522`: buffer top and
  bottom, collector and collector maximum every minute, partial yield (kWh), total yield (MWh) and
  collector pump hours every hour, on `weishaupt/sol/state`. Read only: a command on `sol/set` is
  refused. Use the integration 2.4.0 with it to see it as a device.
- **Counters with no polling class are read.** The bridge 0.4.3 reads every hour the counters the
  definitions give no class: the WRSol's three above, and the boilers' `BurnerServiceHours`, which
  0.4.2 never read and now appears on `bc1/state` and `bc2/state`.
- ebusd `v26.1-weishaupt.2` as before; `scan_addresses` as before.

## 0.4.2

A boiler that nothing else on the bus addresses is now found without any setting: a WTC-OB alone
(no system manager, no room unit) got no definitions, and the bridge listed no boiler.

- **New option `scan_addresses`, default `08`.** About half a minute after the start, for each
  address of the option that has no definitions loaded yet, the add-on has the bundled ebusd scan
  it once (a read of the identification; nothing is written). The answer makes the device known,
  and ebusd's own scan, still running then, loads its file. Where the boiler was already found,
  nothing is sent. Empty the option to switch it off; add `18` (`38`, `78`) for another boiler
  that is not found. No effect with `ebusd_external`.
- **Why not `--scanconfig=08`.** That ebusd setting replaces the question ebusd asks the bus at
  start (which participants exist) by a scan of `08` alone. On a simulated bus it lost the room
  units that make themselves known only by answering that question; with this release ebusd still
  starts with `--scanconfig` and keeps them. A `scan 08` sent by hand minutes after the start
  returns the identification but loads no file (ebusd has stopped scanning new devices by then),
  which is why the add-on does it at start.
- **Definitions 3.3.0 and bridge 0.4.2.** A cascade of up to four gas boilers (`bc3` at `38`,
  `bc4` at `78`) and up to eight heating circuits (`em4` to `em8` at `53` to `57`, settings read
  only) are read and published; nothing is ever written to a boiler. The cascade regulation of the
  bridge's descriptor follows every boiler that answers. Use the integration 2.3.2 with it.
  `bridge/metadata` now holds the messages of the circuits present only, in compact JSON: whole,
  the metadata of 3.3.0 is over 2 MB, more than a Mosquitto 2.1 broker accepts by default, and the
  bridge would not have come online.
- ebusd `v26.1-weishaupt.2` as in 0.4.1.

Earlier versions: the messages of the commits `weishaupt2mqtt add-on …` of this branch.
