# Agrekal Balkan site

Static one-page site (Albanian at `/`, English at `/en/`) for Agrekal Balkan (A.E.I shpk), expanded vermiculite, Albania.

- Edit `src/template.html` (bilingual: `<span class="en|sq">` and `{{T:english|shqip}}`), then run `python -X utf8 tools/build.py`.
- Preview mode: `INDEXABLE = False` in `tools/build.py` (noindex + robots Disallow). At launch set `BASE` to the domain and `INDEXABLE = True`, rebuild, push.
- Checks: `python -m http.server 8731` then `python -X utf8 tools/a11y_check.py http://127.0.0.1:8731` (axe, horizontal scroll, external requests).
- No cookies, no analytics; fonts self-hosted; Google Maps loads only on click.
