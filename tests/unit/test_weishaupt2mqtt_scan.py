"""Unit tests of the start-up scan of weishaupt2mqtt/docker/run.sh (option scan_addresses).

The functions ebusd_command and scan_missing_addresses run in bash against a fake ebusd command port
that answers `info` and `scan ZZ` as ebusd does.
"""

import os
import re
import shutil
import socket
import subprocess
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


class Options(unittest.TestCase):
    def test_both_run_scripts_are_the_same(self):
        with open(RUN_SH) as a, open(os.path.join(ADDON, "run.sh")) as b:
            self.assertEqual(a.read(), b.read())

    def test_option_default_is_08(self):
        with open(os.path.join(ADDON, "config.yaml")) as f:
            config = f.read()
        self.assertRegex(config, r'(?m)^  scan_addresses: "08"$')
        self.assertRegex(config, r"(?m)^  scan_addresses: str\?$")


if __name__ == "__main__":
    unittest.main()
