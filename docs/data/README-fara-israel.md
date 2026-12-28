# Israel-related FARA snapshot

`fara-israel.json` is produced by `python3 scripts/update_fara_israel.py` from DOJ's public FARA bulk CSV archives. The scheduled GitHub Actions workflow refreshes it daily and can also be run manually. The `generated_utc` field is collection time, not a guarantee of source freshness.

The dataset contains registrants with at least one foreign principal whose country/location represented is exactly `ISRAEL`. It retains active and terminated relationships. Country alone does not establish that a principal represents the Israeli government. The document index contains only documents explicitly tagged `ISRAEL`; filings with blank or other country tags are excluded, so it is not a complete filing history. Registrant status and relationship status are separate.

Source: https://efile.fara.gov/ords/fara/r/fara_ws/api/fara-api
