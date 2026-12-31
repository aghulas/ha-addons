# Changelog

Changes of the add-on itself. The bridge has its own
[changelog](https://github.com/aghulas/weishaupt2mqtt/blob/main/CHANGELOG.md); the definitions,
their [release notes](https://github.com/aghulas/ebusd-configuration/releases).

## 2027.1.0

The bridge 2027.1.0 and the definitions 4.11.0. A room unit that has no outside temperature for a moment no longer has -100 and wrong
setpoints published as measurements, and a few more values are read.

The number is now the year, the month and a counter, as Home Assistant's, and the same as the bridge's. It follows 0.17.2.

**What you have to do**: nothing, unless an automation of yours compares `OutsideWeightedTemp` with -100: it gets `null` now. If you have a
solar controller WCM-SOL and wrote a setting under `ka`: check it at the controller, that setting is not its own.

- `OutsideWeightedTemp` of the room units: `null` for -100.0, as `OutsideTemp` since 0.17.2.
- A room unit that has no outside temperature when the bridge starts: its live values are held back for up to three minutes, also right after
  a start of the add-on.
- Gas boilers WTC-GB: `OutsideSensorConfigured` (P10). Gas boiler WTC-A 03.15: `Counters`, the burner hours and starts since a reset. Gas
  boiler WTC-A 02.16: ten more readings. Oil boiler WTC-OB: the parameters A17 to A43 have a label that says what they are.
- Solar controller WCM-SOL (software 42.41): a circuit of its own, `wcmsol`, no longer taken for a system manager. Run on a simulated bus only.
- With `experimental_reads` only: `AutomatEventCounters` of a WTC-A 12.00 or 02.16 is now `Counters`.
- No setting is opened or closed, and no option changes.

Also in this version:

- Definitions 4.11.0 in place of 4.10.1, checked by SHA-256 against the release's `sha256sums-4.11.0.txt` (archive `69d358cb…`,
  metadata `1e6900c3…`).
- Bridge 2027.1.0 in place of 0.8.2; its [changelog](https://github.com/aghulas/weishaupt2mqtt/blob/main/CHANGELOG.md) has the details.
- ebusd `v26.1-weishaupt.3` unchanged.

## 0.17.2

The bridge 0.8.2 and the definitions 4.10.1: a missing sensor is published as `null`, no longer as a temperature, and the clock can be set
on an installation without a system manager. Both found by [raedically](https://github.com/raedically).

**What you have to do**: nothing, unless an automation of yours compares one of the values below with -100 or -40: it gets `null` now.
If `clock_sync_enabled` and `writes_enabled` are on and a room unit is your clock master, the bridge now does set the clock: make sure
that the time and time zone of Home Assistant's machine are right.

- `RoomTemp` and `OutsideTemp` of the room units: `null` for -100.0.
- `DHWTemp` of an oil boiler WTC-OB: `null` for -40.0; the hot-water temperature in its fault history: `null` for -60, -50 and -40.
- The clock of an installation without a system manager, where the room unit (WCM-FS) sends the time without a second: the bridge answered
  `clock_unknown` each time (bridge 0.8.1).
- No setting is opened or closed, no topic and no option changes.

Also in this version:

- Definitions 4.10.1 in place of 4.10.0, checked by SHA-256 against the release's `sha256sums-4.10.1.txt` (archive `b654d35f…`,
  metadata `3d604272…`). The files ebusd loads are those of 4.10.0.
- Bridge 0.8.2 in place of 0.8.0; its [changelog](https://github.com/aghulas/weishaupt2mqtt/blob/main/CHANGELOG.md) has the details.
- ebusd `v26.1-weishaupt.3` unchanged.

## 0.17.1

A new icon and banner, with the Weishaupt wordmark, of the same family as the icon of the integration `ha-weishaupt` 2.20.1; until now the
app showed the logo of ebusd. The app stays unofficial: not made or endorsed by Weishaupt. The bridge 0.8.0 and the definitions 4.10.0 do
not change, and nothing has to be done.

## 0.17.0

The bridge 0.8.0 and the definitions 4.10.0. A first setting of a boiler can be written: the minimum pump speed (P42) of a gas
boiler WTC-A with software 03.15. **Off by default**, with the new option `boiler_writes_enabled`.

**What you have to do**: nothing, if you do not write to a boiler. If you want to, **read "Writing to a boiler" in the documentation first**:
this write was not tried on a real boiler with this add-on, and the boiler may lock with fault 51 if it does not renew the check
byte of its stored settings. To write it from Home Assistant, update the integration `ha-weishaupt` to 2.19.0.

- **`installer_writes_enabled` on already**: two more settings are open after the update, the hot-water switching differential of the
  room units `fs1` and `fs3` (`DHWSwitchDiff`). 186 settings in all, and the one of the boiler.
- **`ebusd_external`**: load the definitions 4.10.0 in that ebusd, and start it with `--accesslevel=install;boiler` to write that setting.

**The write to a boiler**

- The bridge writes only while the burner is off and the boiler reports no fault, not during a hot-water charge nor beside a system
  manager. It reads the stored settings and their check byte before, and two minutes after.
- If something does not fit, if the boiler reports a fault meanwhile or sends no status any more, the bridge writes to no boiler any
  more, also after a restart or a power cut, and names the value to set at the panel.
- **Limit**: a fault that shows up only after this check, at the next start of the boiler for example, is not seen. Watch the boiler
  through its next start.
- All other boilers and settings stay read only.

**From the definitions 4.9.1 to 4.9.3**

- Three more readings of a gas boiler WTC-A 03.15 no longer need `experimental_reads`: the time left of the burner cycle lock, the command
  of the changeover valve and the hot-water demand.
- Six more settings of `fs2` are those of `fs1`: `LegionellaStartTime`, `SwitchOnAdvance`, `DHWSetbackTemp`, `DHWMaxTemp`, `ReducedOperation`
  and `DHWSwitchDiff`. They are read there and written on `fs1`.

Also in this version:

- Definitions 4.10.0 in place of 4.9.0, checked by SHA-256 against the release's `sha256sums-4.10.0.txt` (archive `ce898856…`,
  metadata `57f176e7…`). Nothing public is removed or renamed. 1035 hypotheses are behind `experimental_reads` (1050 before).
- Bridge 0.8.0 in place of 0.7.0; its [changelog](https://github.com/aghulas/weishaupt2mqtt/blob/main/CHANGELOG.md) has the details.
- ebusd `v26.1-weishaupt.3` unchanged.

## 0.16.0

The bridge 0.7.0 and the definitions 4.9.0. 97 more settings of the system manager, the heating modules and the room units
can be written, once you have switched writes on: 184 in all.

**What you have to do**: to change the new settings from Home Assistant, update the integration `ha-weishaupt` to 2.17.0,
before or after the add-on. 2.16.0 works as before with this add-on: it shows the 97 settings, and does not offer to change
them. Nothing else, except in these cases:

- **An automation that compares the text of `ka/InputH1Function`** (the input H1 of the system manager): change it. 2 is now
  `BoilerStandby` (it was `SystemStandby`), 3 `SystemStandby` (it was `SpecialLevel`), 4 `SpecialLevel`, 5 `BoilerLock`. These
  are the choices of a WCM-KA 2.0 or 3.0. On a first WCM-KA, `BoilerStandby` is shown for the standby of the system and sets
  it, `SystemStandby` for the special level. The integration 2.16.0 shows `BoilerStandby` and `BoilerLock` as unknown.
- **`ebusd_external`**: load the definitions 4.9.0 in that ebusd too. Until then the 97 settings are read only, and
  `ka/InputH1Function` keeps its former names, two of which mean another choice.
- **`experimental_reads` with a gas boiler WTC-GB**: `AutomatDHWSetpoint` is no longer published. On the boilers 1 to 4 it is
  established, and equals a value of `PowerDemand`, which is read. New: `YieldTotalLow` of a solar controller WRSol.

No option is added or removed. **Writes stay off by default**, and nothing is ever written to a boiler.

**97 more settings can be written**

- **10 with `writes_enabled` alone**: the operating mode of the room units `fs1` and `fs3` and of the heating modules `em2` and
  `em3`, the reduced hot-water setpoint of `fs1` and `fs3`, the room sensor correction and the switch-on advance of `fs1`, the
  solar setpoint reduction of `em2` and `em3`. If you have writes on already, these ten are open after the update.
- **87 installer settings, with their own switch**: they also need `installer_writes_enabled`, and `"confirm": true` in each
  command. Among them the operating mode of the system manager, the type of a heating circuit, the functions of inputs and
  outputs, and the start time of the legionella protection.
- **Read the `description` of a setting before you change it**, and note its value:
  - Another type of heating circuit (`HeatingCircuitType`) resets the slope and can change the maximum flow temperature. Check
    both afterwards.
  - After Standby and back, the years of the holiday dates of a room unit are 0. Note them before, write them again after.
  - `HolidaySummer` on the system manager stops the heating of all circuits.
  - The function of an output must match what is connected to it.
- **Some lists are writable in part.** The other entries, `BoilerStandby` for example, are shown, and refused when asked for.
- **A time of day** is written as `"HH:MM"`, on a quarter of an hour.
- **Eleven more settings of `fs2` are those of `fs1`**, and are written there.

**Corrected**

- **After a write, what it may have changed besides the setting is read again** at the first reading pass 10 s or more after
  it, not up to an hour later: the slope after another circuit type, for example.
- **A heating module that answers at the address of a room unit is no longer written there.** Use the settings of `em2` or
  `em3`. Tested with a simulated one only.
- **A bound set by another setting always counts.** The normal room temperature of `fs2` can no longer go below its setback
  temperature, which `fs1` keeps.
- **After a restart of the broker the bridge always connects again.** Rarely, it stayed away until the next value changed.
- **A device that stopped sending is named in time** in `_silent`, also when ebusd was away meanwhile.

**Ready for the definitions 5.0.0**, which are not released yet and change some names and values: they need this add-on or a
later one, and the integration 2.17.0 or later. With `ebusd_external`, an ebusd on another release than the add-on no longer
gives shifted values: a message with other fields is left out, and named in `mismatched_messages` of `weishaupt/bridge/info`
and in the log.

Also in this version:

- Definitions 4.9.0 in place of 4.8.0, checked by SHA-256 against the release's `sha256sums-4.9.0.txt` (archive `68745f34…`,
  metadata `7f62ca0c…`). Nothing public is removed or renamed, except the entries of `ka/InputH1Function` above. 1050
  hypotheses are behind `experimental_reads` (1054 before).
- Bridge 0.7.0 in place of 0.6.9; its [changelog](https://github.com/aghulas/weishaupt2mqtt/blob/main/CHANGELOG.md) has the
  details.
- ebusd `v26.1-weishaupt.3` unchanged.

## 0.15.0

The bridge 0.6.9 and the definitions 4.8.0. A gas boiler WTC-A with software 02.16 is now read, and what is shown after a
failed read, a failed write or a new fault is corrected.

**What you have to do**: update the integration `ha-weishaupt` to 2.16.0 too, before or after the add-on. Nothing else,
except in these cases:

- **WTC-A with software 02.16**: you need the integration 2.16.0. 2.15.0 shows no device for this boiler, and beside another
  boiler it can give a fault number the wrong meaning.
- **`ebusd_external`**: load the definitions 4.8.0 in that ebusd too. Until then 54 settings are read only (setpoints, flow
  limits, holiday dates, most settings of the system manager).
- **`experimental_reads` on a WTC-A**: `ga315/AutomatLoad` is gone (the load is in `ga315/Status`), and `UserSettings` and
  `AutomatFanSpeed` have fewer fields. What was not confirmed was taken out.

No option is added or removed. Writes stay off by default. No write is added, and nothing is ever written to a boiler.

**New and changed values**

- **WTC-A 02.16**: its user settings, read only, on `weishaupt/ga216/state`.
- **WTC-A 03.15 and 12.00**: `UserSettings`, read only, without `experimental_reads`. On 03.15 the fan speed and the
  signal to the heating pump too.
- **A setting without a value is empty** (`null`), a flow limit of a room unit for example. Before, it was missing or kept its
  last value. Such a setting cannot be written.
- **A holiday day or month that is not set is `0`.** It cannot be written as `0`.

**Corrected**

- **A new fault of a boiler shows at the next hourly read, with its own values.** An old fault could stand first for up to a
  day.
- **After a write that was not confirmed, the value of the device is shown.** The former value could stay for two hours, or a
  day for a weekly program. The bridge reads the device again; it never repeats the write.
- **A write that failed counts** for the hourly limit and for the pause of 10 s per setting, as the device may have taken it.
- **A weekly program written while the bridge reads it is shown as written.** The former week could come back for up to a day.
- **One failed read no longer leaves a setting or a weekly program missing for an hour.** It is tried again soon.
- **A wrong answer of a boiler is asked for again at once.** A fault counter read wrongly no longer shows 0.
- **A program slot starting at 00:00 is read**, and so is a legionella start time of 00:00.
- **A device that no longer sends is named**, in `_silent` of `weishaupt/<circuit>/state`, after 15 minutes. Its last values stay.
- **A fault number that a boiler sends in place of its operating phase** is in `_phase_fault` of `weishaupt/<circuit>/state`.
- **`stored_only`** of the hot-water and circulation programs of a room unit is `true` only beside a system manager.
- **The installation report** reads larger installations in full. The bridge no longer shows itself `offline` during a long one.

Also in this version:

- Definitions 4.8.0 in place of 4.7.1, checked by SHA-256 against the release's `sha256sums-4.8.0.txt` (archive `3c96155e…`,
  metadata `d48fb755…`). Nothing public is removed or renamed. 1054 hypotheses are behind `experimental_reads` (908 before).
- Bridge 0.6.9 in place of 0.6.8; its [changelog](https://github.com/aghulas/weishaupt2mqtt/blob/main/CHANGELOG.md) has the
  details.
- ebusd `v26.1-weishaupt.3` unchanged.

## 0.14.4

- **Bridge 0.6.8** (in place of 0.6.6). A failure of a moment no longer leaves values missing or empty in Home Assistant
  until the next hourly read:
  - **ebusd restarts, or is away for a moment, during a full read** (the first minutes after a start, the hourly read):
    the bridge goes on where it stopped, with the settings, weekly programs and fault memories not read yet. A weekly
    program is no longer published empty or half read, nor a fault memory empty.
  - **The bus has no signal**: what is due is read once the signal is back, and the last good fault memory stays.
  - **One entry of a fault memory is not answered**: the other entries are published, not an empty history.
  - **The MQTT connection is lost, or the broker restarts empty**: the bridge publishes every state, weekly program and
    fault memory it has read again on each new connection.
  - `weishaupt/bridge/state` is `online` again as soon as ebusd answers, and the level `install` is no longer reported
    missing by mistake after a start.
- Definitions 4.7.1 and ebusd `v26.1-weishaupt.3` unchanged; no option added or removed, no write changed.

## 0.14.3

- **Bridge 0.6.6** (in place of 0.6.5). After a start, `boilers_without_definitions` in `weishaupt/bridge/info` no longer
  names a covered boiler while ebusd loads its file. A boiler the definitions do not cover is named a little later:
  about 10 to 25 seconds after ebusd's scan is over, within two minutes while it is running.
- Definitions 4.7.1 and ebusd `v26.1-weishaupt.3` unchanged; no option added or removed, no write changed.

## 0.14.2

- **Definitions 4.7.1** (in place of 4.7.0), checked by SHA-256 against the release's
  `sha256sums-4.7.1.txt` (archive `e4e3d205…`, metadata `f01385e2…`). Nothing public is removed or renamed, and no
  write is added or removed.
  - **A value the device does not have is empty** (`null`) in place of `32768` or `3276.8`, on the system manager, the
    heating modules and the room units. Such a setting is not written: the answer is `read_failed`.
  - **WTC-A 03.15** (`weishaupt/ga315/state`): the flue gas temperature, the ionisation signal and the total burner
    starts, burner hours and operating hours are published without `experimental_reads`, read only; on `ga315_2` to
    `ga315_5`, also the flow, hot-water and outside temperatures of the automat.
  - **Fault codes by boiler**: the metadata has a list for the WTC-A, and says which list a fault number of the system
    manager or of a room unit is read in for each type of boiler. The numbers published are the same.
  - 908 hypotheses are behind `experimental_reads` (938 before). With that option on, `AutomatSupplyTemp`,
    `AutomatDHWTemp` and `AutomatOutsideTemp` are gone from `ga315/state`, and `DHWSetpointEnable` of the room units is
    the raw number, no longer `off` or `on`.
- **Bridge 0.6.5** (in place of 0.6.4): `boilers_without_definitions` in `weishaupt/bridge/info` lists the addresses of
  the boilers the definitions do not cover (another make, another automat software). After a start, it may name a
  covered boiler for a minute or two, until ebusd has loaded its file and the bridge has asked again.
- The integration 2.14.0 shows the new values and the fault codes by boiler; 2.7.0 and later still work, and show the
  empty values as unknown. Add-on and integration can be updated in either order.
- With `ebusd_external`, load the definitions 4.7.1 in that ebusd too: until then 19 settings are read only.
- ebusd `v26.1-weishaupt.3` unchanged; no option added or removed.

## 0.14.1

- **Bridge 0.6.4** (in place of 0.6.3). A boiler that starts no longer shows 100 °C for half a minute, nor a room unit
  a setpoint of 45 °C when it loses its outside temperature for a moment: the last good values stay meanwhile. After
  a restart of the add-on, the state of the heating modules (heating, pump, mixer) is published as soon as it is
  heard, not at the end of the first reading pass several minutes later.
- Definitions 4.7.0 and ebusd `v26.1-weishaupt.3` unchanged; no option added or removed, no write changed.

## 0.14.0

- **Definitions 4.7.0** (in place of 4.6.0), checked by SHA-256 against the release's
  `sha256sums-4.7.0.txt` (archive `0613e86b…`, metadata `aff9e11f…`). New, read only: heating circuits 5
  to 8, a fifth boiler, and the WTC-A (12.00 and 03.15) and the WTC-OB as boiler 2 to 5 of a cascade, each on topics
  of its own (`weishaupt/fs5/…`, `weishaupt/bc5/…`, `weishaupt/ob_2/…`). Now ordinary values, published without
  `experimental_reads`: the mixer opening and closing of the heating modules 2 and 3, the short-cycle lock
  P34 of the boilers 1 and 2, solar recovery and circulation during the legionella protection.
- **Hypotheses again, no longer published without `experimental_reads`**, as no device confirmed them there:
  `ManufacturerSettings1` and `ManufacturerSettings2` of `bc3` and `bc4`, `DHWSwitchDiff` and
  `LegionellaStartTime` of `fs4`. 938 hypotheses are behind that option (388 before), many of them the same
  reads for the new addresses.
- `SummerWinterChangeOverTemp` set to off is published as `-40.0`, its value for off; its range for writing is
  the same. No write is added, removed or changed.
- **Bridge 0.6.3** (in place of 0.6.2): it knows the new circuits, and tells a heating module from a room unit
  at the addresses of circuits 5 to 8 as it does at `1c`.
- The integration 2.13.0 shows the new devices; 2.7.0 and later still work.
- ebusd `v26.1-weishaupt.3` unchanged; no option added or removed.

## 0.13.0

- **Definitions 4.6.0** (in place of 4.5.0), checked by SHA-256 against the release's
  `sha256sums-4.6.0.txt` (archive `e5ed2585…`, metadata `0eb1f0eb…`). New, read only: more settings of the
  gas boilers WTC-A (automats 03.06, 03.15 and 12.00) and the total counters of the 03.06; the
  manufacturer settings of the WTC-GB and its burner hours at the last service; hot-water settings of
  the heating modules and the room units, the legionella start time and the function of the module's
  input H1. 388 hypotheses are behind `experimental_reads` (340 before); 14 former ones are now
  ordinary values, published without that option. The hidden `ManufacturerSettings` of the WTC-GB and `AutomatPumpFlag` of the
  WTC-A are gone. Nothing public is removed or renamed, and no write changes.
- The integration 2.12.0 shows the new values as entities; 2.7.0 and later still work.
- Bridge 0.6.2 and ebusd `v26.1-weishaupt.3` unchanged; no option added or removed.

## 0.12.0

- **Definitions 4.5.0** (in place of 4.4.0), checked by SHA-256 against the release's
  `sha256sums-4.5.0.txt` (archive `ac0f0fa5…`, metadata `78c46e62…`). Heating circuit 4, at the
  room-unit address `1c`, is read and published on `weishaupt/fs4/…`, read only. `CollectorPower`
  of a WRSol 2.40 (software 2422) is published without `experimental_reads`; its hypothesis
  `CollectorPowerRaw` is gone, and 340 remain. Nothing public is removed or renamed, and no write
  changes.
- **Bridge 0.6.2** (in place of 0.6.1): where a heating module answers at `1c`, only the eleven
  messages it has are published, and `bridge/info` names it in `module_circuits`.
- The integration 2.11.0 shows the new circuit; 2.7.0 and later still work.
- ebusd `v26.1-weishaupt.3` unchanged; no option added or removed.

## 0.11.0

- **Definitions 4.4.0** (in place of 4.3.0), checked by SHA-256 against the release's
  `sha256sums-4.4.0.txt` (archive `533c8755…`, metadata `d837a001…`). The correction of the room
  sensor of room unit 1 (`fs1/RoomSensorCorrection`, kelvin) is published, read only: read on a
  remote control WCM-FB; the room units WCM-FS of the test installation answer 0. Two hypotheses of
  the solar controller WRSol 2.40 join those behind `experimental_reads`, now 336. Nothing is
  removed or renamed, and no write changes.
- The integration 2.10.0 shows the new value as an entity; 2.7.0 and later still work.
- Bridge 0.6.1 and ebusd `v26.1-weishaupt.3` unchanged; no option added or removed.

## 0.10.0

- **Definitions 4.3.0** (in place of 4.2.0), checked by SHA-256 against the release's
  `sha256sums-4.3.0.txt` (archive `e034bea6…`, metadata `12b1275c…`). 13 more settings of each gas
  boiler WTC-GB (`InstallerParameters6` to `9`) and eight of the automat 03.06 of the WTC 15-A are
  published, read only. `InstallerParameters9` (P13, P16, P17) appears only on a boiler without a
  flue gas damper, some seconds after the start; its absence is not a fault. The 334 hypotheses
  behind `experimental_reads` are unchanged. Nothing is removed or renamed, and no write changes.
- The integration 2.9.0 shows the new values as entities; 2.7.0 and later still work.
- Bridge 0.6.1 and ebusd `v26.1-weishaupt.3` unchanged; no option added or removed.

## 0.9.0

- **Definitions 4.2.0** (in place of 4.1.0), checked by SHA-256 against the release's
  `sha256sums-4.2.0.txt` (archive `b02a4184…`, metadata `762decb4…`). 42 values seen until now only
  with `experimental_reads` on are published to everyone, read only: outputs MFA 1 and VA and the
  operating mode of the system manager, fault code, optimisation, H1 function and screed drying of
  the room units, settings of the heating modules 2 and 3, flow differential of the boilers. 334
  hypotheses remain behind the option. Nothing is removed or renamed, and no write changes.
- **Bridge 0.6.1**: the pump and the H1 release of the heating modules (`MixerPump`, `H1Status`) and
  the pump and fault status of the oil boiler (`PumpStatus`, `ErrorStatus`), never read until now, are read every
  minute with the live values.
- The integration 2.8.0 shows the new values as entities; 2.7.0 and later still work.
- ebusd `v26.1-weishaupt.3` unchanged; no option added or removed.

## 0.8.1

- **A boiler that was off when the add-on started is found when it comes back.** ebusd scans the
  bus for some minutes only; a boiler switched off at that moment (seen after work in a boiler
  room) had no values until the add-on was restarted. The add-on now asks the addresses that never
  answered again every 10 minutes, one read of the identification each, and has ebusd reload its
  definitions when one answers. The other circuits are missing for about a minute meanwhile. Not
  with `ebusd_external`. See *Finding the boiler* in the documentation.
- Bridge 0.6.0, definitions 4.1.0 and ebusd `v26.1-weishaupt.3` unchanged; no option added or
  removed.

## 0.8.0

0.8.0, not 0.7.2: the bridge 0.6.0 removes the topic `weishaupt/sol/state`.

- **Definitions 4.1.0** (in place of 4.0.0), checked by SHA-256 against the release's
  `sha256sums-4.1.0.txt` (archive `2456e8d3…`, metadata `d1a7a3b7…`). Nothing 4.0.0 published
  changes. 47 more hypotheses (373 in all), seen only with `experimental_reads` on, among them
  three grouped register reads of the oil automat's counters, which the installation report now
  takes. 54 alternate paths at the ebusd level `service`, which the add-on never grants: ebusd
  hides them and the bridge neither reads nor publishes them.
- **Bridge 0.6.0**: `bridge/metadata` leaves out the metadata's `alternates`; a weekly program whose
  slot read fails goes on reading its other slots in the same pass, as up to 0.5.2; the code is
  reorganised with the same topics and payloads.
- **Breaking: no more `weishaupt/sol/state`.** The WRSol's state is on `weishaupt/wrsol/state` only
  (since 0.4.5), where `BufferTopTemp` and `BufferBottomTemp` are `StorageTopTemp` and
  `StorageBottomTemp`; a retained `sol/state` of an earlier run is cleared at start. The
  integration reads `wrsol` from 2.5.0; a dashboard or automation that still reads `sol/state`
  must change.
- The add-on no longer exports `WEISHAUPT_STATE_FILE`, which the bridge no longer reads.
- ebusd `v26.1-weishaupt.3` and the integration 2.7.0 unchanged; no option added or removed.

## 0.7.1

- **Bridge 0.5.2**: a weekly program whose slot read failed (bus busy, `read timeout`) is no longer
  published with that day empty or cut, then published again whole at the next pass; it keeps its
  last complete week until a pass reads all its slots. On a busy bus this made false schedule
  changes on `weishaupt/<circuit>/program/<id>`. Writes were not affected.
- **ebusd `v26.1-weishaupt.3`**: same code as `.2`; `ebusd --version` (and the version the bridge
  reports) now gives the release, `26.1.weishaupt.3`, instead of a build date.
- Definitions 4.0.0 unchanged; no option added.

## 0.7.0

- **Definitions 4.0.0, the release, as the stable set** (in place of 3.9.0), checked by SHA-256
  against the release's `sha256sums-4.0.0.txt` (archive `27aebb95…`, metadata `4b53bfd7…`): the
  installer settings at the ebusd level `install` (which the add-on grants since 0.6.0, the
  installer switch still deciding), the holiday dates and the slope written as user settings
  on `<circuit>/set` (no longer on `installer/set`), `ka/DHWSetpoint` an installer setting, one
  holiday period for room units 1 and 2, 326 hypotheses read only with `experimental_reads`,
  and a read-only file for the gas automat 03.06 of the WTC 15-A. Same content as the
  pre-release 4.0.0-rc.4 of 0.6.3. **Needs the integration ha-weishaupt 2.7.0**: 2.6.0 and
  earlier refuse definitions 4.x; update both together.
- No pre-release bundled: `definitions_preview` has no effect and says so in the log.
- Bridge 0.5.1 and ebusd `v26.1-weishaupt.2` unchanged; no option added.

## 0.6.3

- **Pre-release 4.0.0-rc.4 of the definitions bundled** for the option `definitions_preview`
  instead of 4.0.0-rc.3, checked by SHA-256 against the release's `sha256sums-4.0.0-rc.4.txt`
  (archive `eca5df9e…`, metadata `27357ae2…`). Beside rc.3: the remote controls WCM-FB get their
  hypotheses as conditional lines of the room-unit files `35.w.fs1` / `75.w.fs2`, on the scan's
  hardware `0000`, instead of two files of their own (`…HW0000`), the reads unchanged; P51 of the
  gas automat 03.06 (`ga306`) is read from three bits. With room units FS 2.0 ebusd still lists
  51 hypotheses. The stable set stays 3.9.0.
- Bridge 0.5.1, ebusd `v26.1-weishaupt.2` and the stable definitions 3.9.0 unchanged; no option added.

## 0.6.2

- **Bridge 0.5.1: the experimental reads no longer stop the publishing.** With
  `experimental_reads` on, the bridge 0.5.0 sent a `bridge/metadata` of 3.1 MB on a ten-circuit
  installation; Mosquitto refuses packets over about 2 MB and closed the connection a second after
  each reconnection, so nothing was published until the option was turned off. 0.5.1 cuts
  `bridge/metadata` into an index and parts of 256 KiB at most (`bridge/metadata/<circuit>/<n>`),
  publishes only the hypotheses ebusd lists, and sends no message over 1 900 000 bytes (it logs it
  instead). The Home Assistant integration reads `bridge/metadata` as before. See the bridge's
  changelog for the details.
- **Pre-release 4.0.0-rc.3 of the definitions bundled** for the option `definitions_preview`
  instead of 4.0.0-rc.2, checked by SHA-256 against the release's `sha256sums-4.0.0-rc.3.txt`
  (archive `6f29115f…`, metadata `c95f3a97…`). Beside rc.2 it adds a read-only file for the gas
  automat 03.06 of the WTC 15-A (`08.w.ga306.SW0306`); the stable set stays 3.9.0.
- **Correction of the 0.6.1 notes.** 240 of the 326 hypotheses, not 210, belong to the remote
  controls WCM-FB: the 210 slots of their weekly programs and 30 of their settings (`Fb…`, 15 on
  each of `fs1` and `fs2`). ebusd loads none of them with room units FS 2.0; beside such units it
  lists 51 hypotheses on an installation with two boilers, the system manager and two modules.
- ebusd `v26.1-weishaupt.2` and the stable definitions 3.9.0 unchanged; no option added.

## 0.6.1

- **Pre-release 4.0.0-rc.2 of the definitions bundled** for the option `definitions_preview` (off
  by default), beside the stable 3.9.0, which stays the set run: with the option off, nothing
  changes from 0.6.0. Checked by SHA-256 against the release's `sha256sums-4.0.0-rc.2.txt`
  (archive `1b642f36…`, metadata `76a720e5…`). With the option on, the start of the log reads
  `Definitions: 4.0.0-rc.2, a pre-release …`, and ebusd and the bridge run it: the installer
  settings at the ebusd level `install` (granted since 0.6.0), `ka/DHWSetpoint` an installer write,
  33 settings of the panels' user level user writes (slope, frost room temperature, summer/winter
  changeover, the room units' holiday dates and level, the clock), one holiday period shared by
  `fs1` and `fs2` (written on `fs1`), and 326 hypotheses at the level `NOT_YET_CONFIRMED` for
  `experimental_reads` (210 of them are the weekly program slots of the remote controls WCM-FB:
  ebusd loads them only where such a remote control answers, never with room units FS 2.0, and
  they are read in the installation report only). See the definitions' notice for the tests to run.
- Bridge 0.5.0, ebusd `v26.1-weishaupt.2` and definitions 3.9.0 unchanged; no option added.

## 0.6.0

- **ebusd granted the level `install`.** The bundled ebusd starts with `--accesslevel=install`.
  From definitions 4.0.0 the installer settings (the 41 write lines of the settings the panels
  show on their installer level) carry that ebusd access level, and ebusd neither lists nor
  writes them for a client without it. Granted always, so that the installer switch
  (`installer_writes_enabled`) still decides at run time; nothing else changes. No effect with
  the bundled definitions 3.9.0, which carry no level. The hypotheses of 4.0.0 (level
  `NOT_YET_CONFIRMED`) stay hidden. With `ebusd_external`, start that ebusd with
  `--accesslevel=install` yourself.
- **Experimental reads** (option `experimental_reads`, off by default). From definitions 4.0.0 the
  hypotheses (values whose meaning is taken from the vendor's software and not established) ship on
  the stable release at the ebusd level `NOT_YET_CONFIRMED`. With the option on, the bundled ebusd
  is started with `--accesslevel="install;NOT_YET_CONFIRMED"` (`install` alone otherwise), and the bridge reads them with the settings, publishes them marked experimental
  (`_experimental` in the state, `experimental` in the descriptor and `bridge/metadata`), never
  writes them, and adds a section `hypotheses` to the installation report: per hypothesis the
  request, the raw answer, the decoded value, the device's software version and what to compare on
  the panel, with a link to a new issue on aghulas/weishaupt-ebus whose panel-values field is
  filled in. Nothing is sent: you open the link, write what the panel shows and attach the report.
  No effect with the bundled definitions 3.9.0 (the log says so). Replaces the test channel option
  `definitions_channel` of an unpublished draft: the definitions' test channel ends with 4.0.0.
- **Bridge 0.5.0**: reads the definitions up to, not including, 5.0.0; from 4.0.0 its installer
  level follows the write line's ebusd level (`install`) rather than the risk class, so the slope,
  the frost room temperature and the summer/winter changeover of the modules and room units, which
  the panels show on their user level, become user writes, and the holiday dates too; it says
  (`install_level_missing` in `bridge/info`, the log) when ebusd hides the installer settings'
  write lines. With the bundled definitions 3.9.0 nothing of this changes.
- **Preview of the definitions** (option `definitions_preview`, off by default). The image can bundle,
  beside the stable definitions, a pre-release of the next ones (a GitHub pre-release, `-rc.N`), set at
  build time (`DEFS_PREVIEW_VERSION` and the SHA-256 of its two files): a new pre-release is a rebuild,
  as for the stable set. With the option on, the bundled ebusd loads its CSV files and the bridge its
  metadata; the log, `bridge/info` (`definitions_set`) and the installation report say which set and
  version are loaded. With no pre-release bundled, one not newer than the stable set, or
  `ebusd_external`, the option does nothing and the log says so. Combines with `experimental_reads`.
  This version bundles no pre-release yet.
- The add-on's version is passed to the bridge for the installation report (`BUILD_VERSION`).
- Definitions 3.9.0 unchanged.

## 0.5.2

- **Definitions 3.9.0** (compatible with 3.8.0, one rename), checked by SHA-256 against the
  release's `sha256sums-3.9.0.txt` (archive `0522a297…`, metadata `58a6346a…`; 1000 messages): 25
  read-only settings; the room units' holiday years writable (range 0 to 99), so the Christmas
  holidays can be set through the bridge; the calorifier switching differential of the system
  manager limited to 7 K; the room units' frost protection limit reads +1.0 as "off" (before, ebusd
  refused that reading); `ErrorId` (register 2970, the history selector) renamed `HistorySelector`;
  the WRSol's average pump speed and collector power on `wrsol/state`.
- **Bridge 0.4.7**: ready for 3.9.0; passes the metadata's new field key `off` in the descriptor and
  still refuses to write it. No test channel in this version.

## 0.5.1

- **Definitions 3.8.0** (compatible with 3.7.0), checked by SHA-256 against the release's
  `sha256sums-3.8.0.txt` (archive `23cdc22c…`, metadata `007d2474…`; 973 messages): the WRSol's
  solar pump speed `CollectorPumpSpeed` on `wrsol/state`, and the WTC-OB oil automat's own warning
  and fault list, which labels its fault history. The integration 2.5.0 reads both.
- **Bridge 0.4.6**: the same code as 0.4.5, ready for 3.8.0.

## 0.5.0

- **USB adapters.** The add-on asks for the serial devices (`uart: true`), so a USB adapter
  reaches ebusd. New options `ebus_usb_device` (pick the adapter from the list) and
  `ebus_usb_protocol`: `enhanced` (default; the add-on passes `enh:<path>`) or `standard` (the bare
  path). A `/dev/ttyUSB…` name is replaced by the adapter's `/dev/serial/by-id/` name when it has
  one. `ebus_device` still takes any ebusd device string and wins when both are set, with a
  warning in the log. Not tried with a real USB adapter.
- **USB adapters that appear late after a boot.** The add-on starts after Home Assistant Core
  (`startup: application`, was `services`), and waits up to 60 s for a missing adapter node before
  starting ebusd. Home Assistant refuses to start an add-on whose `ebus_usb_device` is missing; for
  such an adapter, write its path in `ebus_device`, which is not checked (see the documentation,
  "A USB adapter that appears late").
- **No adapter set: the add-on waits instead of stopping.** With both options empty, ebusd is
  started without `--device` and looks for an adapter by mDNS; when it finds none (likely in the
  add-on network, which multicast does not reach) the add-on tries again every minute. Up to 0.4.5
  it stopped with `ERROR: EBUS_DEVICE is required unless EBUSD_EXTERNAL=true`.
- **ebusd and the bridge are watched.** If either exits, the add-on stops the other and exits with
  an error; with **Watchdog** on, the Supervisor starts it again. Up to 0.4.5 a dead ebusd left the
  bridge running, `offline`, until a manual restart. `docker stop` now stops both at once, also
  during the start-up wait.
- **Docker health check.** Once the bridge runs, the bundled ebusd must answer `info` on its
  loopback port within 10 s (every minute; three failures make the add-on unhealthy). Never tied to
  the bus signal; always passes with `ebusd_external`.
- **Option names and descriptions** in English and French (`translations/`).
- The add-on's `run.sh` at the folder's root, a copy of `docker/run.sh` the image never used, is
  gone.
- Unchanged: bridge 0.4.5, definitions 3.7.0, ebusd `v26.1-weishaupt.2`, `scan_addresses`.
  ebusd's command port stays bound to the container's loopback; no port is published.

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
