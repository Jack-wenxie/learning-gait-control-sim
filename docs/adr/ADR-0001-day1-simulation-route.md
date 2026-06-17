# ADR-0001: Day-1 Simulation Route

## Status

Accepted for Day-1.

## Context

The project needs a first checkpoint for RL, imitation learning, locomotion control, and MuJoCo without triggering runtime downloads, GPU setup, or long training.

## Decision

Use the pinned MuJoCo Menagerie Cassie asset and run a deterministic short-horizon imitation-template control smoke. Store metrics, manifest, and golden bounds in the repo.

## Consequences

- Positive: fast CPU verification, concrete locomotion asset, deterministic failure surface.
- Negative: no trained policy and no external human trajectory imitation yet.
- Follow-up: add LocoMuJoCo or MyoSuite trajectory tasks after the Day-1 evidence gate passes.
