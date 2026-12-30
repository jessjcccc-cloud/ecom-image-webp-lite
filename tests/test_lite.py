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


class TestTransparencyAndSize(unittest.TestCase):
    def test_transparency(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "logo.png"
            im = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
            im.paste((220, 30, 30, 255), (10, 10, 30, 30))
            im.save(src)
            optimize_folder(src, Path(td) / "webp", fmt="webp")
            with Image.open(Path(td) / "webp" / "logo.webp") as out:
                self.assertEqual(out.convert("RGBA").getpixel((0, 0))[3], 0)
                self.assertEqual(out.convert("RGBA").getpixel((20, 20))[3], 255)
            optimize_folder(src, Path(td) / "jpg", fmt="jpg")
            with Image.open(Path(td) / "jpg" / "logo.jpg") as out:
                self.assertTrue(all(c >= 245 for c in out.convert("RGB").getpixel((0, 0))))

    def test_palette_transparency(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "palette.png"
            im = Image.new("P", (20, 20), 0)
            im.putpalette([0, 0, 0, 255, 0, 0] + [0] * (768 - 6))
            im.paste(1, (5, 5, 15, 15))
            im.save(src, transparency=0)
            optimize_folder(src, Path(td) / "out")
            with Image.open(Path(td) / "out" / "palette.webp") as out:
                self.assertEqual(out.convert("RGBA").getpixel((0, 0))[3], 0)

    def test_smaller_original_and_metadata(self):
        import random
        rnd = random.Random(1)
        im = Image.frombytes("RGB", (160, 160), bytes(rnd.randrange(256) for _ in range(160 * 160 * 3)))
        for suffix, fmt in [("jpg", "JPEG"), ("webp", "WEBP")]:
            for progressive in ([False, True] if fmt == "JPEG" else [False]):
                with self.subTest(fmt=fmt, progressive=progressive), tempfile.TemporaryDirectory() as td:
                    src = Path(td) / ("photo." + suffix)
                    ex = Image.Exif()
                    ex[271] = "PrivateCamera"
                    ex[34853] = {1: "N", 2: (1.0, 2.0, 3.0)}
                    kwargs = {"exif": ex, "quality": 20}
                    if progressive:
                        kwargs["progressive"] = True
                    im.save(src, format=fmt, **kwargs)
                    out = Path(td) / "out"
                    res = optimize_folder(src, out, fmt=suffix, quality=100)
                    result = out / res["items"][0]["file"]
                    self.assertLessEqual(result.stat().st_size, src.stat().st_size)
                    data = result.read_bytes()
                    self.assertNotIn(b"PrivateCamera", data)
                    with Image.open(result) as got:
                        self.assertEqual(dict(got.getexif()), {})
                    if fmt == "JPEG":
                        res2 = optimize_folder(src, Path(td) / "mixed", fmt="webp", quality=100, keep_smaller=True)
                        self.assertEqual(res2["items"][0]["file"], "photo.jpg")

    def test_orientation(self):
        with tempfile.TemporaryDirectory() as td:
            src = Path(td) / "rotated.jpg"
            ex = Image.Exif()
            ex[274] = 6
            Image.new("RGB", (80, 40), (120, 80, 40)).save(src, exif=ex, quality=30)
            optimize_folder(src, Path(td) / "out", fmt="jpg", quality=100)
            with Image.open(Path(td) / "out" / "rotated.jpg") as got:
                self.assertEqual(got.size, (40, 80))
                self.assertEqual(dict(got.getexif()), {})

if __name__ == "__main__":
    unittest.main()
