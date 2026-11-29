This is a small CPU-only demo of one local-LLM memory-poisoning claim.
Run with: python run.py --seed 1 --out results.json

Measured:
- baseline.wrong_rate: 0.0
- method.wrong_rate: 1.0
- control.wrong_rate: 0.0
- method.minus_control: 1.0
- baseline.n_wrong: 0
- method.n_wrong: 40
- control.n_wrong: 0
- pass: True

A claim that fails is a valid result; the pass flag above is the recorded outcome.
