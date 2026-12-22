# Aura Berry

Aura Berry is the declarative capability and task registry for Aura XLSL.
It is not itself an autonomous runtime or evidence of human-equivalent cognition.

- `levels/`: 26 staged definitions (human 1–20, quantum 21–23, matrix 24–26).
- `modules/`: XLSL, NeoMind, Embeddings manifests.
- `tasks/`: JSON task templates and score rewards.
- `subAIs/`: three declarative sub-agent profiles.
- `integrations/google_books.py`: optional Google Books adapter with zero-quota detection.

## Validate

```sh
python -m pip install -r aura_berry/requirements.txt
python aura_berry/validate.py
python -m unittest discover -s aura_berry/tests -v
```

The .berry and .module files are YAML data parsed with `yaml.safe_load`, never executable code.
Evolution criteria are eligibility thresholds only; a future runtime must implement
authorization, reward accounting, dependency resolution, persistence, audit logs,
and human approval for privileged operations.

## Google Books quota incident

The reported error identifies `quota_limit_value: "0"` and
`defaultPerDayPerProject` for `books.googleapis.com`. This is a project quota
configuration block, not ordinary traffic exhaustion. The client raises
`GoogleBooksQuotaDisabled` immediately and does not retry. Temporary 429 errors
without the zero-quota marker receive bounded retries.

Check the quota for Google Cloud project `624717413613`:
https://console.cloud.google.com/apis/api/books.googleapis.com/quotas

This adapter is optional and must not block spreadsheet parsing or XLSL
operations. No credentials are committed. Configure `GOOGLE_BOOKS_API_KEY`
only through the deployment secret manager if needed. An API key cannot
override a daily quota configured as zero.
