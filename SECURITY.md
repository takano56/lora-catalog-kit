# Security notes — read this if your Muse stops

This kit contains executable content: one Python script and a skill that
instructs an AI agent. Agent runtimes (Muse included) automatically stop
when asked to run or adopt third-party executable content whose origin the
user has not personally acknowledged. **That stop is expected. It is not a
finding of malicious code** — the runtime cannot make an exception on its
own judgment, so it asks you, the owner, to look and decide. This file
exists so you can do that quickly.

## Why the stop message is vague

This class of stop usually comes with no specific reason — sometimes the
agent itself is not told one. That is a property of the guard, not a sign
that something in this kit was singled out: the same stop fires for any
downloaded script or skill, however harmless. The skill in this kit
instructs your Muse to explain this to you when the stop happens
(provenance, not content; what the kit sends; what your approval means),
instead of leaving it at "security problem". If yours did not, this file
is that explanation.

## What is in the kit

- `scripts/scan_library.py` — the only executable code (one file, ~190
  lines, no dependencies beyond the Python standard library).
- `skill/` — Markdown playbooks your Muse reads.
- `template/catalog_template.html` — a single-file viewer; its only
  network action is loading the `catalog.json` file next to it.
- `template/catalog_schema.md`, `data/medium_map.json` — data and docs.
- No binaries, no installers, no obfuscated code, nothing that runs on
  download or on opening the folder.

## What the scan script does, exactly

- Walks the LoRA folder you point it at, **read-only**. It never deletes,
  moves, renames or modifies a LoRA file.
- For each `.safetensors` file it reads the header metadata and computes
  the file's SHA256 hash.
- It sends **only the 64-character hash** to one address:
  `https://civitai.com/api/v1/model-versions/by-hash/<hash>` — Civitai's
  public lookup endpoint — and records the model information that comes
  back (creator, name, trained words, preview image URL).
- If you set the `CIVITAI_API_KEY` environment variable, the key is sent
  as a Bearer header **to civitai.com only**, so login-gated models also
  resolve. The script never prints the key, never writes it to disk, and
  works without one for public models.
- It writes two JSON files at the output path you choose: the scan result
  and a hash cache (path + size + mtime) so a re-run is fast. File names
  and paths stay in that local output; they are never transmitted.
- No other network destinations. No shell commands, no subprocesses, no
  downloads of code or models.

## What the skill asks your Muse to do

- Set up conversationally, asking you only for real decisions.
- Optional scheduled patrol and optional downloads **only if you ask for
  them**; downloads are verified against the published SHA256 before
  anything is filed.
- Deletions are never performed without your explicit approval for that
  exact batch.

## How to review before you approve

1. Read `scripts/scan_library.py` — it is short and commented.
2. Search the whole kit for `http` — the only external site is
   civitai.com (plus preview-image links in the finished catalog).
3. Run the trial first: `scan_library.py <folder> <out.json> --limit 30`
   scans only 30 files, so you can watch exactly what it does.
4. Compare your download with the GitHub release: the release page lists
   the zip's SHA256 digest, and the zip's contents are identical to this
   repository.
