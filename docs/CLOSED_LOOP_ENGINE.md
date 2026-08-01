# Closed Loop Engine Architecture

## 1. Overview
Pharos Technikon `0.1.0a5` integrates Repository Awareness, Language Intelligence, Praxis IR, Aporia Memory, and Lattice Scheduler into a closed-loop execution system.

## 2. Integrated Workflow
1. **Repository & Language Resolution**: `RepositoryProfiler` and `LanguageDetector` build repository profiles and resolve target file languages.
2. **Compatibility Partition Search**: `RecipeResolver` and `AporiaIndex` search recipes and memory records within language/dialect partitions before FTS ranking.
3. **Attempt Execution**: `AttemptEngine` steps through the attempt state machine, executing preflight checks, memory lookups, and procedural speculation.
4. **Captive Verification**: `CommandRunner` executes verification checks in captive sub-environments.
5. **Failure Classification & Distillation**: Errors are classified into surface failure codes and distilled into `EvidenceCrystal`s.
6. **Budget Tier Escalation**: `AdaptiveScheduler` manages budget tiers (`B0`, `B1`, `B3`, `B4`). Unresolvable decisions escalate to `MODEL_REQUIRED`.
