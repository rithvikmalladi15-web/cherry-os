import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), os.pardir, "cherry"))
import admin  # noqa: E402
import catalog  # noqa: E402


class PacksTest(unittest.TestCase):
    def test_all_packs_load_on_both_arches(self):
        for machine in ("amd64", "arm64"):
            self.assertEqual(sorted(catalog.load_packs(machine=machine)),
                             ["dev", "gaming", "local-ai", "media", "mods", "privacy"])

    def test_steam_is_amd64_only(self):
        ids = [f["id"] for f in catalog.load_packs(machine="arm64")["gaming"]["flatpak"]]
        self.assertNotIn("com.valvesoftware.Steam", ids)

    def test_ollama_is_local_only(self):
        commands = catalog.flatpak_install_commands(catalog.load_packs()["local-ai"]["flatpak"])
        self.assertTrue(any("--env=OLLAMA_HOST=127.0.0.1:11434" in c for c in commands))

    def test_admin_refuses_anything_not_listed(self):
        with mock.patch("subprocess.run") as run, mock.patch("sys.stderr"):
            self.assertEqual(admin.main(["sh", "-c"]), 2)
            self.assertEqual(admin.main(["browser-install", "bash"]), 1)
            self.assertEqual(admin.main(["pack-install", "../../etc"]), 1)
        run.assert_not_called()

    def test_remove_keeps_shared_and_preinstalled(self):
        packs = {"a": {"apt": ["git", "vlc", "gimp"]}, "b": {"apt": ["vlc"]}}
        with mock.patch.object(catalog, "load_packs", return_value=packs), \
                mock.patch.object(catalog, "read_json", return_value={"a": ["git", "vlc"], "b": []}), \
                mock.patch.object(catalog, "write_json"), \
                mock.patch.object(catalog, "apt_installed", return_value=True), \
                mock.patch.object(admin, "apt") as apt:
            admin.pack_remove("a")
        apt.assert_called_once_with("remove", "git")


if __name__ == "__main__":
    unittest.main()
