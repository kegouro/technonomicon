# Contract

- Input shape is preserved.
- The input array is not mutated.
- Non-near-zero vectors are divided by their norm.
- `preserve` keeps near-zero vectors unchanged; `raise` rejects them.
