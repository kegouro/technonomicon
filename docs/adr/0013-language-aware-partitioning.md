# 13. Language-Aware Partitioning and Retrieval

- Status: Accepted
- Date: 2026-08-01

## Context
Full-text search without language partitioning leads to false-positive recipe matches across language boundaries (e.g., applying Python normalization recipes to Rust or TypeScript source files).

## Decision
Implement `LanguageDetector` with strict precedence rules and store derived language/dialect tables in SQLite registry and Aporia index. Enforce compatibility partition filtering before lexical retrieval and utility ranking.

## Consequences
Prevents cross-language recipe mismatch and enables hard filter exclusion for strong language resolutions.
