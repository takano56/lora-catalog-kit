# Creator patrol module

A scheduled job that watches followed creators for new LoRA versions and
reports only the ones the user does not own yet.

## Setup

- Creator list: derive it from the user's catalog build (every creator in
  the library) and let the user trim it. Store it as data, not in the job
  text, so it can grow.
- Owned set: the SHA256 hashes from the library scan, plus a seen-set of
  version ids already reported, both persisted between runs.
- Schedule: twice daily at user-chosen times is a good default. Stagger
  by a few minutes if other agents run on the hour.
- Scope: the same base-model scope as the catalog (default Illustrious).

## Each run

1. For every followed creator, page through their models and collect
   versions published since the last run (keep a watermark; also accept
   versions whose ids are simply absent from the seen-set, to survive
   watermark gaps).
2. Fetch listings **both authenticated and unauthenticated, and merge**.
   Authenticated-only listings miss some models (observed with Blue
   Archive models); unauthenticated-only listings miss login-gated ones.
   Fetch the unauthenticated listing with and without `nsfw=true`.
3. Filter to in-scope versions (check the base model; when a download is
   contemplated, verify from the file header, not the label).
4. Compare each candidate's published SHA256 against the owned set.
   Owned means skip, even if the file was renamed locally.
5. Update the seen-set with everything examined, owned or not, so a
   version is never reported twice.

## Reporting

- Silent when there is nothing new. No "all clear" messages.
- Each new item: the model's top preview image, name, creator, version,
  file size in MB, and a link to the model page (prefer the
  `civitai.red` mirror form of the URL when the user prefers it).
- Report early-access status when it can be determined (resolve the
  download URL: a signed CDN location means downloadable; a redirect to
  the model page means blocked). Never download as part of the patrol
  unless the user has explicitly made downloads part of the job.
- If a creator's listing fails or times out, note it in the run log and
  defer that creator to the next run rather than failing the whole run.
- On 429 / rate limiting, stop the run, keep partial progress, and say so
  in the next report. Do not retry around a rate limit.

## Maintenance

- When the user downloads a reported item, its hash joins the owned set
  at the next library rescan; the seen-set already prevents re-reporting.
- When a creator is added to or removed from the library, refresh the
  creator list from the catalog data.
