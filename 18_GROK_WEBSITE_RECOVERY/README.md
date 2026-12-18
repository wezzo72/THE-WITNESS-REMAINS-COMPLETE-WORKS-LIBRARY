# The Witness Remains — Grok website recovery checkpoint

**Prepared:** 19 December 2026  
**Purpose:** Preserve the recovered inventory for the 16 November 2026 website export without modifying existing archive material.

## Recovered preservation records

The ChatGPT file library contains:
- `The_Witness_Remains_516_Entry_Archival_Catalogue.pdf`
- `The_Witness_Remains_516_Entry_Master_Catalogue.xlsx`
- A derived CSV register: `516-page-preservation-register.csv`

The master register contains 516 page entries, 14,448 physical PDF pages, and 63,666,507 bytes of PDF content according to the catalogue. The catalogue reports 516/516 SHA-256 comparisons matching and zero failed captures in its manifest. These are figures recorded by the prior preservation catalogue, not a new independent verification performed in this checkpoint.

## Critical distinction

The original source archive named `the-witness-remains-every-page-16-november-2026.zip` (58,068,239 bytes) is identified by the catalogue but was **not present in the available ChatGPT Library search**. The catalogue and spreadsheet are available; the 516 underlying PDF binaries were not recovered by this checkpoint.

The public Grok website could not be retrieved through the available web access during this checkpoint. Therefore no claim is made that new PDFs have been exported from the live website or that the 516 original PDFs have been uploaded here.

## Preservation instructions

1. Retain the original catalogue and spreadsheet unchanged.
2. Retain this register as a recovery finding aid.
3. Recover the original ZIP from any iPhone Files, Downloads, iCloud Drive, Google Drive, email attachment, or previous ChatGPT conversation where it may have been saved.
4. When recovered, extract the ZIP and verify every file using `sha256sum -c HASHES.sha256` against the supplied manifest.
5. Upload the original ZIP and extracted PDFs as a separate additive collection. Never overwrite existing archive files.

**Preservation first. Examination second. Conclusion last.**
