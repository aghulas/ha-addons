"""Unit tests of weishaupt2mqtt/docker/run.sh: the start-up scan (option scan_addresses) and the choice of adapter.

The functions ebusd_command and scan_missing_addresses run in bash against a fake ebusd command port
that answers `info` and `scan ZZ` as ebusd does.
"""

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
                else:
                    answer = "ERR: command not found"
                conn.sendall(answer.rstrip("\n").encode() + b"\n\n")

    def close(self):
        self.server.close()


def functions(port):
    with open(RUN_SH) as f:
        source = f.read()
    found = re.findall(r"^(?:ebusd_command|scan_missing_addresses)\(\) \{.*?^\}", source, re.S | re.M)
    if len(found) != 2:
        raise AssertionError("run.sh: ebusd_command or scan_missing_addresses not found")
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


class Options(unittest.TestCase):
    def test_one_run_script(self):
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
