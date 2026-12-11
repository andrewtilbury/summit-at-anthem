# Summit at Anthem leasing preview

The approved December 11, 2026 review build is in `dist/`. Open it over HTTP to test the local fonts, videos, map and linked suite documents.

```sh
cd site
python3 build.py
python3 -m http.server 8000 --directory dist
```

Serve the contents of `dist/` at the site root. The HTML build uses the Python standard library. Edit suite pricing and availability in `content/suites.json`, photographs and captions in `content/media.json`, tenant information in `content/directory.json`, and terms in `content/legal.html`. The gallery, inventory table, maps and slide-overs render from these records.

After changing suite rents or plan artwork, run `python3 tools/render-leasing-sheets.py` and `python3 tools/render-leasing-sheets.py --spanish` before rebuilding the HTML so brochure prices, plans and asset fingerprints stay in sync. The brochure generator uses PyMuPDF, fontTools with WOFF2 support, and Inkscape. The original survey sheets and private source links are retained in the Sites source checkpoint. The generated drawings and all published downloads are included here.

The forms use local test receipts. Online booking, broker delivery, maintenance routing and marketing subscriptions still require production configuration. The review URL is publicly accessible with search indexing disabled. The bilingual disclosures describe the public preview. Production routing and privacy work are documented in [the launch handoff](privacy-launch.md).

[December 11 checkpoint and January handoff](../docs/releases/2026-12-11-leasing-preview-v27.md)
