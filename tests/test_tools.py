import os
import stat
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cherry"))
import doctor  # noqa: E402
import guard  # noqa: E402


class DoctorTest(unittest.TestCase):
    def test_checks(self):
        self.assertTrue(doctor.disk(50e9, 100e9)[0])
        self.assertFalse(doctor.disk(1e9, 100e9)[0])
        self.assertTrue(doctor.memory("MemTotal: 8000 kB\nMemAvailable: 4000 kB\n")[0])
        self.assertTrue(doctor.firewall("# c\nENABLED=yes\n")[0])
        self.assertFalse(doctor.firewall("ENABLED=no\n")[0])
        self.assertTrue(doctor.services("")[0])
        self.assertEqual(doctor.services("a.service loaded failed\n")[1], "Failed services: a.service")


class GuardTest(unittest.TestCase):
    def test_strips_exec_and_quarantines_without_deleting(self):
        with tempfile.TemporaryDirectory() as d:
            downloads, store = os.path.join(d, "dl"), os.path.join(d, "store")
            os.mkdir(downloads)
            for name in ("run.sh", "bad.bin", "half.part", ".hidden"):
                with open(os.path.join(downloads, name), "w") as f:
                    f.write(name)
                os.chmod(os.path.join(downloads, name), 0o755)
            os.symlink("/bin/sh", os.path.join(downloads, "link"))
            seen = []

            def scan(path):
                seen.append(os.path.basename(path))
                return path.endswith("bad.bin")

            for _ in range(2):
                guard.run(downloads, store, scan, lambda *a: None)
            self.assertEqual(sorted(seen), ["bad.bin", "run.sh"])
            mode = lambda p: stat.S_IMODE(os.lstat(p).st_mode)
            self.assertEqual(mode(os.path.join(downloads, "run.sh")), 0o644)
            self.assertEqual(mode(os.path.join(downloads, "half.part")), 0o755)
            self.assertEqual(os.listdir(os.path.join(store, "quarantine")), ["bad.bin"])
            self.assertFalse(os.path.exists(os.path.join(downloads, "bad.bin")))


if __name__ == "__main__":
    unittest.main()
