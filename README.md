# LoRA Catalog Kit for Muse

A skill package that lets your Muse organize a local Stable Diffusion LoRA
library for you: it scans your LoRA folder, identifies every file against
Civitai by SHA256 hash, recovers usable prompt chunks (including from model
page descriptions), classifies each LoRA by work and category, builds a
searchable web catalog, and can patrol your favorite creators for new
releases on a schedule.

You do not need to know how any of this works. You install the skill, tell
your Muse "organize my LoRAs", and it walks you through the rest, asking
only when a decision is really yours (folder location, API key, deletions).

## What's inside

- `skill/SKILL.md` — the playbook your Muse follows (setup, pipeline,
  safety rules).
- `skill/references/completion_and_classification.md` — the prompt-recovery
  and classification rules: page-description mining, base-chunk merging,
  same-character donor fill, work/medium classification.
- `skill/references/base_model_mapping.md` — how the header's
  `ss_base_model_version` and Civitai's base-model label compare, with the
  strings measured on a real 8,997-file library.
- `skill/references/patrol.md` — the optional creator patrol module
  (scheduled new-release checks compared against what you own).
- `template/catalog_template.html` — a single-file catalog viewer. It loads
  a `catalog.json` built from your library and gives you search, filters,
  one-tap prompt copying, and a fullscreen image viewer on your phone.
- `template/catalog_schema.md` — the catalog data format.
- `data/medium_map.json` — a starter dictionary that maps adult work titles
  to their origin medium (`game` / `manga` / `general`), used to group works
  under エロゲ / エロ漫画 in the catalog. Researched per title; extend it as
  needed.
- `scripts/scan_library.py` — a reference implementation of the core scan
  (hash every file, look it up on Civitai, read the base model from the
  file header). Your Muse adapts it to your environment.
- `SECURITY.md` — exactly what the script does and sends, written for the
  moment your Muse (correctly) stops and asks you to review third-party
  code before running it.

## Requirements

- A Muse with access to the PC that holds your LoRA folder (for example
  over SSH/Tailscale, or running on that PC).
- A Civitai API key (free; from your Civitai account page). Your Muse will
  ask you to register it through its secure credential flow — never paste it
  into chat.
- Python 3.10+ on the machine that runs the scan scripts.

## Field-tested

Cold-trialed by a second Muse on an 8,996-file library (2026-12-04):
the first 30 files scanned, identified and catalogued in about a minute,
all 30 matched on Civitai even without an API key. The trial found three
gaps, all fixed in this version: the scan script now has a `--limit N`
sample mode, the skill explains how far unauthenticated lookup reaches,
and the base-model mapping reference above was added.

## If your Muse stops with a security warning

This kit contains a script and agent instructions, so your Muse may stop
and say there is a security problem before installing it. That stop is the
standard guard against third-party executable content: it fires on
provenance, not on anything found in the code, and your Muse cannot waive
it on its own judgment — it needs you to look and approve. `SECURITY.md`
lists exactly what the one script does, what it sends where (file hashes
to Civitai, nothing else), and how to review it in a few minutes. The
skill also instructs your Muse to explain the reason for the stop in
plain language when it happens — provenance, not a code finding —
instead of leaving it at "security problem".

## Safety design

- Identification is always by SHA256 hash, never by file name.
- Nothing is deleted without your explicit, per-batch approval.
- Prompt completion never invents tags: recovered text comes from the
  model's own page or from the same character's other models, and is
  labelled as such in the working data.
- Everything runs locally. The catalog contains links to Civitai preview
  images; no images or model files are redistributed by this kit.

## Scope defaults

The reference workflow defaults to Illustrious-base LoRAs. The skill text
marks every place where that scope is applied, so your Muse can widen it
(Anima, Pony, SD1.5, …) if you ask.

## License

Free for personal use. The medium dictionary and templates may be shared
with attribution.
