# THE WITNESS REMAINS — Publication Vault

This is the central collection point for substantive manuscripts, source copies, publication PDFs, metadata and verification records.

## Important status distinction
The initial candidate register is derived from the existing 9,367-record Complete Works Register. Its entries are discovery leads, not claims that every item is a unique, complete or publication-ready work. Each work must be content-inspected and assessed before being marked ready.

## Structure
- `00_MASTER_CATALOGUE/` — candidate register and verified catalogue.
- `01_GOSPELS_AND_FOUNDATIONAL_WRITINGS/`
- `02_PROPHECIES_AND_PROPHETIC_NARRATIVES/`
- `03_BOOKS_AND_LONG_FORM_NARRATIVES/`
- `04_ESSAYS_AND_SUBSTANTIVE_WRITING/`
- `05_PHILOSOPHY_THEOLOGY_AND_ETHICS/`
- `06_RESEARCH_AND_SCHOLARLY_PUBLICATIONS/`
- `07_FORENSIC_AND_DOCUMENTARY_PUBLICATIONS/`
- `08_HUMANITARIAN_AND_SOCIAL_STUDIES/`
- `09_SERIES_AND_COLLECTIONS/`
- `10_NEAR_COMPLETE_MANUSCRIPTS/`
- `11_WORKS_REQUIRING_DEVELOPMENT/`
- `12_SOURCE_AND_EDITION_HISTORY/`
- `13_ACCESS_FAILURES_AND_RECOVERY_LOG/`
- `14_NEW_WORK_INTAKE/` — staged source copies from automated intake.

## Automated intake
Run **Actions → Publication Vault Intake → Run workflow**, or allow its weekly schedule. It scans configured repositories, stages source files without modifying originals, records SHA-256 values, flags Git LFS pointers, and records whether PDF text extraction is possible. It does not automatically declare works publication-ready or silently rewrite them.

## Preservation rules
Original source repositories are read-only inputs. Staged copies are source-addressed by repository and path. Existing work is not overwritten. PDF exports must be separately verified before being marked publication-ready.

## Current state
The initial candidate register is in `00_MASTER_CATALOGUE/priority_candidate_register.csv`. The automated scanner is installed as a starting intake mechanism. Full content review, duplicate resolution, and verified PDF preparation remain ongoing tasks.
