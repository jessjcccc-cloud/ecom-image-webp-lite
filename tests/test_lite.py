import tempfile
import unittest
from pathlib import Path
from PIL import Image
from image_webp_lite import optimize_folder

class TestImageLite(unittest.TestCase):
    def test_convert_webp(self):
        with tempfile.TemporaryDirectory() as td:
            inp = Path(td) / "in"
            out = Path(td) / "out"
            inp.mkdir()
            Image.new("RGB", (2000, 1500), (120, 150, 180)).save(inp / "sample.jpg", quality=95)
            res = optimize_folder(inp, out, max_edge=1000, fmt="webp", quality=80)
            self.assertEqual(res["count"], 1)
            self.assertEqual(res["items"][0]["dims"], "1000x750")
            self.assertTrue((out / "sample.webp").exists())

if __name__ == "__main__":
    unittest.main()
