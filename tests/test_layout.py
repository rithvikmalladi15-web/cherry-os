import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), os.pardir, "cherry"))
import layout  # noqa: E402

APPLETS = ["panel1:left:0:menu@cinnamon.org:0",
           "panel1:left:1:grouped-window-list@cinnamon.org:2",
           "panel1:right:0:calendar@cinnamon.org:5"]


class LayoutTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        patch = mock.patch.dict(os.environ, {"XDG_CONFIG_HOME": self.dir.name})
        patch.start()
        self.addCleanup(patch.stop)
        self.addCleanup(self.dir.cleanup)
        values = ["['1:0:bottom']", "['1:40']", "['1:false']", str(APPLETS), "10", "2"]
        self.store = dict(zip(layout.KEYS, values))
        self.first = dict(self.store)

    def call(self, verb, schema, key, value=None):
        if verb == "set":
            self.store[(schema, key)] = value
        return self.store[(schema, key)]

    def applets(self):
        return layout.parse_list(self.store[("org.cinnamon", "enabled-applets")])

    def test_switching_and_restore(self):
        layout.apply("coder", self.call)
        self.assertIn("panel1:left:2:workspace-switcher@cinnamon.org:10", self.applets())
        layout.apply("dock", self.call)
        self.assertIn("panel1:center:0:menu@cinnamon.org:0", self.applets())
        self.assertFalse([a for a in self.applets() if "workspace-switcher" in a])
        self.assertEqual(self.store[layout.KEYS[-1]], "2")
        layout.restore(self.call)
        self.assertEqual(self.store, self.first)
        self.assertFalse(layout.has_backup())

    def test_unknown_layout(self):
        with self.assertRaises(ValueError):
            layout.apply("nope", self.call)


if __name__ == "__main__":
    unittest.main()
