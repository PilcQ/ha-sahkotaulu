# AGENTS.md

## Common rules (same in every PilcQ repo)

- Do not read the whole repository. Start with the files under "What to read first" and read more only when the task needs it.
- Search large files before reading them, and read only the relevant part.
- For bugs, find the cause first: read the failing code and every caller. For security reviews, read all related code.
- Make the smallest change that solves the task. No unrelated refactoring or new dependencies without asking.
- Run the tests before saying a change works. Say what you could not run.
- The repo is public: never commit secrets, private keys, tokens or personal data.
- Work on a branch and open a pull request. Do not push to `main`, tag or release without permission.
- Update `README.md` when behaviour, setup or files change.

## What to read first

Sähkötaulu: Home Assistant integration for electricity meters, prices and appliance learning, with dashboard cards. Cozify HAN is read directly; other meters through their Home Assistant entities.

1. `README.md` (only the sections the task needs)
2. `custom_components/sahkotaulu/manifest.json`
3. `custom_components/sahkotaulu/__init__.py`
4. `custom_components/sahkotaulu/coordinator.py` (data flow)
5. `custom_components/sahkotaulu/models.py` (`Reading`, `Prices`)

## Where things are

- Paths below are in `custom_components/sahkotaulu/` unless they start with a folder name.
- Meter sources: `sources/` (a new meter brand is one new file)
- Entities: `sensor.py`, `binary_sensor.py`; setup UI: `config_flow.py`
- Appliance learning: `learn.py`, `appliances.py` (large); guard: `guard.py`
- Hour and power fee: `hour.py` (running hour), `power_fee.py` (rules), `peaks.py` (stored highest hours), `fee_watch.py` (what the power fee entities show)
- Prices: `price.py`, `spot.py`, `transfer_prices.json` (transfer prices and electricity tax), `transfer_tariffs.py` (reads it), `price_list.py` (daily fetch), `new_price.py` and `repairs.py` (notice when a company changes a price the user typed), `receipt.py`, `fee_receipt.py` (power fee on the receipt)
- `frontend/sahkotaulu-cards.js` is about 200 kB: search it, never read it whole
- Power fee guide for users: `docs/tehomaksu.md` (the README has only a short summary)
- Translations: `translations/` (change every language together); tests: `tests/`

## Test

```bash
pip install -r requirements_test.txt
ruff check .
pytest   # Python 3.14
node tests/card.test.mjs   # the cards in Chromium, needs the npm package playwright
```

## Do not break

- Cards register only after Home Assistant has started (top of `sahkotaulu-cards.js`), or they show "Configuration error".
- Release: set the manifest version and publish a GitHub release with the matching tag; `.github/workflows/release.yml` attaches `sahkotaulu.zip`.
- `transfer_prices.json` in `main` is in every home within a day, without a release. Merge a changed price only with permission; a pull request that only moves `checked` dates may be merged when the tests pass. Keep `schema` and the meaning of the fields, because older versions read the same file.
- Distribution is the Home Assistant Marketplace, not HACS. Once accepted to the Marketplace, the major version is at least 1.
- Releases are GitHub Releases with a downloadable file attached.
- `README.md` keeps its badges and, at the bottom, the support info with the Buy Me a Coffee (pilcq) link and badge.
- Side-by-side pictures always have a clear gap between them (about 14 px on the page, transparent), also cards joined into one picture. Applies to the README, guides and release notes. Join them into one PNG instead of placing `<img>` tags next to each other, and give a changed README picture a new file name, because older releases load theirs from `main`.
