import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), os.pardir, "cherry"))
import adblock  # noqa: E402

LIST = "".join("0.0.0.0 ad%d.example.com\n" % i for i in range(1100))
ORIGINAL = "127.0.0.1 localhost\n192.168.1.5 nas\n"


def offline():
    raise OSError("offline")


class BlockerTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.hosts = os.path.join(self.dir.name, "hosts")
        with open(self.hosts, "w") as handle:
            handle.write(ORIGINAL)

    def tearDown(self):
        self.dir.cleanup()

    def blocker(self, fetch=lambda: LIST):
        return adblock.Blocker(self.hosts, os.path.join(self.dir.name, "state"), fetch)

    def test_parse_rejects_redirects_and_local_names(self):
        text = "1.2.3.4 bank.example\n0.0.0.0 localhost x.local\n0.0.0.0 Ads.Example.com # c\n"
        self.assertEqual(adblock.parse_list(text), ["ads.example.com"])

    def test_on_pause_resume_off(self):
        blocker = self.blocker()
        blocker.on()
        blocker.on()
        text = adblock.read_text(self.hosts)
        self.assertEqual(text.count(adblock.BEGIN), 1)
        self.assertIn(":: ad1.example.com\n", text)
        blocker.pause()
        self.assertEqual((adblock.read_text(self.hosts), blocker.state()), (ORIGINAL, "paused"))
        blocker.resume()
        self.assertEqual(blocker.state(), "on")
        blocker.off()
        self.assertEqual(adblock.read_text(self.hosts), ORIGINAL)
        blocker.resume()
        self.assertEqual(blocker.state(), "off")

    def test_no_list_leaves_hosts_alone(self):
        for fetch in (offline, lambda: "<html>"):
            with self.assertRaises(RuntimeError):
                self.blocker(fetch).on()
            self.assertEqual(adblock.read_text(self.hosts), ORIGINAL)

    def test_cached_list_used_when_offline(self):
        self.blocker().on()
        self.blocker().off()
        self.blocker(offline).on()
        self.assertEqual(self.blocker().state(), "on")

    def test_unfinished_section_is_kept(self):
        text = ORIGINAL + adblock.BEGIN + "\n10.0.0.1 mine\n"
        self.assertEqual(adblock.strip_block(text), text)


if __name__ == "__main__":
    unittest.main()
