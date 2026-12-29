import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cherry"))
import perms  # noqa: E402
import vault  # noqa: E402


class PrivateTest(unittest.TestCase):
    def test_granted(self):
        text = "[Context]\nshared=network;ipc;\nfilesystems=home:ro;xdg-run/x;\n"
        self.assertEqual([t for t, _ in perms.granted(text)], ["Internet", "Home folder"])
        self.assertEqual(perms.granted(""), [])

    def test_short_password_refused(self):
        with self.assertRaises(ValueError):
            vault.create("short")

    def test_mount_with_space_is_found(self):
        import tempfile
        with tempfile.NamedTemporaryFile("w", delete=False) as f:
            f.write("x %s fuse rw 0 0\n" % str(vault.NOTES).replace(" ", "\\040"))
        self.assertTrue(vault.is_open(f.name))
        Path(f.name).unlink()


if __name__ == "__main__":
    unittest.main()
