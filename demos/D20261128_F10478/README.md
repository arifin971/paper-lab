# Synthetic entity-disambiguation demo

Run:
```
python run.py --seed 1 --out results.json
```

This repository creates a synthetic entity-disambiguation dataset with candidate categories and mentions. It compares baseline popularity selection, a context-aware fallback, and a context-disabled control. No local model is called; all data is synthetic.
