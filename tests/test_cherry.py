import configparser
import glob
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "cherry"), os.path.join(ROOT, "scripts")]

import build_theme  # noqa: E402
import settings  # noqa: E402

INC = os.path.join(ROOT, "iso", "config", "includes.chroot")


class SettingsTest(unittest.TestCase):
    def test_startup_round_trip_and_broken_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "cherry", "welcome.json")
            self.assertTrue(settings.show_at_startup(path))
            settings.set_show_at_startup(False, path)
            self.assertFalse(settings.show_at_startup(path))
            for junk in ("{broken", "[]", ""):
                with open(path, "w") as f:
                    f.write(junk)
                self.assertTrue(settings.show_at_startup(path))

    def test_theme_names_round_trip(self):
        for accent in settings.ACCENTS:
            for dark in (True, False):
                self.assertEqual(settings.parse_theme(settings.theme_name(accent, dark)),
                                 (accent, dark))
        self.assertEqual(settings.parse_theme("Adwaita"), ("Cherry", True))
        with self.assertRaises(ValueError):
            settings.theme_name("Pink", True)

    def test_accents_match_theme_builder(self):
        self.assertEqual(set(settings.ACCENTS), set(build_theme.ACCENTS))


class ThemeTest(unittest.TestCase):
    def test_recolor(self):
        self.assertEqual(
            build_theme.recolor("#E82127 rgba(232, 33, 39, 0.5) #ffffff",
                                "#e82127", "#d2042d"),
            "#d2042d rgba(210, 4, 45, 0.5) #ffffff")

    def test_build_makes_every_theme(self):
        with tempfile.TemporaryDirectory() as d:
            colors = {}
            for i, (variant, _) in enumerate(build_theme.ACCENTS.values()):
                colors[variant] = "#11223%d" % i
                for prefix in ("Mint-Y", "Mint-Y-Dark"):
                    theme = os.path.join(d, "usr/share/themes", "%s-%s" % (prefix, variant))
                    os.makedirs(theme)
                    with open(os.path.join(theme, "index.theme"), "w") as f:
                        f.write("Name=%s-%s\nc=%s\n" % (prefix, variant, colors[variant]))
                    with open(os.path.join(theme, "a.png"), "wb") as f:
                        f.write(b"\x89PNG\0\xff")
            dest = os.path.join(d, "out")
            build_theme.build(d, dest, colors)
            for accent in settings.ACCENTS:
                for dark in (True, False):
                    name = settings.theme_name(accent, dark)
                    with open(os.path.join(dest, name, "index.theme")) as f:
                        self.assertEqual(f.read(), "Name=%s\nc=%s\n"
                                         % (name, build_theme.ACCENTS[accent][1]))


class ImageTest(unittest.TestCase):
    def test_package_lists_have_no_duplicates(self):
        names = []
        for path in glob.glob(os.path.join(ROOT, "iso/config/package-lists/*.chroot")):
            with open(path) as f:
                names += [l.strip() for l in f if l.strip() and not l.startswith("#")]
        self.assertEqual(len(names), len(set(names)))

    def test_desktop_and_dconf_files_parse(self):
        files = glob.glob(os.path.join(INC, "**/*.desktop"), recursive=True)
        files.append(os.path.join(INC, "etc/dconf/db/local.d/00-cherry"))
        self.assertGreaterEqual(len(files), 4)
        for path in files:
            parser = configparser.ConfigParser(interpolation=None)
            with open(path) as f:
                parser.read_file(f)

    def test_welcome_buttons_have_packages(self):
        packages = ""
        for path in glob.glob(os.path.join(ROOT, "iso/config/package-lists/*.chroot")):
            with open(path) as f:
                packages += f.read()
        for name in ("timeshift", "gnome-software", "gufw", "cinnamon-core"):
            self.assertIn(name + "\n", packages)


if __name__ == "__main__":
    unittest.main()
