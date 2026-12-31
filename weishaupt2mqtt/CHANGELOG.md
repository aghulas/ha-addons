# Changelog

What each version of the app changes for you, in a line or two. More: the [bridge](https://github.com/aghulas/weishaupt2mqtt/blob/main/CHANGELOG.md) and the [definitions](https://github.com/aghulas/weishaupt-ebus/blob/main/CHANGELOG.md).

From 2027.1.0 on, the number is the year, the month and a count, as in Home Assistant. **Do this first** marks what needs you.

- **2027.1.0** (2026-12-31): definitions 4.11.0, with new readings on the WTC-GB, the WTC-A 03.15 and the WTC-A 02.16. The integration can compare a value with the display. A room unit without an outside temperature no longer gives -100 °C. A solar controller WCM-SOL has a circuit of its own. **Do this first**: nothing, unless an automation of yours compares `OutsideWeightedTemp` with -100: it gets `null` now. With a WCM-SOL, check any setting you wrote under `ka`: it is not its own.
- **0.17.2**: a missing sensor no longer shows as a temperature; the clock can be set without a system manager. Bridge 0.8.2, definitions 4.10.1.
- **0.17.1**: a new icon.
- **0.17.0**: the minimum pump speed (P42) of a WTC-A 03.15 can be written, off by default. **Read the warning in the documentation before turning it on**: the boiler could lock. Bridge 0.8.0, definitions 4.10.0.
- **0.16.0**: 97 more settings can be written. Bridge 0.7.0, definitions 4.9.0; the integration needs 2.17.0 to offer them.
- **0.15.0**: the gas boiler WTC-A 02.16 is read. Bridge 0.6.9, definitions 4.8.0.
- **0.9.0 to 0.14.4**: definitions 4.2.0 to 4.7.1, corrections of the bridge.
- **0.8.1**: a boiler that was off at the start is found when it comes back.
- **0.8.0**, **breaking**: the topic `weishaupt/sol/state` is gone, use `weishaupt/wrsol/state`.
- **0.7.0**: definitions 4.0.0. The integration needs 2.7.0.
- **0.6.0**: the bundled ebusd allows installer settings; the switch still decides.
- **0.5.0**: USB adapters.
- **0.4.x**: a boiler that nothing else addresses is found; solar controller WRSol 2.0.

The versions up to 0.17.2 in full: [the changelog of 0.17.2](https://github.com/aghulas/ha-addons/blob/190bfc4/weishaupt2mqtt/CHANGELOG.md).
