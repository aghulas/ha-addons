# Weishaupt2MQTT

This add-on reads a Weishaupt WTC / Kromschröder WCM heating system over eBUS and publishes it on
MQTT under `weishaupt/…`. It bundles ebusd (the build `v26.1-weishaupt.3`, not reachable from
outside the add-on), the Weishaupt definitions `weishaupt-4.11.0` (0.6.1 to 0.6.3 also bundled a pre-release of them
for the option `definitions_preview`; 0.7.0 and later bundle none) and the bridge
[weishaupt2mqtt](https://github.com/aghulas/weishaupt2mqtt), whose README is the full manual:
topics, writing, undoing, limits. This page covers the add-on only.

It creates no Home Assistant entity by itself. Entities come from the integration
[ha-weishaupt](https://github.com/aghulas/ha-weishaupt) in its Weishaupt2MQTT mode, or from MQTT
sensors you declare.

Unofficial. Checked on one installation: two WTC-GB 250 boilers in cascade, a WCM-KA 3.0 system
manager, two WCM-EM heating modules, two WCM-FS room units, a network eBUS adapter, Home Assistant
OS on a 64-bit ARM board with the Mosquitto broker add-on. A USB adapter (0.5.0) was not tried on
a bus.

## Before you start

- An eBUS adapter, on the network or, from 0.5.0, on USB (see [The adapter](#the-adapter)).
- The **Mosquitto broker** add-on and the MQTT integration.
- No other ebusd on the same adapter: stop the eBUSd add-on if it uses it.
- If you want the integration ha-weishaupt: take its version 2.0.0 or later, which is added once
  this add-on runs (*Add integration → Weishaupt → Weishaupt2MQTT (MQTT bridge)*). From 0.2.0 the
  add-on bundles the definitions 3.x, which versions before 2.0.0 do not read; versions before
  1.5.0 cannot create their entry with this add-on alone either. An existing entry is switched
  from its *⋮ → Reconfigure* menu. From 0.4.0 the add-on bundles the definitions 3.2 (3.2.3 from
  0.4.1; 3.3.0 from 0.4.2; 3.4.0 from 0.4.3; 3.5.0 from 0.4.4; 3.7.0 from 0.4.5; 3.8.0 from 0.5.1; 3.9.0 from 0.5.2; 4.0.0 from 0.7.0; 4.1.0 from 0.8.0; 4.2.0 from 0.9.0; 4.3.0 from 0.10.0; 4.4.0 from 0.11.0; 4.5.0 from 0.12.0; 4.6.0 from 0.13.0; 4.7.0 from 0.14.0; 4.7.1 from 0.14.2; 4.8.0 from 0.15.0; 4.9.0 from 0.16.0; 4.10.0 from 0.17.0; 4.10.1 from 0.17.2; 4.11.0 from 2027.1.0): update it before the integration 2.3.0, or together (see [Definitions 3.2](#definitions-32));
  for the definitions 3.3.0, the integration 2.3.2; for 3.4.0, 2.4.0; for 3.5.0, 2.4.1; for 3.7.0, 3.8.0 and 3.9.0, 2.5.0; for 4.0.0 and 4.1.0, 2.7.0; for 4.2.0, 2.8.0, for 4.3.0, 2.9.0, for 4.4.0, 2.10.0, for 4.5.0, 2.11.0, for 4.6.0, 2.12.0, for 4.7.0, 2.13.0, for 4.7.1, 2.14.0, for 4.8.0, 2.16.0 to see their new values, for 4.9.0, 2.17.0 for 4.10.0, 2.19.0 to change its new settings and for 4.11.0, 2027.1.0 to see its new values (2.6.0 and
  earlier refuse definitions 4.x: update the integration together with the add-on 0.7.0).

## Set up

1. **Configuration** tab: name your adapter (see [The adapter](#the-adapter)): `ebus_device` in
   ebusd's form, for example `ens:<address>:9999` for an enhanced-protocol network adapter, or a
   USB adapter picked in `ebus_usb_device` (enhanced protocol by default, `ebus_usb_protocol`). Leave the rest for a first start; the broker's address
   and credentials are found by themselves. On the **Info** tab, turn **Watchdog** on (see
   [When ebusd or the bridge stops](#when-ebusd-or-the-bridge-stops)).
2. Start the add-on. It was built on your machine at install; the first start needs no download.
3. **Log** tab. About half a minute after the start:

   ```text
   Supervisor token detected, checking for MQTT service...
   Waiting for internal ebusd on 127.0.0.1:8888...
   Address 08: definitions loaded, no scan needed.
   … INFO weishaupt2mqtt.bridge: Connected to ebusd (26.1.p20261120), definitions 4.11.0, circuits=[…], checksum=present
   ```

   `circuits=` lists the device codes found (`bc1`, `bc2`, `ka`, `em1`–`em3`, `fs1`–`fs3`, from 0.12.0 `fs4`, from 0.14.0 `fs5`–`fs8` and `bc5`; `ob` in
   place of `bc1` for an oil boiler WTC-OB, read only; from 0.4.2 `bc3`, `bc4` and `em4`–`em8` on
   larger cascades; from 0.4.3 `sol` for a WRSol solar controller, read only; from 0.15.0 `ga216` in place of `bc1` for a
   gas boiler WTC-A with software 02.16, read only).
   `circuits=['broadcast']` alone with `checksum=unknown` means no device was found yet. A line
   `ebusd lists [...] but holds no definitions of them yet` names the devices ebusd has heard but
   not identified: they are read as soon as ebusd's scan gets through, and are listed meanwhile on
   `circuits_waiting` of `weishaupt/bridge/info`. Lines
   `[bus error] unable to open …` every few seconds mean ebusd does not reach the adapter.
   `No eBUS adapter found by mDNS; trying again in 60 s.` means step 1 was skipped (up to 0.4.5 the
   add-on stopped with `ERROR: EBUS_DEVICE is required unless EBUSD_EXTERNAL=true`).
   `Address 08: no definitions loaded yet, scanned: …` is normal for a boiler that nothing else on
   the bus addresses, such as a lone WTC-OB (see [Finding the boiler](#finding-the-boiler)).
4. *Settings → Devices & services → MQTT → Configure → Listen to a topic*, `weishaupt/#`:
   `weishaupt/bridge/state` reads `online`, `weishaupt/bridge/info` lists the circuits, and one
   `weishaupt/<circuit>/state` per device follows. The first full pass over all settings and
   programs took about a quarter of an hour on the test installation.

`online` means values are being read: the bridge is connected to the broker, ebusd answers, it has
a signal on the bus and the reading loop works. Otherwise `weishaupt/bridge/state` reads `offline`
and `"health"` in `weishaupt/bridge/info` says why (`ebusd_unreachable`, `no_bus_signal`: look at
the adapter, `reading_failed`, `reading_stalled`: look at the log) and since when. Settings and
counters are read once an hour, live values every 15 to 60 s.

## Options

| Option | Default | Meaning |
|---|---|---|
| `ebus_device` | *(empty)* | The adapter, in ebusd's `--device` form: a network adapter, or a USB adapter with its protocol (`enh:/dev/serial/by-id/…`, not checked by Home Assistant at start). Wins over `ebus_usb_device` when both are set. See [The adapter](#the-adapter). |
| `ebus_usb_device` | *(none)* | A USB or serial adapter picked from the list, used when `ebus_device` is empty. From 0.5.0. |
| `ebus_usb_protocol` | `enhanced` | How ebusd talks to `ebus_usb_device`: `enhanced` (`enh:<path>`) or `standard` (the bare path, ebusd's plain protocol). From 0.5.0. |
| `ebusd_address` | `31` | ebusd's own bus address. Keep `31`. |
| `ebusd_external` | `false` | `true`: use an ebusd outside the add-on (`ebusd_host`, `ebusd_port`) with these definitions loaded, instead of the bundled one. From definitions 4.0.0 start it with `--accesslevel=install`, or the installer settings cannot be written (the bundled ebusd has it from 0.6.0). |
| `ebusd_host`, `ebusd_port` | `127.0.0.1`, `8888` | Leave as is with the bundled ebusd. |
| `mqtt_host`, `mqtt_port` | `core-mosquitto`, `1883` | The broker. No TLS. |
| `mqtt_username`, `mqtt_password` | *(empty)* | Empty: taken from the Mosquitto broker add-on. |
| `base_topic` | `weishaupt` | First level of every topic. |
| `writes_enabled` | `false` | Start value of the user-level write switch: room and hot-water setpoints, holiday settings, weekly programs, from 0.16.0 the operating mode of the heating circuits (56 settings). |
| `installer_writes_enabled` | `false` | Start value of the installer-level write switch (limits, legionella, cascade…, from 0.16.0 circuit type, inputs and outputs: 130 settings). Acts only with `writes_enabled` on; each command must also carry `"confirm": true`. A change at run time lasts until the next start (below). |
| `boiler_writes_enabled` | `false` | **Not tried on a real boiler by this project: read [Writing to a boiler](#writing-to-a-boiler) first.** Allows the write of one setting of one boiler, on top of the two switches above. |
| `allow_stock_ebusd` | `false` | Only with `ebusd_external` and an official ebusd. No effect with the bundled one. |
| `max_writes_per_hour` | `30` | Hourly write budget, 1 to 200. |
| `clock_sync_enabled` | `false` | `true`: every 30 minutes (first time 30 minutes after the start) the bridge sets the date and time of the whole installation from the clock of Home Assistant's machine, at second 00 of a minute. It is a write: it also needs `writes_enabled`, and counts in the hourly budget. Sending was not checked on a bus in 0.1.4: watch the time on a room unit after the first one. Each attempt is on `weishaupt/bridge/journal` (`"kind": "clock"`). **Up to 0.1.3 this option stopped all reading: update before switching it on.** |
| `report_raw_reads` | `false` | `true`: the bundled ebusd starts with `--enablehex`, so that the installation report (asked by the companion's *Prepare an installation report*) can also read, as raw bytes, the requests of its fixed list that no definition covers yet. Reads only; the bridge sends nothing else as `hex`, but any other program on the add-on's loopback could. No effect with `ebusd_external`. Without it the report keeps the reads through definitions and says the others were not possible. |
| `experimental_reads` | `false` | From 0.6.0, with definitions 4.0.0 and later (0.7.0 bundles 4.0.0 and its 326 hypotheses, 0.8.0 bundles 4.1.0 and its 373, 0.9.0 bundles 4.2.0 and its 334, 0.10.0 bundles 4.3.0 with the same 334, 0.11.0 bundles 4.4.0 and its 336, 0.12.0 bundles 4.5.0 and its 340, 0.13.0 bundles 4.6.0 and its 388, 0.14.0 bundles 4.7.0 and its 938, 0.14.2 bundles 4.7.1 and its 908, 0.15.0 bundles 4.8.0 and its 1054, 0.16.0 bundles 4.9.0 and its 1050, 0.17.0 bundles 4.10.0 and its 1035; with the 3.9.0 of 0.6.0 to 0.6.3, which carries none, no effect, the log says so). `true`: the bundled ebusd is also granted the level `NOT_YET_CONFIRMED`, at which the definitions ship their **hypotheses**, values whose meaning comes from the vendor's software and is not established yet. The bridge reads them with the settings, publishes them marked experimental, never writes them, and the installation report lists what each one read with what to compare on the panel, and a link to a new GitHub issue with those lines filled in: write the panel values, attach the report, and your installation helps confirm or refute them. Reads only. With `ebusd_external`, start that ebusd with `--accesslevel="install;NOT_YET_CONFIRMED"` yourself. |
| `definitions_preview` | `false` | From 0.6.0. `true`: the bundled ebusd and the bridge run the **pre-release** of the definitions bundled in this version of the add-on (a GitHub pre-release, its version ending in `-rc.N`, published for testing before the release) instead of the stable set. 0.7.0 bundles none: 4.0.0 is its stable set, and the option says so in the log (0.6.3 bundled `4.0.0-rc.4`, 0.6.2 `4.0.0-rc.3`, 0.6.1 `4.0.0-rc.2`, 0.6.0 none). The start of the log says which set is loaded (`Definitions: 4.0.0-rc.4, a pre-release …` or `Definitions: 3.9.0 (stable).`), `weishaupt/bridge/info` gives `definitions_version` and `definitions_set` (`stable` or `preview`), and the installation report's bridge line says `(preview)`. No effect, said in the log, when this version bundles no pre-release, when the one it bundles is not newer than the stable set (once the release is out), or with `ebusd_external` (the add-on cannot change that ebusd's definitions). Combines with `experimental_reads`: the pre-release's hypotheses are then read. A new pre-release comes with an update of the add-on, as the stable definitions do. Switch it off to come back to the stable set. |
| `room_unit_modules` | *(empty)* | For the regulation descriptor (`weishaupt/bridge/descriptor`) only: which heating module drives the circuit of each room unit, by circuit, for example `fs2=em2,fs3=em3`. A fact of your installation; empty, each device is described on its own. Changes neither reads nor writes. |
| `scan_addresses` | `08` | Addresses the add-on has ebusd scan once at start when no definitions are loaded there yet, comma-separated (`08,18`). A device that did not answer at start is asked again every 10 minutes (from 0.8.1). Empty: only the devices ebusd finds by itself. A scan reads the identification; nothing is written. No effect with `ebusd_external`. See [Finding the boiler](#finding-the-boiler). |
| `log_level` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR`. |

The two write switches can be changed while the add-on runs (the **Writes** switch of the
integration, or a message on `weishaupt/bridge/config/set`), until the next start: **at each
start the two options decide**, whatever was switched while the add-on ran.
`weishaupt/bridge/info` shows what is in force. Up to 0.4.0 the add-on kept a switch changed at
run time in its data folder, and that stored state won over the options at the next start: a
**Writes** switch turned on once stayed on after a restart or an update, even with
`writes_enabled: false`. 0.4.1 takes it out of the data folder at start and no longer stores it;
after updating, check that `bridge/info` → `writes.enabled` reads what the option says.
A command published **retained** on `weishaupt/bridge/config/set` (or any other command topic) is
not carried out either: up to 0.4.0 the broker delivered it again at each start of the add-on,
which turned writes on again; from 0.4.1 it is cleared from the broker, with a warning in the log.
Publish commands without `retain`. Switching the integration's **Writes** off also
switches the installer level off; to switch it on again, publish
`{"installer_writes_enabled": true}` on `weishaupt/bridge/config/set` (*Developer tools → Actions
→ `mqtt.publish`*).

## The adapter

ebusd reaches the bus through one adapter, given in one of two options:

- **`ebus_device`**, ebusd's own device string. A network adapter: `ens:<address>:9999` (enhanced
  protocol, high speed), `enh:<address>:9999` (enhanced) or `tcp:<address>:<port>` (plain). A USB
  adapter that speaks the enhanced protocol, as most current ones do:
  `enh:/dev/serial/by-id/<its name>` (the path is shown in `ebus_usb_device`'s list and under
  *Settings → System → Hardware*).
- **`ebus_usb_device`**, a USB or serial adapter picked from the list, with
  **`ebus_usb_protocol`**: `enhanced` (the default: the add-on passes `enh:<path>`, for most
  current adapters) or `standard` (the bare path, ebusd's plain protocol, for older adapters). If
  you picked a `/dev/ttyUSB…` or `/dev/ttyACM…` name and the adapter also has one under
  `/dev/serial/by-id/`, the add-on uses that one, which does not change from one boot to the next
  (the log says `using that stable name`).

When both are set, `ebus_device` wins and the log says so. From 0.5.0 the add-on asks Home
Assistant for the serial devices (`uart`), so a USB path works in either option; up to 0.4.5 the
container saw no USB device at all.

### A USB adapter that appears late

Some USB adapters show up only some seconds after a boot. Three things help:

- The add-on starts after Home Assistant Core (`startup: application`, from 0.5.0; up to 0.4.5 it
  started before), which gives the adapter more time. The Mosquitto broker still starts before it.
- When the adapter's node is missing at start, the add-on waits for it up to 60 s
  (`Waiting for the USB adapter …`, then `present after N s`), and then starts ebusd anyway, which
  keeps trying to open it.
- Home Assistant itself checks, before starting the add-on, that the device picked in
  `ebus_usb_device` exists. If it does not, the add-on is not started at all (a repair *failed to
  start*, `Device '…' does not exist` in the Supervisor log) and the wait above never runs. If
  that happens to you, clear
  `ebus_usb_device` and write the path in `ebus_device` instead (`enh:/dev/serial/by-id/<name>`,
  or the bare path for the standard protocol): that field is not checked, the add-on can see a
  serial device that appears later, and the wait applies to it too.

When both are empty, ebusd is started without a device and looks for an adapter by mDNS (eBUS
Adapter Shield). The add-on runs in Home Assistant's add-on network, which multicast does not
reach, so it will most likely find nothing: ebusd gives up after three tries, and the add-on
starts it again every minute (`No eBUS adapter found by mDNS; trying again in 60 s.`) instead of
stopping. Name the adapter to get past it. The add-on does not run on the host network: ebusd's
command port, bound to the container's loopback, would then be open to every program of the host.

## When ebusd or the bridge stops

From 0.5.0 the add-on watches both. If the bundled ebusd or the bridge exits, the add-on stops the
other and exits with an error, so that it shows as stopped rather than half running. With
**Watchdog** on (the add-on's **Info** tab), the Supervisor then starts it again, ebusd and bridge
together; without it, the add-on stays stopped until you start it. Up to 0.4.5 a dead ebusd left
the bridge running with `weishaupt/bridge/state` `offline` (`ebusd_unreachable`) until the add-on
was restarted by hand.

The image also has a Docker health check: once the bridge has started, the bundled ebusd must
answer on its loopback command port within 10 s, checked every minute. It does not depend on the
bus signal (an adapter or bus problem is not mended by a restart; it shows as `no_bus_signal` in
`weishaupt/bridge/info`), and with `ebusd_external` it always passes. A hung ebusd makes the add-on
unhealthy, which the Supervisor's watchdog also acts on.

## Finding the boiler

ebusd loads the definitions of a device once it has scanned it (read its identification). It
scans the devices it has seen on the bus, and for that it starts by asking the bus which
participants exist. A boiler that nothing else on the bus addresses is never seen: a WTC-OB alone,
without system manager or room unit, only broadcasts its status, and its automat at `08` got no
definitions. The bridge then lists no boiler.

From 0.4.2 the add-on checks, about half a minute after the start, that definitions are loaded at
each address of `scan_addresses` (`08`, the boiler, by default). Where none are, it has ebusd scan
that address once; the answer makes the boiler known and ebusd loads its file within seconds. On an
installation where the boiler was already found, the log says `definitions loaded, no scan
needed` and nothing is sent. Nothing else changes: ebusd is still started with `--scanconfig`, so
it keeps asking the bus which participants exist.

Why not `--scanconfig=08`, the setting the release notes give for an ebusd of your own: in ebusd
it does not add `08` to the start, it replaces the question to the bus by a scan of `08` alone.
Devices that make themselves known only by answering that question (room units, heating modules
on some installations) would then never be scanned, and lose their definitions. On a simulated bus
of the test installation where nothing else addresses them, `--scanconfig=08` lost the two room
units that make themselves known that way; `--scanconfig` plus this scan kept them.

ebusd stops scanning new devices some minutes after the bus has a signal, and a `scan 08` sent by
hand later returns the identification but loads no file. A boiler switched off at that moment (work
in the boiler room, a power cut) therefore stayed without definitions when it came back, until the
add-on was restarted. From 0.8.1 the add-on asks again every 10 minutes the addresses that have
never answered: those ebusd has seen on the bus, and those of `scan_addresses`. It is one read of
the identification each. When one answers, the log says so (`Address 08: answers now`) and ebusd
reloads its definitions and scans the bus again, as at the start; its circuits are missing for about
a minute meanwhile. At most three such reloads for one address until the next start. With `ebusd_external`
the add-on does none of this.

A second boiler of a cascade at `18`, or a device elsewhere that is not found: add its address,
for example `08,18`. Empty the option to switch the check off.

## Writing, in short

Off by default. The boiler automats are not written, except one setting with an option of its own ([below](#writing-to-a-boiler)). Each write is checked against the range of
the setting, read from the device before, written, and read back; at most `max_writes_per_hour`
per hour. Do not write while the vendor's service tool is connected to the bus. The manual gives
the topics, the payloads and how to restore a value.

### Writing to a boiler

From 0.17.0, one setting: the minimum pump speed (P42) of a gas boiler WTC-A with software 03.15, with `boiler_writes_enabled` in
addition to the two other write switches. Every other boiler and setting stays read only.

**Before you turn this on.** This write is not proven like the others. One owner of a WTC 25-A with this software reports writing P42 this
way and reading it back; the raw answers were not given. Whether the boiler then renews the check byte of its stored settings
was not seen on a real boiler, and the bridge wrote to a simulated boiler only. If the byte is not renewed, the boiler may lock with
fault 51 (settings not valid), at once or at its next start: no heating and no hot water until its settings are entered
again. Do it only when you can stand at the boiler, and note all its settings (P10 to P72) first.

The bridge writes only while the burner is off and the boiler reports no fault, not during a hot-water charge nor beside a system
manager, and checks the stored settings again after two minutes. If they are not right, if the boiler reports a fault meanwhile
or sends no status any more, it writes to no boiler any more and names the value to set: do not
switch the boiler off, set that value at its panel, check that it runs, then confirm in *Settings → Repairs* (with the
integration 2.19.0) or send `{"boiler_unblock": true}` on `weishaupt/bridge/config/set`. The block is kept in the add-on's
data folder: it outlives a restart and a power cut, not the removal of the add-on.

A fault that shows up only after this check, at the next start of the boiler for example, is not seen, and blocks nothing: watch the
boiler through its next start.

## Definitions 3.2

The definitions 3.2 rename two values of the oil boiler WTC-OB: the system pressure of its info
values is the water pressure (`ob/SensorValues` field `waterpressure`), and its minimum
`ob/SystemPressureMin` is `ob/WaterPressureMin`. The bridge publishes the new names and takes the
former ones out of the retained state at start-up; the integration 2.3.0 moves their entities to
the new names, with their entity ids and history. An integration before 2.3.0 shows no value for
those two sensors until it is updated.

Under a system manager with a WTC-OB or a WTC-A, the manager's status (`ka/Status`) is now read
and the boiler's own is left out; the warning that this combination is not established goes.

The add-on 0.4.1 bundles 3.2.3, which changes two things since 3.2.1. On a gas boiler of the WTC-A
series with automat software 03.15 (`ga315`), `SupplyMinTemp` (P30) and `OutsideTempCorrection`
(P20) are now read correctly: up to 3.2.2 their request had one byte too many, and the boiler
answered with a value that was not the parameter's (`-` for P30, −1 for P20). And the file of the
WRSol solar controller (`tem/15..sol.SW2522`) is gone: it held nothing but an identification read
ebusd refused as a duplicate, so after the scan of a WRSol ebusd logs `unable to load scan config
15 … element not found`, as for any device without a file. Nothing else of what the bridge
publishes changes.

The add-on 0.4.2 bundles 3.3.0 and the bridge 0.4.2: a cascade of up to four gas boilers WTC-GB
(boilers C and D at `38` and `78`, `bc3` and `bc4`) and up to eight heating circuits (heating
modules 4 to 8 at `53` to `57`, `em4` to `em8`, their settings read only). They are read and
published as the others; nothing is ever written to a boiler. Everything 3.2.3 published stays
as it was. The integration reads them from 2.3.2.

The add-on 0.4.3 bundles 3.4.0 and the bridge 0.4.3: the WRSol 2.0 solar controller (software
2522) is now read, with a file that loads after a scan (`tem/15..sol.SW2522`, circuit `sol`,
at `15`): buffer top and bottom, collector and its daily maximum, partial and total yield, collector
pump hours, on `weishaupt/sol/state`. Nothing is written to it. The bridge also reads, every hour,
the counters the definitions give no polling class: the boilers' `BurnerServiceHours` appears on
`bc1/state` and `bc2/state`. Everything 3.3.0 published stays as it was. The integration shows the
WRSol from 2.4.0.

The add-on 0.4.4 bundles 3.5.0 and the bridge 0.4.4. The heating modules' `HcMode` is read with
its corrected layout: on `weishaupt/em<n>/state` the requested flow setpoint `supplyhcsettemp`
gains a fraction and the room temperature `roomtemp` becomes whole degrees (`null` when the room
unit has no sensor). The keys are unchanged, so the integration 2.4.0 shows the new values as they
come. Two settings of the automat 03.15 are added, read only: `InstallerParameters2` (P20) and
`InstallerParameters3` (P30) on `weishaupt/ga315/state`; the integration shows them from 2.4.1.
Everything else 3.4.0 published stays as it was.

The add-on 0.4.5 bundles 3.7.0 and the bridge 0.4.5. The WRSol's circuit is `wrsol` (it was `sol`)
and its tank temperatures `StorageTopTemp` / `StorageBottomTemp`: its values move from
`weishaupt/wrsol/state`. Up to the bridge 0.5.2 (add-on 0.7.1) the same state was also published on
`weishaupt/sol/state` under the former names, read only (a deprecated alias), so that the
integration 2.4 kept the WRSol; from the add-on 0.8.0 (bridge 0.6.0) that alias is gone. The integration 2.5.0 reads `wrsol`, follows the renames and keeps
the history of the WRSol's entities. Five settings of the WTC-A automats are added, read only
(`ga12/InstallerParameters2`, `3`; `ga315/InstallerParameters0`, `4`, `5`), and the operating mode
20. Everything else 3.5.0 published stays as it was.

The add-on 0.5.1 bundles 3.8.0 and the bridge 0.4.6 (no change to its code). 3.8.0 is compatible
with 3.7.0: it adds the WRSol's solar pump speed (`CollectorPumpSpeed`, %, on
`weishaupt/wrsol/state`) and the oil automat WTC-OB's own list of warning and fault codes, which
labels its fault history (the gas boilers' list does not apply to it).

The add-on 0.5.2 bundles 3.9.0 and the bridge 0.4.7. 3.9.0 is compatible with 3.8.0, with one
rename: it adds 25 read-only settings the vendor tool reads on its screens (system manager,
heating modules `em2` / `em3`, room units), never written. The room units' holiday years
`HolidayStartYear` and `HolidayEndYear` get the range 0 to 99 (the year on two digits, 0 = no
period): with installer writes on (`installer_writes_enabled`, each command with `confirm`), the bridge now offers the six for writing (before, without a
range, it refused them). And `ka/CalorifierSwitchDiff` stops at 7 K (20 before), the vendor tool's
own range: the bridge refuses 7.5 K and above. The room units' frost protection limit
(`FrostProtectionLimitTemp`) now reads +1.0, the value the units store for "off" (before, ebusd
refused it and the value stayed empty); the descriptor marks it with `off`, and the bridge does not
write it (−20 to 0 °C only). `ErrorId` of the system manager's circuit `em1` and of the room units
(register 2970) is renamed `HistorySelector`: it is the entry of the fault history last shown, not a
fault, and the topics follow the new name. The WRSol 2.0 adds `CollectorPumpAverageSpeed` (%) and
`CollectorPower` (kW) on `weishaupt/wrsol/state`.

The add-ons 0.6.1 to 0.6.3 kept 3.9.0 and bundled the pre-releases 4.0.0-rc.2 to rc.4 for the
option `definitions_preview`. The add-on 0.7.0 bundles the release 4.0.0 and the bridge 0.5.1, and
needs the integration 2.7.0 (2.6.0 refuses 4.x). Beside 3.9.0, 4.0.0 keeps the same 1000 messages
with these changes:

- The installer settings (41 write lines) carry the ebusd level `install`, which the add-on grants
  from 0.6.0: the installer switch (`installer_writes_enabled`) still decides. `ka/DHWSetpoint`
  (risk `regulation`) becomes an installer write.
- 33 settings the panels show on their user level become user writes: the slope, the frost room
  temperature and the summer/winter changeover of the system manager, the modules and the room
  units, the room units' holiday dates (risk `comfort`) and holiday temperature level, and the
  clock (`broadcast/Datetime`).
- The room units `fs1` and `fs2` share one holiday period: it is written on `fs1` only, and `fs2`
  reads it (its six `Holiday…` dates are read only). 340 settings are writable (346 with 3.9.0).
- 326 hypotheses at the level `NOT_YET_CONFIRMED`, read only with `experimental_reads` on. 240 of
  them belong to the remote controls WCM-FB (the 210 slots of their weekly programs, read in the
  installation report only, and 30 of their settings): ebusd loads them only where such a remote
  control answers, never with room units FS 2.0. With room units FS 2.0, two boilers, the system
  manager and two modules, ebusd lists 51.
  The WCM-FB hypotheses are lines of the room-unit files `35.w.fs1` / `75.w.fs2` on the condition
  that the scan answers hardware `0000` (the pre-releases up to rc.3 had files of their own,
  `…HW0000`).
- A read-only file for the gas automat 03.06 of the WTC 15-A (`08.w.ga306.SW0306`): P31, P41,
  P51, P52 and the counters I40 / I41.

An automation that wrote the holiday dates on `<circuit>/installer/set` writes them on
`<circuit>/set` from 0.7.0 (the bridge refuses the installer topic for them). To come back to
3.9.0, restore the backup of 0.6.x the update made (with the integration 2.6.0). Report what differs on
<https://github.com/aghulas/weishaupt-ebus/issues>, with the installation report.

## Stop, update, go back

- Stopping the add-on changes nothing on the heating system. `weishaupt/bridge/state` turns
  `offline`; the other topics keep their last values in the broker.
- An update rebuilds the add-on, definitions included. The store offers only the latest version:
  make a backup of the add-on before an update, and restore it to go back.
- Back to a plain ebusd: stop this add-on, start the eBUSd add-on, and in the integration
  *⋮ → Reconfigure → ebusd (the list, and which one to use)*.

Problems: <https://github.com/aghulas/weishaupt-ebus/issues>, with the payload of
`weishaupt/bridge/info` and the log around the problem (replace the adapter's address).

The add-on 0.8.0 bundles the release 4.1.0 and the bridge 0.6.0; the integration 2.7.0 is still
enough. Nothing 4.0.0 published changes. 4.1.0 adds 47 hypotheses at the level `NOT_YET_CONFIRMED`
(373 in all, read only with `experimental_reads` on) and 54 alternate paths at the ebusd level
`service`: second, proven reads of values other messages already publish (the oil automat's
counter registers, the boilers' burner hours, the system manager's programs read at `15`). The
add-on never grants `service`, so ebusd hides them and the bridge neither reads nor publishes them
(its `bridge/metadata` leaves the metadata's `alternates` out).

The add-on 0.9.0 bundles the release 4.2.0 and the bridge 0.6.1. 42 of the hypotheses of 4.1.0 are
established and published to everyone, read only; 334 remain, read only with `experimental_reads`
on, and the alternate paths are 57. The integration 2.7.0 still works and ignores the new values;
2.8.0 shows them.

The add-on 0.10.0 bundles the release 4.3.0 and the same bridge 0.6.1. 4.3.0 adds
`InstallerParameters6` to `9` of the gas boilers WTC-GB (13 settings, read only) and eight settings
of the automat 03.06 of the WTC 15-A. `InstallerParameters9` (P13, P16 and P17) is in
`weishaupt/bc<n>/state` only on a boiler without a flue gas damper, some seconds after the start:
its absence is not a fault. The integration 2.8 still works and ignores the new values; 2.9.0 shows
them.

The add-on 0.11.0 bundles the release 4.4.0 and the same bridge 0.6.1. 4.4.0 adds
`RoomSensorCorrection` to `weishaupt/fs1/state` (kelvin, read only) and two hypotheses of the solar
controller WRSol 2.40, read only with `experimental_reads` on. The integration 2.9 still works and
ignores the new value; 2.10.0 shows it.

The add-on 0.12.0 bundles the release 4.5.0 and the bridge 0.6.2. 4.5.0 adds heating circuit 4 at the
room-unit address `1c`, read only, on `weishaupt/fs4/…`. A room unit there is read like those of the
other circuits. Where a heating module answers for a circuit without a room unit, it has eleven values
only (setpoints, mode, curve, version, heat demand), and no week programs. `CollectorPower` of a WRSol
2.40 on software 2422 no longer needs `experimental_reads`. The integration 2.10 still works and ignores
the new circuit; 2.11.0 shows it.

The add-on 0.13.0 bundles the release 4.6.0 and the same bridge 0.6.2. 4.6.0 adds settings of
the gas boilers WTC-A and the total counters of its automat 03.06, the manufacturer settings of the WTC-GB and
its burner hours at the last service, and hot-water settings of the heating modules and room units, all read
only. Most of the new hypotheses, read with `experimental_reads` on, are fault counters and user settings of
the boilers. The integration 2.11
still works and ignores the new values; 2.12.0 shows them.

The add-on 0.14.0 bundles the release 4.7.0 and the bridge 0.6.3. 4.7.0 adds larger installations, all read
only: heating circuits 5 to 8, a fifth boiler, and the WTC-A and WTC-OB as boiler 2 to 5 of a cascade. Six reads no
device had confirmed at their address are hypotheses again and need `experimental_reads`: the manufacturer
settings of the boilers 3 and 4, and the hot-water switching difference and the legionella start time of circuit 4. The
integration 2.12 still works and ignores the new devices; 2.13.0 shows them.

The add-on 0.14.1 keeps the definitions 4.7.0 and bundles the bridge 0.6.4, which holds back the first, wrong
values of a device that starts and publishes the state of the heating modules sooner after a restart.

The add-on 0.14.2 bundles the release 4.7.1 and the bridge 0.6.5. A register the system manager, a heating module or
a room unit holds no value for is `null` in `weishaupt/<circuit>/state`, where it read `32768` or `3276.8`; such a
setting is not written (`read_failed`). A WTC-A with the automat 03.15 has its flue gas temperature, its ionisation
signal and its total burner starts, burner hours and operating hours in `weishaupt/ga315/state` without
`experimental_reads`, read only. The fault numbers are published as before; the metadata now has the codes of the WTC-A
and says, for a fault number of the system manager or of a room unit, which list applies to each type of boiler.
`boilers_without_definitions` in `weishaupt/bridge/info` lists the addresses (`08`, `18`, `38`, `78`, `f8`) where a
boiler answers that the definitions do not cover: nothing is read there, and a fault number of the system manager or of
a room unit may come from it. After a start, the list of 0.14.2 may name a covered boiler for a minute or two, when
ebusd has identified it and not yet loaded its file: the bridge corrects it the next time it asks ebusd for its devices,
and only an address that stays has a boiler without definitions. The integration 2.13 still works: it shows the empty
values as unknown, ignores the new ones and goes on giving the fault numbers the meaning they have for a WTC-GB; 2.14.0
shows the new values, reads the numbers in the list of the boiler installed, and shows the number alone beside a boiler
without definitions.
With `ebusd_external`, load 4.7.1 in that ebusd too: 19 settings are read only while the two differ.

The add-on 0.14.3 keeps the definitions 4.7.1 and bundles the bridge 0.6.6: after a start, `boilers_without_definitions`
no longer names a covered boiler, and names one without definitions once ebusd had the time to load a file for it.

The add-on 0.14.4 keeps the definitions 4.7.1 and bundles the bridge 0.6.8: when ebusd restarts, or the bus signal or the
MQTT connection is lost for a moment, the last good weekly programs and fault memories stay published, and what was not read
yet is read as soon as possible, not at the next hourly read.

The add-on 0.15.0 bundles the release 4.8.0 and the bridge 0.6.9. A gas boiler WTC-A with software 02.16 is read, as
`ga216`: its user settings, on `weishaupt/ga216/state`. Like every boiler, it is never written. The user settings of a WTC-A
03.15 or 12.00, and the fan speed and pump signal of a 03.15, no longer need `experimental_reads`. A setting with a range
that holds no value is `null`, and cannot be written; a holiday day or month that is not set is `0`, which cannot be
written. A new fault of a boiler shows at the next hourly read, and after a write that was not confirmed the value of the
device is shown. `_silent` in `weishaupt/<circuit>/state` names what a device sends by itself and has not sent for more than
15 minutes; the values stay as they were. `_phase_fault` gives a fault number that a boiler sends in place of its operating
phase. Update the integration to 2.16.0 too, before or after the add-on. 2.15.0 still works for the other boilers; for a
WTC-A 02.16 it shows no device, and beside another boiler it can give a fault number the wrong meaning.
With `ebusd_external`, load 4.8.0 in that ebusd too: 54 settings are read only while the two differ.

The add-on 0.16.0 bundles the release 4.9.0 and the bridge 0.7.0. 97 more settings of the system manager, the heating
modules and the room units can be written, 184 in all: 56 with `writes_enabled`, 128 with `installer_writes_enabled` too and
`"confirm": true` in each command. Both switches stay off by default. With `writes_enabled` on, ten of the 97 are open after
the update, among them the operating mode of `fs1`, `fs3`, `em2` and `em3`. To change the new settings from Home Assistant,
update the integration to 2.17.0; 2.16.0 shows them and does not offer to change them. Before a change, read the
`description` of the setting in `weishaupt/bridge/metadata` and note its value. Another `HeatingCircuitType` resets the slope and can
change the maximum flow temperature: the bridge reads both again at the first reading pass 10 s or more after the write. After Standby and
back, the years of the holiday dates of a room unit are 0: write them again. A setting that `fs2` shares with `fs1` is
written on `fs1`. The entries of `ka/InputH1Function` have changed: 2 is `BoilerStandby`, 3 `SystemStandby`, 4
`SpecialLevel`, 5 `BoilerLock`; change an automation that compares this text.
With `ebusd_external`, load 4.9.0 in that ebusd too: the 97 settings are read only while it is on 4.8.0. A message that ebusd has with
other fields than the add-on is left out, and named in `mismatched_messages` of `weishaupt/bridge/info`.
The definitions 5.0.0, not released yet, need the add-on 0.16.0 or later and the integration 2.17.0 or later.

The add-on 0.17.0 bundles the release 4.10.0 and the bridge 0.8.0. One setting of one boiler can be written, with an option of its own,
off by default: read [Writing to a boiler](#writing-to-a-boiler) first. Two more installer settings can be written, 186 in all: the
hot-water switching differential (`DHWSwitchDiff`) of the room units `fs1` and `fs3`. If you have the installer writes on already, these
two are open after the update. Six more settings of `fs2` are those of `fs1`, and are read there and written on `fs1`. A gas boiler WTC-A
03.15 gives three more readings without `experimental_reads`: the time left of its burner cycle lock (`AutomatCycleLock`), the command
of its changeover valve (`AutomatChangeoverValve`) and its hot-water demand (`AutomatDemandBits`). To change the new settings from
Home Assistant, update the integration to 2.19.0; 2.17.0 works as before with this add-on. With `ebusd_external`, load 4.10.0 in that
ebusd too.

The add-on 0.17.2 bundles the release 4.10.1 and the bridge 0.8.2. A missing sensor is `null`, no longer a temperature, in four more
readings: `RoomTemp` and `OutsideTemp` of the room units (-100.0 before), `DHWTemp` of an oil boiler (-40.0 before) and the hot-water
temperature in its fault history. With `ebusd_external`, nothing has to be loaded: the files for ebusd are those of 4.10.0.

The add-on 2027.1.0 bundles the release 4.11.0 and the bridge 2027.1.0; it follows 0.17.2, and the add-on and the bridge have the same
number from here on. `OutsideWeightedTemp` of the room units is `null` for -100.0, and a room unit that has no outside temperature when the
bridge starts is held back for up to three minutes. More readings, none of them written: the outside sensor setting of a WTC-GB
(`OutsideSensorConfigured`, P10), the burner hours and starts since a reset of a WTC-A 03.15 (`Counters`), ten values of a WTC-A 02.16. A
solar controller WCM-SOL (software 42.41) has a circuit of its own, `wcmsol`; before, it was taken for a system manager. With
`ebusd_external`, load 4.11.0 in that ebusd too: the new readings are missing until then.
The page *Checks* of the integration 2027.1.0 compares a value with the display of the device: it needs this add-on or a later one.
