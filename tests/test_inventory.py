import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"inventory"))
import main
import collect


class InventoryTests(unittest.TestCase):
  def test_missing(self):
    self.assertIsNone(collect.run("/missing/tool"))

  def test_cycle(self):
    with tempfile.TemporaryDirectory() as folder:
      dest = Path(folder)
      def call(action):
        with patch.object(sys, "argv", ["inventory", action]):
          main.main()
      with patch.object(main, "ROOT", dest), patch.object(main, "HISTORY", dest/"history"), \
           patch.object(main, "metrics", return_value={"CPU": 12}), \
           patch.object(main, "inventory", side_effect=[{"USB": {"a": "1", "b": "2"}},
                                                      {"USB": {"a": "2", "c": "<script>"}}]):
        call("update")
        call("update")
        call("metrics")
        self.assertEqual(len(list((dest/"history").glob("*"))), 2)
        self.assertEqual(len(json.loads((dest/"diff.json").read_text())), 3)
        html = (dest/"dashboard.html").read_text()
        self.assertNotIn("<script>", html)
        self.assertIn("default-src 'none'", html)
        with patch("subprocess.call", return_value=0) as browser:
          call("dashboard")
          browser.assert_called_once_with(["firefox", (dest/"dashboard.html").as_uri()])

  def test_invalid(self):
    for cmd in [["bin/inventory", "bad"], ["bash", "setup.sh", "11-inventory", "bad"]]:
      self.assertNotEqual(subprocess.run(cmd, cwd=ROOT, capture_output=True).returncode, 0)
