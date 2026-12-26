# README — rebuilding the editions from source

The pipeline lives in `build/`. Run the installation commands at the repository root with CPython 3.12. The manuscript has already been parsed into `content.py`.

## 1 · Dependencies

For Ubuntu 24.04, use the same native libraries as the [edition review build](../.github/workflows/review-editions.yml). The compiler, JPEG and zlib headers let pip build Pillow. FFmpeg supplies the offline voice and MP3 encoder.

```bash
sudo apt-get update
sudo apt-get install -y --no-install-recommends \
  python3-venv build-essential python3-dev libjpeg-dev zlib1g-dev libfreetype-dev \
  libtiff-dev libwebp-dev libopenjp2-7-dev liblcms2-dev \
  libpango-1.0-0 libpangocairo-1.0-0 libgdk-pixbuf-2.0-0 libffi-dev \
  libcairo2 fonts-dejavu-core fontconfig ffmpeg
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r build/requirements-release.txt
python -m pip check
```

For a lossless print cover, install `img2pdf` alongside the release requirements and set `WON_COVER_LOSSLESS=1`. The standard cover uses JPEG. Optional QA tools include `pdftoppm` (Poppler) and `montage` (ImageMagick).

### Temporary Pillow pin

The image renderer uses a pre-release of Pillow, 13.1.0.dev0, for the [ImageMath fix](https://github.com/python-pillow/Pillow/commit/f1d7ae17507a9131ee5f7599dd045a6ef4d40e08) for [CVE-2026-137940](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9). The release manifest selects exactly one distribution. Pip verifies its SHA-256 during installation.

- Linux and other source builds use [Pillow revision 628f70c](https://github.com/python-pillow/Pillow/commit/628f70c6b807f3fa5fc3e3ed24b2e0922da9e052). The archive digest is `e23bc2b2d1a980e4d25c27aa3f0f3509cdfdfd3a4501302b066b8e280ec0afb9`.
- Windows x64 with CPython 3.12 uses the wheel in `build/vendor/`, verified against [Pillow Actions run 51691197190, artifact 17813421425](https://github.com/python-pillow/Pillow/actions/runs/51691197190/artifacts/17813421425). Its digest is `26f5ee8a815da641498c8184a1ef38ef39c49f3a04b0e5a8bf8f5d4aa82b6f57`. The wheel includes Pillow’s license. Only the build uses it. The Pages assembler publishes the reader and the registered editions.

If the digest check fails, stop and verify the download against upstream. After Pillow publishes a stable version with the fix, test it on both platforms, replace both temporary entries with that stable pin and remove the bundled wheel. Check the cover, print, online and listening formats before merging. The [release guide](releasing-editions.md) covers a separate publication of new editions.

## 1b · Windows (MSYS2 GTK + UTF-8)

From the repository root in PowerShell, select Windows CPython 3.12 x64 and verify the wheel against the digest above. Keep this shell open for the following steps.

```powershell
Get-FileHash -Algorithm SHA256 build/vendor/*.whl
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r build/requirements-release.txt
python -m pip check
```

- **WeasyPrint native libs.** WeasyPrint needs GTK/Pango. Install MSYS2 (`winget install --source
  winget MSYS2.MSYS2`), then the Pango stack:
  `C:\msys64\usr\bin\bash -lc "pacman -S --needed --noconfirm mingw-w64-x86_64-pango"`. Point
  WeasyPrint at the DLLs with `WEASYPRINT_DLL_DIRECTORIES=C:\msys64\mingw64\bin`, and keep calling
  the **Windows** CPython explicitly (the pango package pulls a *mingw* Python that would otherwise
  shadow it on `PATH`). Use `CAIROCFFI_DLL_DIRECTORIES=C:\msys64\mingw64\bin` for SVG rendering.
- **Console encoding.** `check_consistency.py` self-reconfigures stdout to UTF-8; if you run other
  scripts that print non-ASCII, set `PYTHONUTF8=1`.
- **Faithful body font.** The @fontsource per-weight IBM Plex Sans woff2 don't resolve under the
  MSYS2 Pango/fontconfig stack via `@font-face`. Run `python build/win_fonts.py` once: it rebuilds
  them as a single fontconfig family, which `build_pdf.py`'s CSS fallback (`'Plex','IBM Plex Sans'`)
  then resolves. With this the Windows PDF renders faithfully (verified: 62 pp, real IBM Plex Sans at
  every weight). Not needed on Linux/CI, where the woff2 `@font-face` load directly. (History:
  `docs/LOG.md` O-03.)
- **The cover / publishing PDF.** `python build/build_cover.py` prepends the cover image
  (`build/covers/the-shifting-weight-of-nations-cover.png`) to the typeset essay → the with-cover PDF.

## 2 · Stage the fonts

**(a) TTF for matplotlib charts + cairosvg covers** — register with fontconfig:
```bash
mkdir -p ~/.fonts && cp build/ttf/*.ttf ~/.fonts/ && fc-cache -f
```
`charts.py` also loads them directly from `build/ttf/` by relative path, so run the build
from inside `build/`.

**(b) WOFF2 for the WeasyPrint PDF (@font-face)** — `build_pdf.py` now loads them from the
bundled repo path **`build/fonts/@fontsource`** by default (no copying needed). Override with the
`WON_FONTS_DIR` env var if your woff2 live elsewhere.

The interactive **HTML** uses Google Fonts via CDN (no local fonts needed) and inlines the
6 coda figures as base64, so it is self-contained once built.

## 3 · Build
```bash
cd build
python3 build_pdf.py      # renders all 22 chart PNGs (charts.render_all) → assets/, then the PDF
python3 build_html.py      # 16 Chart.js canvases + 6 inlined coda PNGs → self-contained HTML
python3 build_audio.py     # TTS-optimized PDF
```
Outputs land in `outputs/` by default (override with `WON_OUTPUT_DIR`):
`the-shifting-weight-of-nations.pdf`, `the-shifting-weight-of-nations.html`, `the-shifting-weight-of-nations-audio.pdf`.

## 4 · Regenerate content from the manuscript (only if you edit prose)
`content.py` is auto-generated. To change prose, edit
`manuscript/the-shifting-weight-of-nations.md`, then:
```bash
# in parse_manuscript.py, set SRC to the manuscript path you're using, then:
cd build && python3 parse_manuscript.py    # rewrites content.py
```
The parser prints a block/figure/table report; expect **22 figures**, **20 tables**, **28 sections**.

## 5 · Covers (optional)
```bash
cd build/covers && python3 make_covers.py   # 5 programmatic SVG→PNG alt-covers (1600×2400) → build/covers/
```

## 6 · Quick verify after a build
```bash
cd ../outputs
grep -oc 'class="chart-img"' the-shifting-weight-of-nations.html   # expect 6
grep -oc '<canvas' the-shifting-weight-of-nations.html             # expect 16
grep -c '222.8' the-shifting-weight-of-nations.html                # present (corrected PPP)
python3 - <<'PY'
from pypdf import PdfReader
t="".join((p.extract_text() or "") for p in PdfReader("the-shifting-weight-of-nations.pdf").pages)
print("leaks:", "<cite" in t, "{SW(" in t)            # both False
for s in ["222.8","$170","The cone of outcomes","Demographic destiny","Long Plateau"]:
    print("OK" if s in t else "MISS", s)
PY
```
