# E-Commerce Image WebP Optimizer Lite

Free, 100% local & offline Python CLI that batch-converts product photos to **WebP** or **JPEG**, resizes to a max edge, and strips **EXIF/GPS metadata** for faster e-commerce storefronts.

- **100% offline & private** — no uploading unpublished product shoots to web compressors
- **Lightweight** — requires only `Pillow`
- **Script-friendly** — `--json` summary output

## Quick Start

```bash
git clone https://github.com/jessjcccc-cloud/ecom-image-webp-lite.git
cd ecom-image-webp-lite
pip install Pillow
python3 image_webp_lite.py --input ./photos --output ./optimized --max-edge 1600 --format webp
```

When saving WebP, the tool preserves transparent backgrounds. When saving JPEG, transparent areas are placed on a white background. If an unresized input is already in the requested JPEG or WebP format and re-encoding would produce a larger file, the tool can reuse the original compressed image data after removing metadata. Add `--keep-smaller` to also retain a smaller original JPEG or WebP when it differs from the requested output format (the output extension reflects the retained format). Use output file names and `--json` to see the result; any remaining output that is larger than its input is reported. Use a separate output folder to avoid overwriting input images.

Use `--max-edge 2048` for product detail images that need more zoom detail, or `--max-edge 0` to keep the original dimensions.

## Lite vs. Full Pro Studio ($19 One-Time)

| Feature | Free Lite (This Repo) | Full Pro Studio ($19) |
| --- | :---: | :---: |
| Batch WebP / JPEG & EXIF Strip | Yes | Yes |
| **8 Built-In Marketplace Presets (Amazon, Shopify, Etsy, eBay, Pinterest)** | — | Yes |
| **Smart `contain` White/Brand Padding (Zero Cropping)** | — | Yes |
| **Exact `--max-kb` Target File-Size Binary Search** | — | Yes |
| **Corner & Diagonal Tiled Text + PNG Logo Watermarking** | — | Yes |
| **SEO Batch Renaming + `seo_manifest.csv` Alt-Text Export** | — | Yes |
| **Multi-Threaded Engine + Offline HTML Contact-Sheet Report** | — | Yes |

Get the **Full Pro Studio** (one-time payment, lifetime offline use, instant ZIP download, no KYC):
**[https://jess-dev-tools.myshoppex.io](https://jess-dev-tools.myshoppex.io)**

---

## Free Web Calculators, Guides & Full Offline Suite (30 Tools)

| Tier | What You Get | Link |
|---|---|---|
| **Free Lite (MIT)** | Core zero-dependency offline Python CLI in this repo | Included here |
| **Pro Edition** | Full offline automation, HTML/CSV/JSON executive reports & edge-case checks | [Pro E-Commerce Image Batch Optimizer](https://jess-dev-tools.myshoppex.io/) |
| **All-Access Mega Bundle v2.2 ($129, Save 68%)** | All **30 offline Python CLIs, n8n packs & vaults** (15 unified modules, one-time download) | [Get All 30 Tools ($129)](https://jess-dev-tools.myshoppex.io/product/all-access-complete-mega-bundle-v2-0-every-offline-tool-n8n-workflow-129-value-397-save-68) |

- **Free Interactive Calculator (Zero Backend)**: [Free Shopify & Stripe Fee Calculator](https://jessjcccc-cloud.github.io/tools/shopify-stripe-fee-calculator.html)
- **In-Depth Offline Guide**: [12 Free Offline Engineering & E-Commerce Guides](https://jessjcccc-cloud.github.io/guides/)
- **Full 30-Tool Catalog & 4 Free Calculators**: [Jess Dev Tools](https://jessjcccc-cloud.github.io/)

> Selling live on Whatnot too? The free [Whatnot Fee & Live Break Profit Calculator](https://jessjcccc-cloud.github.io/whatnot-fee-calculator/) estimates 2026 tiered commission, processing fees and per-spot break-even in your browser.
