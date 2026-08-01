# Security model

## Trust boundaries

Untrusted inputs include:

- recipe packages;
- templates;
- manifest text;
- target repositories;
- model-generated intents and parameters;
- validator output;
- cached indexes.

## Current controls

- strict schemas reject unknown fields;
- package compilation never imports recipe code;
- payload hashes are computed before indexing;
- parameters use allowlisted semantic kinds;
- paths are resolved under an explicit workspace;
- plans bind to target hashes;
- templates cannot introduce undeclared placeholders;
- Python output is parsed before write;
- The bounded editor preserves existing source text and appends validated module members;
- duplicate symbols are rejected unless the generated AST is identical;
- dry-run never persists;
- application uses atomic replacement;
- network access is unnecessary.

## Threats still requiring future hardening

- sandboxing custom validators;
- dependency confusion during environment setup;
- maliciously large packages and decompression bombs;
- Unicode confusables in identifiers;
- repository symlink races between plan and apply;
- hostile formatter/test executables;
- denial of service through pathological CST input;
- supply-chain signing and trusted recipe channels.

## Forbidden operations for agents

`sudo`, `su`, destructive deletion, raw disk writes, writes outside the workspace, credential access, Git publication and Git history rewriting.
