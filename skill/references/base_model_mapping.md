# Base model mapping: header string vs Civitai label

## The two sources, and what each one proves

A LoRA file carries two independent base-model facts:

- **Header `ss_base_model_version`** (read from the file itself) proves the
  **architecture family**: SDXL, SD 1.5, Anima, and so on. It does **not**
  prove which SDXL base the LoRA was trained on — Illustrious, Pony and
  NoobAI all write SDXL-family strings.
- **Civitai's `baseModel` label** (from the by-hash lookup) names the
  **specific base**: `Illustrious`, `Pony`, `NoobAI XL`, `Animagine XL`,
  and so on. It is a label the uploader chose, so it can be wrong — but
  it is the only source that distinguishes one SDXL base from another.

Use them together in Phase 2: the header decides the family (and
excludes the wrong families up front), the Civitai label decides the
specific base within that family. Never treat a header string as
evidence of a specific base, and never trust a label that contradicts
the header family.

## Observed header strings

Measured on a real library of 8,997 files (SDXL-family library, plus the
Anima files found by the same scan):

| Header `ss_base_model_version` | Family | Notes |
|---|---|---|
| `sdxl_base_v1-0` | SDXL | The common Illustrious value (7,640 of 8,997 files) |
| `sdxl_1.0` | SDXL | Also seen on Illustrious files (355) |
| `sdxl_a1111_compat` | SDXL | A1111-compatible SDXL export (487) |
| `sdxl_base_v0-9` | SDXL | Older SDXL base (276) |
| `sdxl_base_v1.0` | SDXL | Rare spelling variant of `sdxl_base_v1-0` |
| `sdxl_` | SDXL | Truncated/odd value; treat as SDXL, verify against the label |
| `anima` | Anima | Anima files write this literally — exclude under an Illustrious scope |
| (empty) | unknown | 199 files had no value; decide from the Civitai label alone |

## Decision rule

1. If the header says `anima`, the file is Anima — exclude it under the
   default Illustrious scope, regardless of the label.
2. If the header is any `sdxl_*` value, the file is SDXL-family. Take
   the specific base from Civitai's `baseModel` label.
3. If the header is empty, fall back to the Civitai label; if there is
   no label either, mark the record unidentified and do not guess.
4. If the header family and the label disagree (for example header
   `anima` with label `Illustrious`), trust the header and flag the
   record for review — the label is wrong more often than the header.
