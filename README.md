# Paper Lab

Small, honest tests of ideas from new AI research papers, run on modest hardware with small local models.

Reading a paper is one thing. Seeing whether its main idea still holds on a CPU, a small GPU or a small language model is
another. Each folder in `demos/` takes one claim from one paper, tests it in a few hours, and reports what happened -
including when the result did **not** match the paper.

## What each demo contains
```
demos/<demo_id>/
  README.md          the paper's claim, what was tested, hardware, results table, what did not match, limits, how to run
  run.py             python run.py --seed N --out results.json
  tests/             tests for the demo
  results.json       the numbers from the run (every number in the README comes from this file)
  chart.png          result chart
  requirements.txt   pinned packages
```

## How to read the results
- **L1 - concept demo:** shows the mechanism on toy or synthetic data.
- **L2 - small-scale test:** tests one claim on small models or small hardware.
- No demo here claims to reproduce a paper. Results at small scale can differ from the paper, and that is part of the point.

## Rules this repo follows
- Data is synthetic or public. Examples use generic settings ("an enterprise", "a telecom operator").
- Independent code. Each demo credits and links the original paper; the paper's text and figures are not copied.
- Every demo runs twice with different seeds, and the README reports both.

## License
MIT, unless a demo folder says otherwise.
