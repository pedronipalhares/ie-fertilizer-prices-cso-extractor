# Ireland · Fertilizer prices CSO

Crops and inputs · Python data pipeline for equity research

**Research use** — Compare like periods within the crop year. Track revisions separately from new observations when assessing volumes, input costs and producer returns.

**Sources** — `ws.cso.ie`

## Run locally

Use Python 3.11 from the repository root.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest -v
```

No API key is configured for this source.

```sh
python run.py --check
python run.py
```

The first command prints the download plan without making requests. The second runs `ie_fertilizer_prices_cso.py`. It checks for populated files and reports how many were written. A first run may need to backfill historical data.

## Output

Tables go to `datasets/` and maps to `assets/`. The list below includes selected columns where available. Some files depend on source coverage.

- `IE_FERTILIZER_PRICES_CSO.csv`

## Reproducibility

Review the [source code](extractors/ie_fertilizer_prices_cso.py) for transformations and the [download plan](source.json) for required files. Preserve a dated local copy when comparing vintages. Source revisions can change prior periods. Generated files, caches and credentials are excluded from Git. Check the provider’s terms before redistributing data.

[Explore the research data portfolio](https://github.com/pedronipalhares/equity-research-data)
