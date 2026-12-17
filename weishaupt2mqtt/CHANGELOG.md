# Changelog

Changes of the add-on itself. The bridge has its own
[changelog](https://github.com/aghulas/weishaupt2mqtt/blob/main/CHANGELOG.md); the definitions,
their [release notes](https://github.com/aghulas/ebusd-configuration/releases).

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
