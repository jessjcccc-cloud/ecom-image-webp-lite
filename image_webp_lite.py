#!/usr/bin/env python3
"""E-Commerce Image WebP Optimizer Lite — Free 100% Offline Batch WebP/JPEG Resizer & EXIF Stripper.

Full Pro Studio (8 Marketplace Presets, Smart Contain Padding, Max-KB Binary Search,
Text & Logo Watermarking, SEO Manifest CSV & Offline HTML Contact Sheet):
https://jess-dev-tools.myshoppex.io
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from PIL import Image, ImageOps

EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def optimize_folder(in_dir: Path, out_dir: Path, max_edge: int = 1600, fmt: str = "webp", quality: int = 82) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    files = sorted([p for p in in_dir.iterdir() if p.is_file() and p.suffix.lower() in EXTS]) if in_dir.is_dir() else [in_dir]
    orig_total = new_total = 0
    items = []
    ext = "jpg" if fmt.lower() in ("jpg", "jpeg") else "webp"
    for p in files:
        ob = p.stat().st_size
        with Image.open(p) as raw:
            im = ImageOps.exif_transpose(raw).convert("RGB")
            if max_edge > 0:
                im.thumbnail((max_edge, max_edge), Image.Resampling.LANCZOS)
            dst = out_dir / f"{p.stem}.{ext}"
            if ext == "jpg":
                im.save(dst, format="JPEG", quality=quality, optimize=True)
            else:
                im.save(dst, format="WEBP", quality=quality, method=6)
            nb = dst.stat().st_size
            orig_total += ob
            new_total += nb
            items.append({"file": dst.name, "dims": f"{im.width}x{im.height}", "orig_kb": round(ob/1024, 1), "new_kb": round(nb/1024, 1)})
    saved_pct = round(((orig_total - new_total) / orig_total) * 100.0, 1) if orig_total > 0 else 0.0
    return {"count": len(items), "orig_kb": round(orig_total/1024, 1), "new_kb": round(new_total/1024, 1), "saved_pct": saved_pct, "items": items}


def main() -> int:
    p = argparse.ArgumentParser(description="Free 100% offline batch WebP/JPEG image optimizer & EXIF stripper (Lite)")
    p.add_argument("--input", "-i", required=True, help="Input image or folder")
    p.add_argument("--output", "-o", default="optimized", help="Output folder")
    p.add_argument("--max-edge", type=int, default=1600, help="Max width/height in pixels (default: 1600)")
    p.add_argument("--format", choices=["webp", "jpg"], default="webp")
    p.add_argument("--quality", type=int, default=82)
    p.add_argument("--json", action="store_true")
    args = p.parse_args()
    res = optimize_folder(Path(args.input), Path(args.output), args.max_edge, args.format, args.quality)
    if args.json:
        print(json.dumps(res, indent=2))
        return 0
    print("=== E-Commerce Image WebP Optimizer Lite ===")
    print(f"Processed: {res['count']} images | {res['orig_kb']} KB -> {res['new_kb']} KB ({res['saved_pct']}% saved)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
