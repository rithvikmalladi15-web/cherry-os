import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "cherry"))
try:
    import control
    import hubs
except (ImportError, ValueError):  # no GTK on this machine
    control = hubs = None


@unittest.skipIf(hubs is None, "needs GTK")
class HubsTest(unittest.TestCase):
    def test_parsers(self):
        self.assertEqual(hubs.graphics("00:02.0 VGA compatible controller: Acme GPU (rev 01)\n"), "Acme GPU")
        self.assertEqual(hubs.graphics(""), "")
        self.assertEqual(hubs.memory("MemTotal:       8388608 kB\n"), "8 GB")
        self.assertEqual(control.percent("(80,)"), 80)
        self.assertEqual(control.percent("(uint32 55, 'x')"), 55)
        self.assertIsNone(control.percent("(-1,)"))
        self.assertIsNone(control.percent(""))
        self.assertEqual(control.updates("Listing...\n"), "Up to date")
        self.assertEqual(control.updates("a/x 2 [upgradable from: 1]\n"), "1 update ready")


if __name__ == "__main__":
    unittest.main()
