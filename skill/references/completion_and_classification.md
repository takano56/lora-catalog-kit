# Completion and classification rules

Most LoRA pages do not provide copy-ready prompts. These passes recover
what exists, in this order, and stop when a record is usable. The golden
rule: **never invent a tag.** Every added tag must trace to the model's
own page or to the same character's documentation.

## 1. Copy options from trained words

Trained words arrive as chunks (comma-separated tag groups). Build:

- Base option: `<lora:<file stem>:0.8>, ` + the character chunk.
- Outfit options: the base text with one outfit chunk appended, one
  option per outfit chunk. Label each option with the outfit name when
  it can be derived from the chunk's clothing tags (map common tags to
  the user's language names where a catalog of names exists); otherwise
  keep a short tag-derived label rather than guessing a fancy name.
- Style chunks (`anime screencap,` / `anime coloring,`) are never part of
  an option.

## 2. Base-merge rule

Some creators split the character into a trigger-only chunk followed by
appearance-only chunks (hair, eyes, face, body features — no clothing).
Treat the trigger chunk plus any following appearance-only chunks as a
single base. A chunk containing clothing items ends the appearance run.
This matters: without the merge, the base option is a bare trigger word
that generates nothing recognizable.

## 3. Page-description mining

When trained words are missing or trigger-only, fetch the model
description and look for prompt text:

- Plain prompt lines: lines of comma-separated Danbooru-style tags,
  usually near "prompt" / "trigger" wording.
- Structured formats used by prolific creators, for example sections
  headed `Trigger Word:`, `Main:`, `Official Costume:`,
  `Race Costume (Support Card):`, or a `Base trigger:` line followed by
  outfit heading lines. For these, the base is the trigger plus the
  Main/common-appearance tags; each costume section becomes an outfit
  option.
- Multi-character models: when the page documents several characters,
  build per-character base and outfit options instead of one mixed line.

Expect roughly a third of trigger-only records to be recoverable this
way. The rest genuinely have no prompts on their pages (prose or empty
descriptions) — leave them for the donor pass.

## 4. Donor fill

For a record that is still trigger-only after mining:

- Find other records of the same character (same normalized character
  name) that do have appearance tags.
- Copy the appearance tags into the stuck record's base. Documented tags
  only; the donor must be the same character, not merely the same work.
- Separately, outfit options may be donated by the same character's
  record with the most outfit chunks, appended to the filled base.
- Mark donor-filled records in the working data so the user (or a later
  audit) can tell recovered text from page-original text.

Concept and pose LoRAs have no character appearance by design. If the
record's category is concept, skip donor fill.

## 5. Category

From Civitai's category tags on the model: character, concept, clothing,
poses/tools as object, otherwise other. Keep the mapping in one place in
your build script so it can be audited.

## 6. Work and medium classification

- First source: the user's own prompt-library folder structure, when one
  exists (work folders per creator). A file's folder is the user's own
  classification and beats inference.
- Second: franchise patterns in the model name, tags and description.
- Adult works are grouped by **origin medium**: a work that started as a
  game groups under エロゲ, one that started as a manga under エロ漫画,
  regardless of later adaptations. `data/medium_map.json` ships 286
  researched titles (values `game` / `manga` / `general`). For titles not
  in the dictionary, research the individual title (official site,
  Wikipedia, retailer listings) before assigning; when the origin cannot
  be established, leave the work ungrouped rather than guessing.
- Concept-category records group under コンセプト regardless of work.
- The catalog therefore exposes a two-level filter: the group
  （エロゲ / エロ漫画 / コンセプト / a standalone work title / その他）, then
  the individual title inside a group.
- Standalone mascot or voice-synth characters take their project or
  product name as the work (for example a TTS product name, or a regional
  character project name), not the character's own name.
- After any automated pass, audit a sample by hand: implication rules
  (tag → work) misfire. Apply implication rules only at high consistency
  (for example ≥80% agreement across ≥3 records) and re-check the
  affected groups afterwards.

## 7. Japanese display names (when the user works in Japanese)

Multi-character LoRAs often label options with romanized code tokens.
Resolve them to Japanese character names from the model description
first, then from the user's own prompt library. A small residue of
unresolvable tokens is acceptable; do not guess readings.
