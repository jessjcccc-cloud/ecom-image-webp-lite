#!/usr/bin/env python3
"""E-Commerce Image WebP Optimizer Lite — Free 100% Offline Batch WebP/JPEG Resizer & EXIF Stripper.

Full Pro Studio (8 Marketplace Presets, Smart Contain Padding, Max-KB Binary Search,
Text & Logo Watermarking, SEO Manifest CSV & Offline HTML Contact Sheet):
https://jess-dev-tools.myshoppex.io
"""

from __future__ import annotations

import argparse
import io
import json
from pathlib import Path
from PIL import Image, ImageOps

EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def _strip_metadata(data: bytes, ext: str):
    """Remove metadata from a compatible encoded image without recompressing pixels."""
    if ext == "jpg":
        if not data.startswith(b"\xff\xd8"):
            return None
        out = bytearray(data[:2])
        i = 2
        while i < len(data):
            start = i
            if data[i] != 0xFF:
                return None
            while i < len(data) and data[i] == 0xFF:
                i += 1
            if i >= len(data):
                return None
            marker = data[i]
            i += 1
            if marker == 0xD9:
                out.extend(b"\xff\xd9")
                return bytes(out)
            if marker == 0x01 or 0xD0 <= marker <= 0xD7:
                out.extend(data[start:i])
                continue
            if i + 2 > len(data):
                return None
            length = int.from_bytes(data[i:i + 2], "big")
            if length < 2 or i + length > len(data):
                return None
            payload = data[i + 2:i + length]
            i += length
            keep = True
            if marker == 0xE1 and payload.startswith(b"Exif\x00\x00"):
                try:
                    ex = Image.Exif()
                    ex.load(payload)
                    if ex.get(274, 1) != 1:
                        return None
                except Exception:
                    return None
            if marker == 0xE2 and payload.startswith(b"ICC_PROFILE"):
                return None
            if 0xE1 <= marker <= 0xEF or marker == 0xFE:
                keep = False
                # Preserve Adobe color-transform information needed to decode the image.
                if marker == 0xEE and payload.startswith(b"Adobe") and len(payload) == 12:
                    keep = True
            if marker == 0xE0:
                # JFIF headers are retained only in their standard, thumbnail-free form.
                if not (payload.startswith(b"JFIF\x00") and len(payload) == 14 and payload[-2:] == b"\x00\x00"):
                    keep = False
            if keep:
                out.extend(data[start:i])
            if marker == 0xDA:
                scan_start = i
                while i < len(data):
                    if data[i] != 0xFF:
                        i += 1
                        continue
                    j = i + 1
                    while j < len(data) and data[j] == 0xFF:
                        j += 1
                    if j >= len(data):
                        return None
                    if data[j] == 0x00 or 0xD0 <= data[j] <= 0xD7:
                        i = j + 1
                        continue
                    break
                out.extend(data[scan_start:i])
        return None

    if ext == "webp":
        if len(data) < 12 or data[:4] != b"RIFF" or data[8:12] != b"WEBP":
            return None
        end = int.from_bytes(data[4:8], "little") + 8
        if end > len(data):
            return None
        chunks = bytearray()
        i = 12
        while i + 8 <= end:
            kind = data[i:i + 4]
            size = int.from_bytes(data[i + 4:i + 8], "little")
            nxt = i + 8 + size + (size & 1)
            if nxt > end:
                return None
            chunk = bytearray(data[i:nxt])
            if kind in (b"EXIF",):
                payload = data[i + 8:i + 8 + size]
                try:
                    ex = Image.Exif()
                    ex.load(payload)
                    if ex.get(274, 1) != 1:
                        return None
                except Exception:
                    return None
            elif kind == b"XMP ":
                pass
            elif kind in (b"ICCP", b"ANIM", b"ANMF"):
                return None
            elif kind == b"VP8X":
                if size < 10:
                    return None
                chunk[8] &= ~0x0C  # Clear EXIF and XMP flags.
                chunks.extend(chunk)
            elif kind in (b"VP8 ", b"VP8L", b"ALPH"):
                chunks.extend(chunk)
            else:
                return None
            i = nxt
        if i != end:
            return None
        return b"RIFF" + (len(chunks) + 4).to_bytes(4, "little") + b"WEBP" + bytes(chunks)
    return None


def optimize_folder(in_dir: Path, out_dir: Path, max_edge: int = 1600, fmt: str = "webp", quality: int = 82, keep_smaller: bool = False) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sorted([p for p in in_dir.iterdir() if p.is_file() and p.suffix.lower() in EXTS]) if in_dir.is_dir() else [in_dir]
    orig_total = new_total = 0
    items = []
    ext = "jpg" if fmt.lower() in ("jpg", "jpeg") else "webp"
    for p in files:
        ob = p.stat().st_size
        with Image.open(p) as raw:
            oriented = ImageOps.exif_transpose(raw)
            transparent = oriented.mode in ("RGBA", "LA", "PA") or "transparency" in oriented.info
            if transparent:
                rgba = oriented.convert("RGBA")
                if rgba.getchannel("A").getextrema() == (255, 255):
                    transparent = False
            if transparent and ext == "webp":
                im = rgba
            elif transparent:
                im = Image.new("RGB", rgba.size, (255, 255, 255))
                im.paste(rgba, mask=rgba.getchannel("A"))
            else:
                im = oriented.convert("RGB")
            if max_edge > 0:
                im.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
            dst = out_dir / f"{p.stem}.{ext}"
            if dst.resolve() == p.resolve():
                raise ValueError(f"Output would overwrite the input image: {p}")
            im.info.clear()
            buf = io.BytesIO()
            if ext == "jpg":
                im.save(buf, format="JPEG", quality=quality, optimize=True)
            else:
                im.save(buf, format="WEBP", quality=quality, method=6)
            data = buf.getvalue()

            # Reuse a smaller compatible encoding when dimensions stay unchanged.
            original_format = raw.format
            source_ext = {"JPEG": "jpg", "WEBP": "webp"}.get(original_format)
            compatible = source_ext == ext or (keep_smaller and source_ext is not None)
            if len(data) > ob and compatible and im.size == oriented.size and raw.mode in ("RGB", "L", "RGBA") and not getattr(raw, "is_animated", False):
                stripped = _strip_metadata(p.read_bytes(), source_ext)
                if stripped is not None and len(stripped) < len(data):
                    with Image.open(io.BytesIO(stripped)) as check:
                        check.load()
                    data = stripped
                    dst = out_dir / f"{p.stem}.{source_ext}"
                    if dst.resolve() == p.resolve():
                        raise ValueError(f"Output would overwrite the input image: {p}")
            dst.write_bytes(data)
            nb = dst.stat().st_size
            orig_total += ob
            new_total += nb
            items.append({"file": dst.name, "dims": f"{im.width}x{im.height}", "orig_kb": round(ob/1024, 1), "new_kb": round(nb/1024, 1), "larger_than_original": nb > ob})
    saved_pct = round(((orig_total - new_total) / orig_total) * 100.0, 1) if orig_total > 0 else 0.0
    return {"count": len(items), "orig_kb": round(orig_total/1024, 1), "new_kb": round(new_total/1024, 1), "saved_pct": saved_pct, "items": items}


def main() -> int:
    p = argparse.ArgumentParser(description="Free 100% offline batch WebP/JPEG image optimizer & EXIF stripper (Lite)")
    p.add_argument("--input", "-i", required=True, help="Input image or folder")
    p.add_argument("--output", "-o", default="optimized", help="Output folder")
    p.add_argument("--max-edge", type=int, default=1600, help="Max width/height in pixels (default: 1600)")
    p.add_argument("--format", choices=["webp", "jpg"], default="webp")
    p.add_argument("--quality", type=int, default=82)
    p.add_argument("--keep-smaller", action="store_true", help="Keep a smaller metadata-free original JPEG/WebP encoding even if its format differs from --format")
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    res = optimize_folder(Path(args.input), Path(args.output), args.max_edge, args.format, args.quality, keep_smaller=args.keep_smaller)
    if args.json:
        print(json.dumps(res, indent=2))
        return 0
    print("=== E-Commerce Image WebP Optimizer Lite ===")
    print(f"Processed: {res['count']} images | {res['orig_kb']} KB -> {res['new_kb']} KB ({res['saved_pct']}% saved)")
    larger = sum(1 for item in res["items"] if item.get("larger_than_original"))
    if larger:
        print(f"Note: {larger} output image(s) are larger than their originals. See --json for details.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
