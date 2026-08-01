# Attempt State Machine

## 1. Overview
`AttemptEngine` governs execution via an append-only event log. Each transition generates an `AttemptEvent` and updates `AttemptSnapshot` deterministically.

## 2. State Machine Diagram
```text
[NEW] -> [PROFILED] -> [LANGUAGE_RESOLVED] -> [PREFLIGHTED] -> [MEMORY_MATCHED] -> [PLANNED] -> [DRY_RUN] -> [VERIFYING] -> [VERIFIED]
                                    |                 |               |               |            |
                                    v                 v               v               v            v
                                 [FAILED]          [FAILED]        [FAILED]        [FAILED]     [FAILED]
                                    |
                                    v
                               [DISTILLED] -> [DECISION_REQUIRED] -> [ABSTAINED]
```

## 3. Explicit Prohibited Transitions
- `NEW -> VERIFIED` (Bypassing profiling, planning, and verification)
- `FAILED -> VERIFIED` (Bypassing repair and re-verification)
- `MODEL_REQUIRED -> simulated execution` (Model requirement cannot be faked)
- `ABSTAINED -> apply` (Abstained state is terminal for current attempt)
