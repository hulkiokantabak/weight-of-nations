# Releasing an edition

1. Stage dated sources under `data/snapshots/`, document coverage, units, and before/after changes, and update the manuscript from those sources. Have the author review changes of interpretation separately from revisions of published numbers.
2. Run `bash scripts/build_release.sh` with the packages in `build/requirements-release.txt` and FFmpeg with libflite and libmp3lame. The numbered review-branch workflow renders the same visual and listening formats without deploying.
3. For a future release, add the previous release's ID and Git commit to `website-releases.json`, listing the files available in that edition. Keep older entries; give the new release a new ID. Extend the changelog and previous-editions page, and repoint current download links. This keeps the books readers cited separate from the current edition.
4. Assemble the site with `python scripts/assemble_site.py --dest PATH` and check it with `python scripts/verify_release.py PATH`. PATH must be a new directory and the checkout must contain history for archived editions.
5. After review and merge, Pages deploys the living reader and dated downloads. Verify the actual public pages and artifacts. External distributors may intentionally retain a separately dated edition.

The published charts and reading files are generated from the manuscript and data. The PNGs under `build/assets/` are renderer intermediates; `build/build_pdf.py` always refreshes them before building the book. Do not use them as stand-alone numerical evidence.
