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
  nothing is sent. Empty the option to switch it off; add `18` for a second boiler that is not
  found. No effect with `ebusd_external`.
- **Why not `--scanconfig=08`.** That ebusd setting replaces the question ebusd asks the bus at
  start (which participants exist) by a scan of `08` alone. On a simulated bus it lost the room
  units that make themselves known only by answering that question; with this release ebusd still
  starts with `--scanconfig` and keeps them. A `scan 08` sent by hand minutes after the start
  returns the identification but loads no file (ebusd has stopped scanning new devices by then),
  which is why the add-on does it at start.
- Bridge 0.4.1, definitions 3.2.3 and ebusd `v26.1-weishaupt.2` as in 0.4.1.

Earlier versions: the messages of the commits `weishaupt2mqtt add-on …` of this branch.
