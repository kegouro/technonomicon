# Project charter

## Purpose

Pharos Technikon externalizes reusable software procedures so that small local models can select known, inspectable operations instead of regenerating them from scratch. It is the first AI/LLM systems division of Pharos Project and the home for future local-agent knowledge, retrieval, verification, and scientific capability infrastructure.

## Initial domain

The first domain is scientific Python and local-agent infrastructure. Future adapters may serve AFM/SPM analysis, SPMKit, KegOS system operations, physics, and defensive security without contaminating the general core.

## Primary research question

Does typed procedural retrieval plus repository-aware structural application improve correctness, token efficiency, and repeatability over free generation for constrained local coding agents on edge hardware?

## Non-goals for the first repository

- universal code synthesis;
- automatic trust promotion;
- unconstrained self-modification;
- a generic vector database product;
- a multi-agent orchestration framework;
- repository-wide refactoring;
- replacing domain tests or human scientific review.

## Success criteria

The initial milestone is reached when the system can rebuild its registry, retrieve a compatible procedure, render safe parameters, generate a hash-bound plan, apply an idempotent Python edit in a workspace, rollback or refuse on failure, and emit evidence-bearing results.
