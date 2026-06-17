# Benchmark Spec

## Name

Cassie deterministic imitation-template smoke.

## Command

```powershell
.\scripts\generate_baseline.ps1
.\scripts\verify.ps1 -ExpectBadInputFail
```

## Inputs

- MuJoCo Menagerie Cassie scene XML
- deterministic sinusoidal imitation control template

## Outputs

- `artifacts/baseline_metrics.json`
- `artifacts/manifest.json`
- `tests/golden/cassie_smoke_expected.json`
