"""Unit tests of weishaupt2mqtt/docker/run.sh: the start-up scan (option scan_addresses), the later scan of the
addresses that did not answer, and the choice of adapter.

The functions ebusd_command and scan_missing_addresses run in bash against a fake ebusd command port
that answers `info` and `scan ZZ` as ebusd does.
"""

import json
import os
import re
import shutil
import socket
import subprocess
import tempfile
import threading
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ADDON = os.path.join(HERE, "..", "..", "weishaupt2mqtt")
RUN_SH = os.path.join(ADDON, "docker", "run.sh")
BASH = shutil.which("bash")

INFO_HEAD = "version: ebusd 26.1\nsignal: acquired\naddress 31: master #8, ebusd\naddress f1: master #10\n"
LOADED_08 = ('address 08: slave #11, scanned "MF=Kromschroeder;ID=W#   ;SW=0520;HW=5103", '
             'loaded "kromschroeder/08.w.ob.HW5103.csv"\n')
SCAN_08 = "08;Kromschroeder;W#   ;0520;5103"


class FakeEbusd:
    """ebusd's command port: one command per line, each answer closed by an empty line."""

    def __init__(self, info, scan_answers):
        self.info = info
        self.scan_answers = list(scan_answers)  # answers to successive `scan` commands
        self.commands = []
        self.server = socket.socket()
        self.server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server.bind(("127.0.0.1", 0))
        self.server.listen()
        self.port = self.server.getsockname()[1]
        self.thread = threading.Thread(target=self.serve, daemon=True)
        self.thread.start()

    def serve(self):
        while True:
            try:
                conn, _ = self.server.accept()
            except OSError:
                return
            with conn:
                data = b""
                while not data.endswith(b"\n"):
                    chunk = conn.recv(1024)
                    if not chunk:
                        break
                    data += chunk
                command = data.decode().strip()
                self.commands.append(command)
                if command == "info":
                    answer = self.info
                elif command.startswith("scan "):
                    answer = self.scan_answers.pop(0) if self.scan_answers else "ERR: no answer"
                elif command == "reload":
                    answer = "done"
                else:
                    answer = "ERR: command not found"
                conn.sendall(answer.rstrip("\n").encode() + b"\n\n")

    def close(self):
        self.server.close()


def functions(port, names=("ebusd_command", "scan_missing_addresses")):
    with open(RUN_SH) as f:
        source = f.read()
    found = re.findall(r"^(?:" + "|".join(names) + r")\(\) \{.*?^\}", source, re.S | re.M)
    if len(found) != len(names):
        raise AssertionError(f"run.sh: not all of {names} found")
    return "\n".join(found).replace("127.0.0.1/8888", f"127.0.0.1/{port}")


@unittest.skipUnless(BASH, "bash not found")
class StartupScan(unittest.TestCase):
    def run_step(self, scan_addresses, info, scan_answers):
        fake = FakeEbusd(info, scan_answers)
        self.addCleanup(fake.close)
        script = "set -euo pipefail\nsleep() { :; }\n" + functions(fake.port) + "\nscan_missing_addresses\n"
        env = dict(os.environ, SCAN_ADDRESSES=scan_addresses)
        p = subprocess.run([BASH, "-c", script], env=env, capture_output=True, text=True, timeout=60)
        return p, fake.commands

    def test_loaded_address_is_not_scanned(self):
        p, commands = self.run_step("08", INFO_HEAD + LOADED_08, [])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(commands, ["info"])
        self.assertIn("Address 08: definitions loaded, no scan needed.", p.stdout)

    def test_missing_address_is_scanned_once(self):
        p, commands = self.run_step("08", INFO_HEAD, [SCAN_08])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(commands, ["info", "scan 08"])
        self.assertIn(f"Address 08: no definitions loaded yet, scanned: {SCAN_08}", p.stdout)

    def test_no_signal_is_retried(self):
        p, commands = self.run_step("08", INFO_HEAD, ["ERR: no signal", "ERR: no signal", SCAN_08])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(commands.count("scan 08"), 3)
        self.assertIn("scanned: " + SCAN_08, p.stdout)

    def test_no_answer_stops_at_once(self):
        p, commands = self.run_step("08", INFO_HEAD, ["ERR: no answer"])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(commands, ["info", "scan 08"])
        self.assertIn("Address 08: no answer to the scan (ERR: no answer), nothing loaded there.", p.stdout)

    def test_several_addresses_and_bad_ones(self):
        p, commands = self.run_step("08, 0x,1F 18", INFO_HEAD + LOADED_08, [SCAN_08.replace("08", "1f", 1), "ERR: no answer"])
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual([c for c in commands if c.startswith("scan")], ["scan 1f", "scan 18"])
        self.assertIn("'0x' is not a two-digit hex address, skipped", p.stderr)

    def test_ebusd_unreachable_does_not_stop_the_start(self):
        fake = FakeEbusd("", [])
        port = fake.port
        fake.close()
        script = "set -euo pipefail\nsleep() { :; }\n" + functions(port) + "\nscan_missing_addresses\necho done\n"
        p = subprocess.run([BASH, "-c", script], env=dict(os.environ, SCAN_ADDRESSES="08"),
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("ebusd did not reply", p.stdout)
        self.assertTrue(p.stdout.rstrip().endswith("done"))


DEVICE_FUNCTIONS = ("serial_device_path", "wait_for_serial_device", "stable_serial_path", "ebusd_device_argument")


def device_functions():
    with open(RUN_SH) as f:
        source = f.read()
    found = []
    for name in DEVICE_FUNCTIONS:
        match = re.findall(rf"^{name}\(\) \{{.*?^\}}", source, re.S | re.M)
        if len(match) != 1:
            raise AssertionError(f"run.sh: {name} not found")
        found.append(match[0])
    return "\n".join(found)


# What `info` says of the devices of a cascade whose boilers were off when ebusd scanned the bus.
CASCADE = INFO_HEAD + (
    "address 03: master #11\n"
    "address 08: slave #11, scanning\n"
    'address 15: slave #2, scanned "MF=Kromschroeder;ID=W    ;SW=6618;HW=-", loaded "kromschroeder/15.w.ka.csv"\n'
    "address 18: slave #12\n"
    "address 36: slave #8, ebusd\n"
    'address f6: slave #10, scanned "MF=Kromschroeder;ID=W    ;SW=6618;HW=-"\n')
BASH_4 = BASH and subprocess.run([BASH, "-c", "declare -A x"], capture_output=True).returncode == 0


@unittest.skipUnless(BASH_4, "bash 4 not found")
class LaterScan(unittest.TestCase):
    NAMES = ("ebusd_command", "scan_missing_addresses", "silent_addresses", "rescan_silent_addresses")

    def rescan(self, info, scan_answers, scan_addresses="08", times=1):
        fake = FakeEbusd(info, scan_answers)
        self.addCleanup(fake.close)
        script = ("set -euo pipefail\nsleep() { :; }\nRESCAN_RELOADS=3\ndeclare -A RELOADS=()\n"
                  + functions(fake.port, self.NAMES) + "\nrescan_silent_addresses" * times + "\necho done\n")
        p = subprocess.run([BASH, "-c", script], env=dict(os.environ, SCAN_ADDRESSES=scan_addresses),
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertTrue(p.stdout.endswith("done\n"), p.stdout)
        return p.stdout, fake.commands

    def test_only_silent_addresses_are_asked_and_no_answer_changes_nothing(self):
        # not 15 (loaded), 36 (ebusd itself) nor f6 (answered, no definitions for it)
        out, commands = self.rescan(CASCADE, ["ERR: read timeout", "ERR: read timeout"])
        self.assertEqual(commands, ["info", "scan 08", "scan 18"])
        self.assertEqual(out, "done\n")

    def test_a_boiler_that_answers_again_has_the_definitions_reloaded_once(self):
        out, commands = self.rescan(CASCADE, [SCAN_08, SCAN_08.replace("08", "18", 1), SCAN_08])
        self.assertEqual(commands, ["info", "scan 08", "scan 18", "reload", "info", "scan 08"])
        self.assertIn(f"Address 08: answers now ({SCAN_08})", out)
        self.assertIn("Reloading the definitions for 08 18:", out)

    def test_an_address_of_the_option_is_asked_even_when_never_seen(self):
        _, commands = self.rescan(INFO_HEAD, ["ERR: read timeout"])
        self.assertEqual(commands, ["info", "scan 08"])

    def test_nothing_is_sent_when_every_device_is_known(self):
        _, commands = self.rescan(INFO_HEAD + LOADED_08, [])
        self.assertEqual(commands, ["info"])
        _, commands = self.rescan(INFO_HEAD, [], scan_addresses="")
        self.assertEqual(commands, ["info"])

    def test_reloads_for_one_address_are_limited(self):
        _, commands = self.rescan(INFO_HEAD, [SCAN_08] * 20, times=5)
        self.assertEqual(commands.count("reload"), 3)

    def test_ebusd_unreachable(self):
        fake = FakeEbusd("", [])
        fake.close()
        script = ("set -euo pipefail\nRESCAN_RELOADS=3\ndeclare -A RELOADS=()\n" + functions(fake.port, self.NAMES)
                  + "\nrescan_silent_addresses\necho done\n")
        p = subprocess.run([BASH, "-c", script], env=dict(os.environ, SCAN_ADDRESSES="08"),
                           capture_output=True, text=True, timeout=60)
        self.assertEqual((p.returncode, p.stdout), (0, "done\n"), p.stderr)


@unittest.skipUnless(BASH, "bash not found")
class DeviceChoice(unittest.TestCase):
    def setUp(self):
        self.dev = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.dev)
        self.by_id = os.path.join(self.dev, "serial", "by-id")

    def run_bash(self, body, **env):
        script = "set -euo pipefail\n" + device_functions() + "\n" + body + "\n"
        full_env = dict(os.environ, EBUS_DEVICE="", EBUS_USB_DEVICE="", EBUS_USB_PROTOCOL="enhanced",
                        SERIAL_BY_ID=self.by_id, USB_WAIT_SECONDS="2")
        full_env.update(env)
        p = subprocess.run([BASH, "-c", script], env=full_env, capture_output=True, text=True, timeout=20)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout, p.stderr

    def choose(self, **env):
        return self.run_bash("ebusd_device_argument", **env)

    def tty(self, name="ttyUSB0"):
        path = os.path.join(self.dev, name)
        open(path, "w").close()
        return path

    def test_network_only(self):
        out, err = self.choose(EBUS_DEVICE="ens:192.0.2.1:9999")
        self.assertEqual(out, "--device=ens:192.0.2.1:9999\n")
        self.assertEqual(err, "")

    def test_usb_enhanced_by_default(self):
        tty = self.tty()
        out, err = self.choose(EBUS_USB_DEVICE=tty)
        self.assertEqual(out, f"--device=enh:{tty}\n")
        self.assertIn("enhanced protocol", err)

    def test_usb_standard(self):
        tty = self.tty()
        out, _ = self.choose(EBUS_USB_DEVICE=tty, EBUS_USB_PROTOCOL="standard")
        self.assertEqual(out, f"--device={tty}\n")

    def test_usb_by_id_name_preferred(self):
        tty = self.tty()
        os.makedirs(self.by_id)
        link = os.path.join(self.by_id, "usb-eBUS_Adapter-if00-port0")
        os.symlink(tty, link)
        os.symlink(self.tty("ttyACM0"), os.path.join(self.by_id, "usb-other-if00"))
        out, err = self.choose(EBUS_USB_DEVICE=tty)
        self.assertEqual(out, f"--device=enh:{link}\n")
        self.assertIn("using that stable name", err)

    def test_usb_by_id_kept(self):
        tty = self.tty()
        os.makedirs(self.by_id)
        link = os.path.join(self.by_id, "usb-eBUS_Adapter-if00-port0")
        os.symlink(tty, link)
        out, err = self.choose(EBUS_USB_DEVICE=link, EBUS_USB_PROTOCOL="standard")
        self.assertEqual(out, f"--device={link}\n")
        self.assertNotIn("stable name", err)

    def test_both_set_the_device_string_wins(self):
        out, err = self.choose(EBUS_DEVICE="enh:/dev/ttyUSB0", EBUS_USB_DEVICE="/dev/ttyACM0")
        self.assertEqual(out, "--device=enh:/dev/ttyUSB0\n")
        self.assertIn("both set; using ebus_device", err)

    def test_none_passes_no_device(self):
        out, err = self.choose()
        self.assertEqual(out, "")
        self.assertIn("mDNS", err)

    def test_serial_path_of_each_form(self):
        cases = [
            (dict(EBUS_DEVICE="enh:/dev/serial/by-id/x"), "/dev/serial/by-id/x\n"),
            (dict(EBUS_DEVICE="ens:/dev/ttyUSB0"), "/dev/ttyUSB0\n"),
            (dict(EBUS_DEVICE="/dev/ttyUSB1"), "/dev/ttyUSB1\n"),
            (dict(EBUS_DEVICE="ens:192.0.2.1:9999"), ""),
            (dict(EBUS_DEVICE="tcp:192.0.2.1:3333", EBUS_USB_DEVICE="/dev/ttyUSB0"), ""),
            (dict(EBUS_USB_DEVICE="/dev/ttyACM0"), "/dev/ttyACM0\n"),
            ({}, ""),
        ]
        for env, expected in cases:
            with self.subTest(env=env):
                out, _ = self.run_bash("serial_device_path", **env)
                self.assertEqual(out, expected)

    def test_wait_for_a_late_device(self):
        tty = os.path.join(self.dev, "ttyUSB0")
        out, err = self.run_bash(f"(sleep 1; : > '{tty}') &\nwait_for_serial_device '{tty}'", USB_WAIT_SECONDS="10")
        self.assertIn("Waiting for the USB adapter", out)
        self.assertRegex(out, r"present after [0-9]+ s")
        self.assertEqual(err, "")

    def test_wait_gives_up_without_stopping(self):
        tty = os.path.join(self.dev, "ttyUSB9")
        out, err = self.run_bash(f"wait_for_serial_device '{tty}'\necho started", USB_WAIT_SECONDS="1")
        self.assertIn("still missing after 1 s", err)
        self.assertTrue(out.rstrip().endswith("started"))

    def test_present_device_no_wait(self):
        tty = self.tty()
        out, err = self.run_bash(f"wait_for_serial_device '{tty}'")
        self.assertEqual((out, err), ("", ""))


def level_functions():
    with open(RUN_SH) as f:
        source = f.read()
    found = []
    for name in ("ebusd_access_level", "experimental_reads_note"):
        match = re.findall(rf"^{name}\(\) \{{.*?^\}}", source, re.S | re.M)
        if len(match) != 1:
            raise AssertionError(f"run.sh: {name} not found")
        found.append(match[0])
    return "\n".join(found)


@unittest.skipUnless(BASH, "bash not found")
class AccessLevels(unittest.TestCase):
    """The levels the bundled ebusd is granted (definitions 4.0.0): `install` always, `NOT_YET_CONFIRMED` with the
    option experimental_reads; and what the start says of that option."""

    def run_bash(self, body, **env):
        script = "set -euo pipefail\n" + level_functions() + "\n" + body + "\n"
        full_env = dict(os.environ, EXPERIMENTAL_READS="false", BOILER_WRITES_ENABLED="false",
                        EBUSD_EXTERNAL="false", METADATA_FILE="/nonexistent")
        full_env.update(env)
        p = subprocess.run([BASH, "-c", script], env=full_env, capture_output=True, text=True, timeout=20)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout

    def metadata(self, hypotheses):
        path = os.path.join(tempfile.mkdtemp(), "metadata.json")
        self.addCleanup(shutil.rmtree, os.path.dirname(path))
        messages = {f"ka/H{n}": {"status": "hypothesis"} for n in range(hypotheses)}
        messages["ka/SupplyMaxTemp"] = {"write": {"level": "install"}}
        with open(path, "w") as f:
            f.write(json.dumps({"messages": messages}))
        return path

    def test_install_always(self):
        self.assertEqual(self.run_bash("ebusd_access_level"), "install\n")
        self.assertEqual(self.run_bash("ebusd_access_level", EXPERIMENTAL_READS="true"), "install;NOT_YET_CONFIRMED\n")
        self.assertEqual(self.run_bash("ebusd_access_level", BOILER_WRITES_ENABLED="true"), "install;boiler\n")
        self.assertEqual(self.run_bash("experimental_reads_note"), "")

    def test_note_with_and_without_hypotheses(self):
        out = self.run_bash("experimental_reads_note", EXPERIMENTAL_READS="true", METADATA_FILE=self.metadata(41))
        self.assertIn("41 hypotheses", out)
        out = self.run_bash("experimental_reads_note", EXPERIMENTAL_READS="true", METADATA_FILE=self.metadata(0))
        self.assertIn("no hypothesis", out)
        out = self.run_bash("experimental_reads_note", EXPERIMENTAL_READS="true", EBUSD_EXTERNAL="true",
                            METADATA_FILE=self.metadata(41))
        self.assertIn("external ebusd", out)

    def test_option_off_by_default(self):
        with open(os.path.join(ADDON, "config.yaml")) as f:
            config = f.read()
        self.assertRegex(config, r"(?m)^  experimental_reads: false$")
        self.assertRegex(config, r"(?m)^  experimental_reads: bool$")
        self.assertNotIn("definitions_channel", config)


class Options(unittest.TestCase):
    def test_one_run_script(self):
        # From 0.5.3 the bundled ebusd is granted the level of the installer settings (definitions 4.0.0); from
        # 0.6.0 the level comes from ebusd_access_level (see AccessLevels).
        with open(RUN_SH, encoding="utf-8") as f:
            self.assertIn('--accesslevel="$(ebusd_access_level)" \\\n', f.read())
        # The image runs docker/run.sh; a second copy at the add-on's root drifted from it before 0.5.0.
        self.assertFalse(os.path.exists(os.path.join(ADDON, "run.sh")))
        with open(os.path.join(ADDON, "Dockerfile")) as f:
            dockerfile = f.read()
        self.assertIn("COPY docker/run.sh /run.sh", dockerfile)
        self.assertRegex(dockerfile, r"(?m)^HEALTHCHECK .*/healthcheck\.sh")

    def test_usb_adapter_option(self):
        with open(os.path.join(ADDON, "config.yaml")) as f:
            config = f.read()
        self.assertRegex(config, r"(?m)^uart: true$")
        self.assertRegex(config, r"(?m)^  ebus_usb_device: device\(subsystem=tty\)\?$")
        self.assertRegex(config, r"(?m)^  ebus_device: str\?$")
        self.assertRegex(config, r'(?m)^  ebus_usb_protocol: "list\(enhanced\|standard\)"$')
        self.assertRegex(config, r"(?m)^  ebus_usb_protocol: enhanced$")

    def test_starts_after_core(self):
        # Supervisor refuses to start an add-on whose device option names a missing node; the application stage
        # (after Home Assistant Core) leaves a USB adapter more time to appear at boot.
        with open(os.path.join(ADDON, "config.yaml")) as f:
            config = f.read()
        self.assertRegex(config, r"(?m)^startup: application$")

    def test_no_port_or_terminal_is_opened(self):
        with open(os.path.join(ADDON, "config.yaml")) as f:
            config = f.read()
        for key in ("ports", "host_network", "ingress", "ingress_port"):
            self.assertNotRegex(config, rf"(?m)^{key}:")
        with open(RUN_SH) as f:
            run = f.read()
        self.assertIn("--localhost", run)
        self.assertNotIn("--mqtt", run)
        self.assertNotIn("ttyd", run)

    def test_option_default_is_08(self):
        with open(os.path.join(ADDON, "config.yaml")) as f:
            config = f.read()
        self.assertRegex(config, r'(?m)^  scan_addresses: "08"$')
        self.assertRegex(config, r"(?m)^  scan_addresses: str\?$")


if __name__ == "__main__":
    unittest.main()


def definitions_functions():
    with open(RUN_SH) as f:
        source = f.read()
    found = []
    for name in ("preview_is_newer", "choose_definitions"):
        match = re.findall(rf"^{name}\(\) \{{.*?^\}}", source, re.S | re.M)
        if len(match) != 1:
            raise AssertionError(f"run.sh: {name} not found")
        found.append(match[0])
    return "\n".join(found)


@unittest.skipUnless(BASH and shutil.which("jq") and shutil.which("python3"), "bash, jq or python3 not found")
class DefinitionsPreview(unittest.TestCase):
    """The option definitions_preview: the bundled pre-release of the definitions (a GitHub pre-release, -rc.N)
    instead of the stable set, for ebusd and the bridge, only when one newer than the stable set is bundled."""

    def setUp(self):
        self.root = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.root)

    def metadata(self, path, version):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(json.dumps({"definitions": {"version": version}, "messages": {}}))
        return path

    def run_bash(self, stable="3.9.0", preview=None, **env):
        stable_file = self.metadata(os.path.join(self.root, "metadata.json"), stable)
        preview_dir = os.path.join(self.root, "preview")
        if preview:
            self.metadata(os.path.join(preview_dir, "metadata.json"), preview)
            os.makedirs(os.path.join(preview_dir, "config"), exist_ok=True)
        script = ("set -euo pipefail\n" + definitions_functions() + "\nchoose_definitions\n"
                  'echo "=${EBUSD_CONFIG_PATH}|${METADATA_FILE}|${DEFINITIONS_SET}"\n')
        full_env = dict(os.environ, DEFINITIONS_PREVIEW="false", EBUSD_EXTERNAL="false", METADATA_FILE=stable_file,
                        EBUSD_CONFIG_PATH="/etc/weishaupt/config", DEFINITIONS_SET="stable", PREVIEW_DIR=preview_dir)
        full_env.update(env)
        p = subprocess.run([BASH, "-c", script], env=full_env, capture_output=True, text=True, timeout=20)
        self.assertEqual(p.returncode, 0, p.stderr)
        log, chosen = p.stdout.rsplit("=", 1)
        return log, tuple(chosen.strip().split("|"))

    def test_off_runs_the_stable_set(self):
        log, chosen = self.run_bash(preview="4.0.0-rc.1")
        self.assertEqual(log.strip(), "Definitions: 3.9.0 (stable).")
        self.assertEqual(chosen, ("/etc/weishaupt/config", os.path.join(self.root, "metadata.json"), "stable"))

    def test_on_runs_the_newer_pre_release(self):
        log, chosen = self.run_bash(preview="4.0.0-rc.1", DEFINITIONS_PREVIEW="true")
        self.assertIn("Definitions: 4.0.0-rc.1, a pre-release", log)
        preview = os.path.join(self.root, "preview")
        self.assertEqual(chosen, (os.path.join(preview, "config"), os.path.join(preview, "metadata.json"), "preview"))

    def test_on_without_a_newer_pre_release_does_nothing(self):
        for stable, preview, said in (("3.9.0", None, "bundles no pre-release"),
                                      ("4.0.0", "4.0.0-rc.2", "not newer than the stable 4.0.0"),
                                      ("4.0.1", "4.0.0-rc.9", "not newer")):
            log, chosen = self.run_bash(stable=stable, preview=preview, DEFINITIONS_PREVIEW="true")
            self.assertIn(said, log)
            self.assertIn(f"Definitions: {stable} (stable).", log)
            self.assertEqual(chosen[2], "stable")

    def test_on_with_an_external_ebusd_does_nothing(self):
        log, chosen = self.run_bash(preview="4.0.0-rc.1", DEFINITIONS_PREVIEW="true", EBUSD_EXTERNAL="true")
        self.assertIn("no effect with ebusd_external", log)
        self.assertEqual(chosen[2], "stable")

    def test_versions_ordered(self):
        script = "set -euo pipefail\n" + definitions_functions() + "\n"
        for stable, preview, newer in (("3.9.0", "4.0.0-rc.1", True), ("4.0.0-rc.1", "4.0.0-rc.2", True),
                                       ("4.0.0-rc.2", "4.0.0", True), ("4.0.0", "4.0.0-rc.1", False),
                                       ("4.0.0", "4.0.0", False), ("?", "4.0.0-rc.1", False)):
            p = subprocess.run([BASH, "-c", script + f"preview_is_newer '{stable}' '{preview}'"],
                               capture_output=True, text=True, timeout=20)
            self.assertEqual(p.returncode == 0, newer, (stable, preview, p.stderr))

    def test_option_off_by_default_and_translated(self):
        with open(os.path.join(ADDON, "config.yaml")) as f:
            config = f.read()
        self.assertRegex(config, r"(?m)^  definitions_preview: false$")
        self.assertRegex(config, r"(?m)^  definitions_preview: bool$")
        for language in ("en", "fr"):
            with open(os.path.join(ADDON, "translations", f"{language}.yaml")) as f:
                self.assertIn("  definitions_preview:\n    name: ", f.read())
