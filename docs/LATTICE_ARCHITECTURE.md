# Pharos Technikon — Lattice Foundation Subsystem Architecture

## Overview
Lattice is the resource governance, budget scheduling, and procedural speculation subsystem of Pharos Technikon (`0.1.0a4`).
It provides hardware profile auto-detection, budget-constrained scheduling (`B0` through `B6`), dry-run speculation over recipe parameter spaces, and task crystallization.

## Budget Tiers (`BudgetTier`)

| Tier | Definition | Model Requirement | 0.1.0a4 Behavior |
|------|------------|-------------------|-------------------|
| **B0** | Pure deterministic matching & execution | No model | Fully executed via AST/recipes |
| **B1** | Lexical retrieval + trusted Aporia memory | No model | Resolved via SQLite FTS5 & Aporia |
| **B2** | Single short model call (<500 tokens) | Model required | Returns `MODEL_REQUIRED` |
| **B3** | Multi-step reasoning / model loop | Model required | Returns `MODEL_REQUIRED` |
| **B4** | Full contextual agent execution | Model required | Returns `MODEL_REQUIRED` |
| **B5** | Unbounded exploration | Model required | Returns `MODEL_REQUIRED` |
| **B6** | High-spec cluster execution | Model required | Returns `MODEL_REQUIRED` |

## Subsystem Components
- `HardwareProfile`: Detects CPU cores, total memory, platform architecture, and Python runtime version.
- `PraxisIR`: Declarative schema for task intents, budget constraints, parameter alternatives, and workspace bounds.
- `AdaptiveScheduler`: Decides execution feasibility based on task budget tier and available hardware resources.
- `ProceduralSpeculator`: Performs dry-run evaluations of recipe parameter spaces without altering codebase state.
- `TaskCrystallizer`: Distills verification outcomes and accepted facts into bounded evidence crystals.
- `LatticeMetrics`: Calculates Verified Capability Density (`VCD`).
