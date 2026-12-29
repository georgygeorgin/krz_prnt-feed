# krz_prnt-feed
Supplier feeds for the kruza.lv XML import, built by GitHub Actions and published on GitHub Pages.

## F9 Baltic (`f9/f9_feed.py`, workflow `F9 Baltic XML feed`)

Secrets (Settings → Secrets and variables → Actions → Secrets): `F9_USER`, `F9_PASS`, `F9_CLIENT_ID`, `F9_KEY`.

Variables: `PAGES_URL` (site address, no trailing slash), `F9_FEED_FILE` (hard-to-guess file name, e.g. `f9-<random>.xml`).
Optional: `F9_ONLY_EAN=1`, `F9_SKIP_CATS=WAR,SOF,...`.

Run manually with **probe** ticked first: the log shows every field the API returns (no file is published).

Output keeps the old `f9_catalog.xml` format (`products/product`: kods, ean, nosaukums, razotajs, noliktava,
cena, kategorija, serija, akcija) and adds `kategorija_serija`, `noliktava_<warehouse>`, `grp_*` and any other
fields the API sends. Products with 0 stock stay in the file so the import sets their stock to 0.

Both workflows deploy the same Pages site, so each one first downloads the other feed and publishes it again.

## ELKO and Sanistal (`derived/`, workflow `ELKO + Sanistal XML feeds`)

Secrets: `ELKO_SRC_URL` (our own ELKO feed on the Oracle server, the file with the ELKO data), `SANISTAL_SRC_URL` (Sanistal's XML link).
Variables: `ELKO_PLUS_FILE`, `SANISTAL_FILE` (hard-to-guess file names, e.g. `elko-<random>.xml`). `PAGES_URL` is shared.

- `elko_plus.py`: same ELKO XML plus `<category_brand>` ("Category / Brand"). The ELKO token and IP never touch GitHub.
- `sanistal_feed.py`: Sanistal XML in the standard `catalog/product` format, `category` = full path, `category_brand` = "path / brand", stock "10+" becomes 10.
- The workflow has its own concurrency group. Prenta and F9 workflows restore the ELKO/Sanistal files from the cache (`feeds-derived`) before every deploy, and this workflow restores theirs right before its deploy, so nobody wipes anybody.
