# MVP evaluation — measured locally

## Automated testing
24 tests passed in the final verified run (including the UI and fresh-process restart), 1 third-party pytest deprecation warning. See test_results.txt.

## Synthetic benchmark
```
Workflows: 10 completed: 10 mean seconds: 0.277
Actions: 14 meetings: 2 paid API calls: 0
```

- Lead relevance: synthetic industry coverage is by dataset construction; no independently labeled live leads evaluated.
- Contact verification accuracy: not measured (fictional or operator-supplied records are not verified).
- Response classification: all six hand-authored expected test utterances passed; this is a small unit test, not a generalization estimate.
- Workflow success rate: measured against 10 synthetic workflows in benchmark.csv. Completion may mean rejection, opt-out, or escalation rather than a conversion.
- Processing time: actual local wall time; excludes human waiting and real external integrations. Results are machine-specific.
- API cost: zero paid LLM and external action API calls in benchmark; optional LLM not evaluated.
- Conversion/profit: simulated, not actual SWES business outcomes.
