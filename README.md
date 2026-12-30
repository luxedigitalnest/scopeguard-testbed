# ScopeGuard

**Permission decisions, made reproducible.**

ScopeGuard is an open, dependency-free local testbed for proposed agent actions. It checks fictional requests against a scope record, expiration, action permissions, replay rules and a unit budget. It does not execute tools, access accounts, handle private data, or transact.

## Inspect the evidence

- [Read-only browser demo](https://luxedigitalnest.github.io/scopeguard-testbed/) — static evidence view generated from the seven-case synthetic fixture.
- [Fixture report](fixture-report.json) — expected and observed decisions, seven digest-linked receipts, and remaining simulated budget.
- [Implementation](scopeguard.py) and [unit tests](test_scopeguard.py).
- [Desktop preview](demo-1280.png) and [mobile preview](demo-390.png).

All work runs locally with Python 3.10+ and the standard library. No service credentials, model API, network access or paid compute are required.

## Reproduce

```bash
python -m unittest -v
python scopeguard.py
python render_demo.py
```

Open `index.html` in a browser after generating it. The 19 unit tests cover allowed and denied actions, actor/resource mismatch, expiry boundaries, duplicate requests, budget limits, strict input typing, non-consumption on denied requests, and receipt-chain integrity. The included fixture has seven expected decisions and validates the receipt chain.

## Architecture

1. A fixture supplies a scoped authorization record.
2. A deterministic evaluator checks schema, actor, resource, action, expiry, replay and budget.
3. Each decision emits a canonical SHA-256 request digest and a hash-linked receipt.
4. The static evidence view presents expected versus observed results, without raw request bodies.

The scope is synthetic, and the evaluator is not an authenticated policy service. Digest-linked receipts detect accidental modification or reordering relative to a trusted checkpoint; they are not signatures, authenticated timestamps, or protection against a party rewriting the entire chain. Hashing low-entropy inputs does not guarantee privacy. No production security, real-world agent compatibility, or independent certification is claimed.

## Next milestones

- Portable request/authorization fixture schema and expanded negative and positive test coverage.
- Local mock tool runner with independent decision and execution observers; evaluate two open agent adapters without executing remote actions.
- Versioned fixture corpus, reproducible baseline, evidence export, and limitations.

Built by LuxeDigitalNest as an original local proof of concept for open agent safety and QA. This is a separate project from the LDN QA Evidence Workbench and OrderOps Sandbox.

## License

MIT. See [LICENSE](LICENSE).
