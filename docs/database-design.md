# Orchid Florist: Production Database Design (PostgreSQL)

## Source status

The authoritative schema is the supplied **Orchid Florist: Production Database Design (PostgreSQL), Version 3** specification defining 40 tables in 10 bounded contexts.

This repository copy previously contained only a placeholder. Before launch, replace this file with the complete source document, including:

- Section 1: domain overview and assumptions
- Section 2: complete Mermaid ERD
- Section 3: all 40 per-table specifications
- Section 4: access patterns and indexes
- Section 5: triggers, jobs and retention
- Section 6: legacy products migration
- Section 7: open decisions

The implementation and verification checklist must be checked against that complete file. Do not infer missing CHECKs, indexes, foreign keys or cardinality rules from models alone.

## Implemented source of truth used in this workspace

Until the complete file is restored, the implementation uses the table names, columns and constraints supplied in the implementation prompt. Any mismatch must be resolved by the complete source document, not by silently changing the models.

See `docs/DATABASE_VERIFICATION.md` for the table and rule checklist.
