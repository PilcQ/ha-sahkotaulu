# CLAUDE.md

Sähkötaulu (domain `sahkotaulu`): Home Assistant integration and dashboard cards for any
electricity meter. Cozify HAN is read directly; other meters through their Home Assistant entities.

## What to read

Do not read the whole repository. Start with:

- `README.md` (in Finnish; only the sections the task needs)
- `custom_components/sahkotaulu/manifest.json`
- `custom_components/sahkotaulu/__init__.py` (setup, platforms)
- `custom_components/sahkotaulu/models.py` (shared types: `Reading`, `Prices`)
- `custom_components/sahkotaulu/coordinator.py` (data flow)

Read more when the task needs it: the module being changed, its callers and its test in `tests/`;
for bugs also the logs. For security reviews read all related code.

## Where things are (under `custom_components/sahkotaulu/`)

- Meter sources: `sources/` (a new meter brand is one new file there)
- Entities: `sensor.py`, `binary_sensor.py` · setup UI: `config_flow.py`
- Appliance learning: `learn.py`, `appliances.py` (large, search before reading)
- Prices: `price.py`, `spot.py`, `transfer_tariffs.py`, `receipt.py`
- Warnings: `guard.py` (neutral fault, overload)
- Cards: `frontend/sahkotaulu-cards.js` (about 200 kB, never read it whole, search it)
- Texts: `translations/en.json` and `fi.json` (change both)

## Check and release

- `pip install -r requirements_test.txt`, then `ruff check .` and `pytest` (Python 3.14).
- Release: set `version` in `manifest.json`, publish a GitHub release with the matching tag;
  `.github/workflows/release.yml` attaches `sahkotaulu.zip`.
