# Quote bank

One YAML file of verbatim audience language, shared by `comment-mining` and `competitor-research`. Template: `templates/quote-bank.yaml`.

```yaml
- quote: "my loaves come out flat every single time"
  bucket: pain
  likes: 212
  source_type: comment        # comment | review | reddit | forum | survey | call
  source_url: https://example.com/watch?v=jr11S
```

## Rules
- `quote` is verbatim. Never paraphrase into the bank.
- `source_url` is required. A quote without one is not evidence.
- No usernames, emails or anything that identifies a private person.
- Aim for 25 or more quotes from 3 or more source types before you draw conclusions; `evidence_check.py` enforces this for competitor packs.

## Reading the bank
Group quotes by bucket, then by the job the person is trying to do. The phrases that repeat across source types are the ones to put in headlines.
