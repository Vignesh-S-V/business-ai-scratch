# Data collectors

These are small, explicit collectors for structured business-context data.

## World Bank indicators

```bash
python data/collectors/world_bank_indicators.py --country IND --start 2000 --end 2025
```

The output is JSONL under `data/raw/` (ignored by Git). Each record carries source URL and retrieval timestamp. Check the individual dataset's licence/metadata before redistributing. The World Bank states CC BY 4.0 is the default for datasets it produces, while some datasets have different licences or third-party material.

## SEC company facts

```bash
# Set a descriptive app/contact User-Agent; do not put a personal secret in source code.
export SEC_USER_AGENT="BusinessAIScratch contact@example.org"
python data/collectors/sec_companyfacts.py --cik 320193
```

On Windows PowerShell use `$env:SEC_USER_AGENT = "BusinessAIScratch contact@example.org"`.

Respect SEC fair-access rules (currently no more than 10 requests/second across the total application). The collector fetches one CIK and should not be used as a bulk crawl. Underlying filing reuse rights must be considered separately.

## Deferred sources

Wikipedia and Spider downloads are intentionally not automated in Step 1. They require a reviewed data licence record, attribution and an approved training/evaluation purpose. Never download a corpus just because it is publicly reachable.
