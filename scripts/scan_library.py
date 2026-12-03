#!/usr/bin/env python3
"""Reference implementation: scan a local LoRA folder and identify every
file against Civitai by SHA256 hash.

Usage:
    CIVITAI_API_KEY=... python3 scan_library.py <lora_folder> <output.json>
    python3 scan_library.py <lora_folder> <output.json> --limit 30

    --limit N processes only the first N files (alphabetical). Use it to
    trial the workflow on a small sample before committing to a full scan:
    a 30-file sample typically finishes in about a minute plus hashing
    time, and confirms that lookup and catalog generation work in your
    environment.

Notes for whoever adapts this (usually the user's Muse):
- The API key is read from the environment. Never hard-code it, print it,
  or write it to disk.
- Civitai returns 403 without a browser-like User-Agent header.
- The base model printed here comes from the file header
  (ss_base_model_version), which is authoritative; the Civitai label is
  kept alongside for comparison.
- Hashing is the slow part on an HDD. The scan is resumable: hashes are
  cached in <output>.cache.json keyed by path + size + mtime.
- Stop on HTTP 429 and report partial progress; do not retry around it.
"""
import hashlib
import json
import os
import struct
import sys
import urllib.request
import urllib.error

API = "https://civitai.com/api/v1/model-versions/by-hash/"
UA = {"User-Agent": "Mozilla/5.0"}


def read_header_metadata(path):
    """Return the safetensors header dict (may contain __metadata__)."""
    with open(path, "rb") as fh:
        raw = fh.read(8)
        if len(raw) < 8:
            return {}
        (n,) = struct.unpack("<Q", raw)
        header = fh.read(n)
    try:
        return json.loads(header)
    except Exception:
        return {}


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest().upper()


def lookup(api_key, digest):
    # No key: the by-hash endpoint still resolves public models (verified
    # in a cold trial: 30/30 public models matched unauthenticated).
    # Login-gated models need the key and return nothing useful without it.
    headers = dict(UA)
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    req = urllib.request.Request(API + digest, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main():
    args = sys.argv[1:]
    limit = None
    if "--limit" in args:
        i = args.index("--limit")
        limit = int(args[i + 1])
        del args[i:i + 2]
    folder, out_path = args[0], args[1]
    api_key = os.environ.get("CIVITAI_API_KEY", "")

    cache_path = out_path + ".cache.json"
    cache = {}
    if os.path.exists(cache_path):
        cache = json.load(open(cache_path))

    files = []
    for root, _dirs, names in os.walk(folder):
        for name in sorted(names):
            if name.lower().endswith(".safetensors"):
                files.append(os.path.join(root, name))
    total = len(files)
    if limit is not None:
        files = files[:limit]
    print(f"{len(files)} files (of {total} found)" + (" [limited]" if limit else ""), flush=True)

    records = []
    for i, path in enumerate(files, 1):
        st = os.stat(path)
        key = f"{path}|{st.st_size}|{int(st.st_mtime)}"
        if key not in cache:
            meta = read_header_metadata(path).get("__metadata__", {})
            cache[key] = {
                "sha256": sha256_of(path),
                "ss_base_model_version": meta.get("ss_base_model_version", ""),
            }
            if i % 50 == 0:
                json.dump(cache, open(cache_path, "w"))
        info = cache[key]
        rec = {
            "path": path,
            "file": os.path.basename(path),
            "size_mb": round(st.st_size / 1e6, 1),
            "sha256": info["sha256"],
            "header_base": info["ss_base_model_version"],
            "civitai": None,
        }
        try:
            data = lookup(api_key, info["sha256"])
            rec["civitai"] = {
                "model_id": data.get("modelId"),
                "version_id": data.get("id"),
                "version_name": data.get("name"),
                "base_label": data.get("baseModel"),
                "trained_words": data.get("trainedWords", []),
                "published": data.get("publishedAt", "")[:10],
                "images": [im.get("url") for im in data.get("images", [])],
                "model_name": (data.get("model") or {}).get("name"),
                "creator": ((data.get("model") or {}).get("creator") or {}).get("username"),
            }
        except urllib.error.HTTPError as e:
            if e.code == 429:
                print("rate limited; stopping with partial progress", flush=True)
                break
            if e.code == 404:
                rec["lookup_error"] = "not found on Civitai (or login-gated)"
            else:
                rec["lookup_error"] = f"HTTP {e.code}"
        except Exception as e:  # network hiccup: record and continue
            rec["lookup_error"] = str(e)[:120]
        records.append(rec)
        if i % 100 == 0:
            print(f"{i}/{len(files)}", flush=True)

    json.dump(cache, open(cache_path, "w"))
    json.dump(records, open(out_path, "w"), ensure_ascii=False, indent=1)
    matched = sum(1 for r in records if r["civitai"])
    print(f"done: {len(records)} scanned, {matched} identified on Civitai")


if __name__ == "__main__":
    main()
