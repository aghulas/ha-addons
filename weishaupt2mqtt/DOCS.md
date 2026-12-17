# Weishaupt2MQTT

This add-on reads a Weishaupt WTC / Kromschröder WCM heating system over eBUS and publishes it on
MQTT under `weishaupt/…`. It bundles ebusd (the build `v26.1-weishaupt.2`, not reachable from
outside the add-on), the Weishaupt definitions `weishaupt-3.2.3` and the bridge
[weishaupt2mqtt](https://github.com/aghulas/weishaupt2mqtt), whose README is the full manual:
topics, writing, undoing, limits. This page covers the add-on only.

It creates no Home Assistant entity by itself. Entities come from the integration
[ha-weishaupt](https://github.com/aghulas/ha-weishaupt) in its Weishaupt2MQTT mode, or from MQTT
sensors you declare.

Unofficial. Checked on one installation: two WTC-GB 250 boilers in cascade, a WCM-KA 3.0 system
manager, two WCM-EM heating modules, two WCM-FS room units, a network eBUS adapter, Home Assistant
OS on a 64-bit ARM board with the Mosquitto broker add-on.

## Before you start

- An eBUS adapter reachable **over the network**. The add-on gets no serial device.
- The **Mosquitto broker** add-on and the MQTT integration.
- No other ebusd on the same adapter: stop the eBUSd add-on if it uses it.
- If you want the integration ha-weishaupt: take its version 2.0.0 or later, which is added once
  this add-on runs (*Add integration → Weishaupt → Weishaupt2MQTT (MQTT bridge)*). From 0.2.0 the
  add-on bundles the definitions 3.x, which versions before 2.0.0 do not read; versions before
  1.5.0 cannot create their entry with this add-on alone either. An existing entry is switched
  from its *⋮ → Reconfigure* menu. From 0.4.0 the add-on bundles the definitions 3.2 (3.2.3 from
  0.4.1): update it before the integration 2.3.0, or together (see [Definitions 3.2](#definitions-32)).

## Set up

1. **Configuration** tab: set `ebus_device` to your adapter in ebusd's form, for example
   `ens:<address>:9999` for an enhanced-protocol network adapter. Leave the rest for a first start;
   the broker's address and credentials are found by themselves.
2. Start the add-on. It was built on your machine at install; the first start needs no download.
3. **Log** tab. About half a minute after the start:

   ```text
   Supervisor token detected, checking for MQTT service...
   Waiting for internal ebusd on 127.0.0.1:8888...
   … INFO weishaupt2mqtt.bridge: Connected to ebusd (26.1.p20261120), definitions 3.2.3, circuits=[…], checksum=present
   ```

   `circuits=` lists the device codes found (`bc1`, `bc2`, `ka`, `em1`–`em3`, `fs1`–`fs3`; `ob` in
   place of `bc1` for an oil boiler WTC-OB, read only).
   `circuits=['broadcast']` alone with `checksum=unknown` means no device was found yet. A line
   `ebusd lists [...] but holds no definitions of them yet` names the devices ebusd has heard but
   not identified: they are read as soon as ebusd's scan gets through, and are listed meanwhile on
   `circuits_waiting` of `weishaupt/bridge/info`. Lines
   `[bus error] unable to open …` every few seconds mean ebusd does not reach the adapter.
   `ERROR: EBUS_DEVICE is required unless EBUSD_EXTERNAL=true` means step 1 was skipped.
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
| `ebus_device` | *(empty)* | The adapter, in ebusd's `--device` form. Required. |
| `ebusd_address` | `31` | ebusd's own bus address. Keep `31`. |
| `ebusd_external` | `false` | `true`: use an ebusd outside the add-on (`ebusd_host`, `ebusd_port`) with these definitions loaded, instead of the bundled one. |
| `ebusd_host`, `ebusd_port` | `127.0.0.1`, `8888` | Leave as is with the bundled ebusd. |
| `mqtt_host`, `mqtt_port` | `core-mosquitto`, `1883` | The broker. No TLS. |
| `mqtt_username`, `mqtt_password` | *(empty)* | Empty: taken from the Mosquitto broker add-on. |
| `base_topic` | `weishaupt` | First level of every topic. |
| `writes_enabled` | `false` | Start value of the user-level write switch: room and hot-water setpoints, weekly programs. |
| `installer_writes_enabled` | `false` | Start value of the installer-level write switch (heating curve, limits, holiday dates, cascade…). Acts only with `writes_enabled` on; each command must also carry `"confirm": true`. A change at run time lasts until the next start (below). |
| `allow_stock_ebusd` | `false` | Only with `ebusd_external` and an official ebusd. No effect with the bundled one. |
| `max_writes_per_hour` | `30` | Hourly write budget, 1 to 200. |
| `clock_sync_enabled` | `false` | `true`: every 30 minutes (first time 30 minutes after the start) the bridge sets the date and time of the whole installation from the clock of Home Assistant's machine, at second 00 of a minute. It is a write: it also needs `writes_enabled`, and counts in the hourly budget. Sending was not checked on a bus in 0.1.4: watch the time on a room unit after the first one. Each attempt is on `weishaupt/bridge/journal` (`"kind": "clock"`). **Up to 0.1.3 this option stopped all reading: update before switching it on.** |
| `report_raw_reads` | `false` | `true`: the bundled ebusd starts with `--enablehex`, so that the installation report (asked by the companion's *Prepare an installation report*) can also read, as raw bytes, the requests of its fixed list that no definition covers yet. Reads only; the bridge sends nothing else as `hex`, but any other program on the add-on's loopback could. No effect with `ebusd_external`. Without it the report keeps the reads through definitions and says the others were not possible. |
| `room_unit_modules` | *(empty)* | For the regulation descriptor (`weishaupt/bridge/descriptor`) only: which heating module drives the circuit of each room unit, by circuit, for example `fs2=em2,fs3=em3`. A fact of your installation; empty, each device is described on its own. Changes neither reads nor writes. |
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

## Writing, in short

Off by default. The boiler automats are never written. Each write is checked against the range of
the setting, read from the device before, written, and read back; at most `max_writes_per_hour`
per hour. Do not write while the vendor's service tool is connected to the bus. The manual gives
the topics, the payloads and how to restore a value.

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

## Stop, update, go back

- Stopping the add-on changes nothing on the heating system. `weishaupt/bridge/state` turns
  `offline`; the other topics keep their last values in the broker.
- An update rebuilds the add-on, definitions included. The store offers only the latest version:
  make a backup of the add-on before an update, and restore it to go back.
- Back to a plain ebusd: stop this add-on, start the eBUSd add-on, and in the integration
  *⋮ → Reconfigure → ebusd (the list, and which one to use)*.

Problems: <https://github.com/aghulas/weishaupt-ebus/issues>, with the payload of
`weishaupt/bridge/info` and the log around the problem (replace the adapter's address).
