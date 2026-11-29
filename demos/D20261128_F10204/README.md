# Synthetic provenance-verification demo

Run:
```
python run.py --seed 1 --out results.json
```

Expected results:
- baseline (accept-all 3-agent chain): accepted_total=72, accepted_supported=24, accepted_unsupported=48, unsupported_rate=0.6666667, supported_rate=0.3333333
- method (source-aware provenance): accepted_total=24, accepted_supported=24, accepted_unsupported=0, unsupported_rate=0.0, supported_rate=1.0
- control (provenance erased): accepted_total=72, accepted_supported=24, accepted_unsupported=48, unsupported_rate=0.6666667, supported_rate=0.3333333
