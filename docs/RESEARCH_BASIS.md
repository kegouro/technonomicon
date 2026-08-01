# Research basis

This document records design inspiration, not proof that Technikon is effective. Local claims remain hypotheses until benchmarked on the target Yoga and compared against declared baselines.

| Work | Supported idea | Adaptation in Technikon | Not adopted blindly |
|---|---|---|---|
| Lewis et al., **Retrieval-Augmented Generation**, 2020 | External non-parametric knowledge can complement model weights. | Procedures live outside model weights and remain inspectable. | A retrieved item is not treated as correct merely because it was retrieved. |
| Yao et al., **ReAct**, 2022/2023 | Reasoning and tool interaction can be interleaved. | Agents receive bounded tools with typed results. | Natural-language reasoning does not bypass deterministic gates. |
| Schick et al., **Toolformer**, 2023 | Models can learn when tools are useful. | Tool selection is a model-facing extension point. | The core does not depend on self-supervised tool-learning. |
| Zhang et al., **RepoCoder**, EMNLP 2023 | Repository-level generation benefits from relevant code context and iterative retrieval. | Repository profiling and relevant-symbol retrieval precede writes. | Generated text does not become the only retrieval query or authority. |
| Wang et al., **Voyager**, 2023 | A library of executable skills can improve reuse. | Verified procedures are reusable external artifacts. | Successful execution cannot autonomously promote trust. |
| Jiang et al., **FLARE**, 2023 | Retrieval can be triggered adaptively. | Exact and lexical paths precede optional dense retrieval. | Retrieval is not invoked indiscriminately for every request. |
| Liu et al., **Lost in the Middle**, TACL 2024 | Relevant evidence can be underused in long contexts. | Progressive hydration and evidence ordering minimize buried payloads. | Large context windows are not treated as automatic memory. |
| Packer et al., **MemGPT**, 2023 | Memory tiers can separate active context from external storage. | L0–L3 hydration separates compact cards from executable payloads. | Technikon is not an operating-system simulation. |
| Asai et al., **Self-RAG**, ICLR 2024 | Retrieval should be adaptive and relevance should be checked. | Exact/alias lookup precedes heavier retrieval; ambiguity yields explicit non-success. | No requirement for reflection-token training. |
| Sarthi et al., **RAPTOR**, ICLR 2024 | Hierarchical retrieval can preserve multiple abstraction levels. | Procedure cards, contracts, examples, and payloads form explicit levels. | No recursive abstractive tree is adopted before benchmark evidence. |
| Pan et al., **LLMLingua-2**, 2024 | Context compression can reduce prompt cost while preserving task information. | Context budgeting is a replaceable research extension. | Lossy compression never replaces exact contracts or payload hashes. |
| Jin et al., **RAGCache**, 2024 | Reused retrieval context can benefit from caching. | Registry and future prompt-cache adapters are explicit layers. | Cache state cannot become canonical knowledge. |
| Yang et al., **SWE-agent**, NeurIPS 2024 | Agent-computer interfaces materially affect software-agent performance. | Technikon exposes narrow typed operations rather than a giant monolithic prompt. | Tool interface quality does not excuse missing tests or repository awareness. |

## Current evidence boundary

The repository demonstrates that the deterministic foundation can compile, retrieve, render, plan, and apply seed procedures under tests. It does **not** yet demonstrate that local agents are more capable, correct, or token-efficient with Technikon.

The benchmark under `benchmarks/technikon_v1/` is a seed protocol with `claims_allowed=false`. It exists to test the harness, not to support publication claims.
