import sys
import tempfile
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cherry"))

import alias  # noqa: E402
import cleanup  # noqa: E402
import netlimit  # noqa: E402
import scale  # noqa: E402
import sounds  # noqa: E402
import tile  # noqa: E402


class More(unittest.TestCase):
    def test_scale_reads_output_and_timing(self):
        self.assertEqual(scale.connected("Screen 0: x\nVirtual-1 connected primary\n"), "Virtual-1")
        self.assertIsNone(scale.connected("Virtual-1 disconnected\n"))
        self.assertEqual(scale.modeline('# x\nModeline "a" 1.5 2 3\n'), ["1.5", "2", "3"])

    def test_tiles_stay_on_screen(self):
        for count in range(1, 5):
            found = tile.layout(count, 0, 0, 1280, 760)
            self.assertEqual(len(found), count)
            for x, y, w, h in found:
                self.assertTrue(x >= 0 and y >= 0 and x + w <= 1280 and y + h <= 760)

    def test_limit_commands(self):
        self.assertEqual(netlimit.interface("default via 10.0.0.1 dev eth0"), "eth0")
        self.assertEqual(len(netlimit.commands("eth0", 0, 0)), 2)
        self.assertEqual(len(netlimit.commands("eth0", 5, 5)), 5)

    def test_cleanup_keeps_folder_and_link_targets(self):
        with tempfile.TemporaryDirectory() as root:
            keep, cache = Path(root, "keep"), Path(root, "cache")
            keep.mkdir()
            cache.mkdir()
            (keep / "file").write_text("x")
            (cache / "old").write_text("abc")
            (cache / "link").symlink_to(keep)
            cleanup.clear(cache)
            self.assertEqual(list(cache.iterdir()), [])
            self.assertTrue((keep / "file").exists())

    def test_alias(self):
        self.assertRegex(alias.make("me+x@example.com", "My Shop!"),
                         r"^me\+myshop-[0-9a-f]{4}@example\.com$")
        with self.assertRaises(ValueError):
            alias.make("nope", "a")

    def test_sounds_are_written(self):
        with tempfile.TemporaryDirectory() as folder:
            sounds.make(Path(folder))
            with wave.open(str(Path(folder) / "login.wav")) as made:
                self.assertGreater(made.getnframes(), 1000)


if __name__ == "__main__":
    unittest.main()


class MenuTest(unittest.TestCase):
    def test_categories(self):
        import importlib.util
        if importlib.util.find_spec("gi") is None:
            self.skipTest("no GTK")
        import menu
        self.assertEqual(menu.categories_of("x", "Game;"), {"all", "game"})
        self.assertIn("priv", menu.categories_of("cherry-vault", ""))
