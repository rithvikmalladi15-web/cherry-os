import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "cherry"))
import contexts  # noqa: E402
import heavy  # noqa: E402
import limit  # noqa: E402
import snapshot  # noqa: E402
import userconfig  # noqa: E402


def write(path, text, mode=0o600):
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    with open(path, "w") as f:
        f.write(text)
    os.chmod(path, mode)


class Snapshot(unittest.TestCase):
    def test_major(self):
        self.assertTrue(snapshot.is_major(["/a/linux-image-arm64_1_arm64.deb"]))
        self.assertFalse(snapshot.is_major(["/a/eog_1_amd64.deb"]))

    def test_only_cherry_btrfs(self):
        snapshot.check_root("btrfs", "rw,subvol=/@")
        for bad in (("ext4", "rw"), ("btrfs", "rw,subvol=/")):
            with self.assertRaises(snapshot.Unsupported):
                snapshot.check_root(*bad)

    def test_failed_rollback_restores_root(self):
        def fail(*_):
            raise OSError("boom")
        with tempfile.TemporaryDirectory() as top:
            os.makedirs(os.path.join(top, "@"))
            os.makedirs(os.path.join(top, snapshot.STORE, "20260101-000000"))
            with self.assertRaises(OSError):
                snapshot.rollback(top, "20260101-000000", run=fail)
            self.assertTrue(os.path.isdir(os.path.join(top, "@")))


class Config(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.home = temp.name
        self.config = os.path.join(self.home, "config.toml")

    def test_load_and_fallback(self):
        write(self.config, '[limits]\nmemory = "2G" # cap\n[context.a]\napps = ["x y"]\n')
        config = userconfig.load(self.home)
        self.assertEqual(config["limits"]["memory"], "2G")
        self.assertEqual(contexts.plan(config, "a"), (None, [["x", "y"]], None))
        write(self.config, "nonsense")
        self.assertEqual(userconfig.load(self.home), userconfig.DEFAULTS)

    def test_others_writable_is_refused(self):
        path = os.path.join(self.home, "hooks", "on-game-start")
        write(path, "#!/bin/sh\n", 0o777)
        self.assertFalse(userconfig.hook("on-game-start", home=self.home))
        os.chmod(path, 0o700)
        self.assertTrue(userconfig.hook("on-game-start", home=self.home))

    def test_preset_is_data_only(self):
        commands = userconfig.preset_commands({"exec": "rm -rf /", "mode": "x", "do-not-disturb": True})
        self.assertEqual(commands, [["gsettings", "set", "org.cinnamon.desktop.notifications",
                                     "display-notifications", "false"]])


class Limits(unittest.TestCase):
    def test_command(self):
        self.assertIn("CPUQuota=50%", limit.command(["x"], cpu=50))
        for bad in ({}, {"memory": "lots"}):
            with self.assertRaises(ValueError):
                limit.command(["x"], **bad)

    def test_heavy_skips_desktop(self):
        state = {1: ("cinnamon", 0, 1, 10 ** 6), 2: ("game", 0, 1, 10 ** 6)}
        self.assertEqual([g[0] for g in heavy.heavy(state, state, 1, 500, 50)], ["game"])


if __name__ == "__main__":
    unittest.main()
