# Webhook signature verification for identity verification callbacks

Verify that an identity verification callback really came from your provider, and that it is not a replay.

## Why this exists

Verification results often arrive by webhook: approved, rejected, manual review. If that endpoint trusts the body, anyone who finds the URL can approve themselves. The standard defence is a signature header that carries a timestamp and an HMAC of the timestamp and the raw body. This is that check, with a replay window and a constant-time compare, plus the matching signer for tests.

## How it works

- The header looks like `t=1700000000,v1=<hex>` and may carry several `v1` values, which is how secret rotation works.
- The signed string is the timestamp, a dot and the raw request body, with HMAC-SHA256 and your shared secret.
- The signature is compared in constant time, and the timestamp has to be within the tolerance window (300 seconds by default).
- `sign_payload` produces the same header, so you can write tests and local fixtures against it.

## Try it

Needs Python 3.8 or newer and nothing else. From the repository folder:

```bash
cd idv-webhook-signature-verifier
python -m unittest discover -s tests
```

## Example

```python
from webhook import verify_signature

result = verify_signature(
    '{"event":"verification.approved","id":"evt_123"}',
    'whsec_test_secret',
    't=1700000000,v1=849576c5df7ea672b19d61d2d27cded50ebb36809fb4ace31f4f7edb3c861139',
    1700000100,
)
print(result)
```

Result:

```json
{
  "valid": true,
  "reason": null,
  "timestamp": 1700000000
}
```

Or from the command line:

```bash
python -m webhook '{"event":"verification.approved","id":"evt_123"}' 'whsec_test_secret' 't=1700000000,v1=849576c5df7ea672b19d61d2d27cded50ebb36809fb4ace31f4f7edb3c861139' 1700000100
```

## What it does not do

- Verify the raw bytes of the body, before any JSON parsing or re-serialising.
- This format is a common convention. Check what your provider actually signs, since schemes differ.
- Replay inside the tolerance window is still possible. Track event ids if that matters to you.

---

## Production use

Verification events like these come out of the identity step itself. FaceOnLive's SDKs run document recognition, liveness and face recognition on-premise, so you decide what gets sent and where.

[FaceOnLive](https://faceonlive.com) · [GitHub](https://github.com/FaceOnLive)

## Contributing

There are no test dependencies. Run `python -m unittest discover -s tests`; the cases are data in `tests/cases.json`, so adding one is a few lines of JSON.

## License

MIT, see [LICENSE](LICENSE).
