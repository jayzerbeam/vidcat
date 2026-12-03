# VidCat — Coalesced Code Audit Findings

**Prepared:** 6 November 2026  
**Source reports:** four `feb18b4-code-audit_*` reports in `.plans/`  
**Companion artifact:** `.plans/feb18b4-code-audit_comparison.html` (interactive coverage matrix and dashboard)  
**Scope:** `vidcat.pyw` and its runtime tree — `browser/`, `browser/ui/`, `ui/`, and `util/`; `thumbnailer.py`, `globtag.py`, build files, and existing documentation are excluded.  
**Status:** synthesis of the four reports, not an independent source review. Locations, diagnoses, and line numbers are as reported; no source code was re-inspected to adjudicate them.

## Scope and method

This report merges the findings from the four audits into one normalized inventory. Findings that described the same defect were merged; findings that bundled several distinct defects were split. The result is **61 distinct issues** from **67 raw finding bullets**. The merge is deliberately conservative: a general warning in an audit's evaluation is marked as a partial mention, not as a finding.

### Audit key

| Key | Report | Raw HIGH / MEDIUM / LOW | Normalized full coverage | Unique findings |
|---|---|---:|---:|---:|
| G | Gem4Argon (`feb18b4-code-audit_gem4argon.md`) | 5 / 8 / 4 | 32 / 61 | 11 |
| M | GLM 5.3 (`feb18b4-code-audit_glm5.3.md`) | 4 / 8 / 8 | 25 / 61 | 5 |
| F | GLM 5.3 Flash (`feb18b4-code-audit_glm5.3flash.md`) | 1 / 5 / 5 | 19 / 61 | 3 |
| D | DeepSeek 4.1 Flash (`feb18b4-code-audit_deepseek4.1flash.md`) | 6 / 8 / 5 | 33 / 61 | 12 |

Within finding notes, **G** = Gem4Argon, **M** = GLM 5.3, **F** = GLM 5.3 Flash, and **D** = DeepSeek 4.1 Flash. GLM 5.3's four raw HIGH labels cover three themes: HI-1 and HI-1b are two labels for the same filtering problem.

### Severity rule

The source reports often assign different severities to the same issue. This report uses one coalesced severity:

- If at least two audits assigned the same severity, the **highest severity with at least two votes** wins.
- If no severity has two votes, the **highest severity assigned by any reporter** is used.
- A single-source finding keeps the severity assigned by its only reporter.

Every finding shows the original per-audit labels and finding IDs, so the rule can be audited. The normalized HIGH count is larger than any individual report's raw HIGH count because one raw HIGH bullet can describe several distinct defects.

## Summary

**Coalesced severities:** 20 HIGH · 25 MEDIUM · 14 LOW · 2 evaluation-only observations.

No report assigned a **CRITICAL** severity, so this merged set has no CRITICAL findings. That does not mean there are no security or data-loss issues; the config, sidecar, and threading findings below are the closest equivalents and should be treated seriously.

**Consensus:** 5 issues were reported by all four audits; 12 by exactly three, 11 by exactly two, and 31 by only one. The union is much larger than any individual report.

### Coverage by audit

| Audit | Raw H/M/L | Full normalized | Partial | Unique only | Missed |
|---|---:|---:|---:|---:|---:|
| Gem4Argon | 5 / 8 / 4 (17) | 32 | 3 | 11 | 26 |
| GLM 5.3 | 4 / 8 / 8 (20) | 25 | 4 | 5 | 32 |
| GLM 5.3 Flash | 1 / 5 / 5 (11) | 19 | 3 | 3 | 39 |
| DeepSeek 4.1 Flash | 6 / 8 / 5 (19) | 33 | 4 | 12 | 24 |

### Found by all four

- `FLT-05` — Treeview display strings are used as filter/highlight state
- `VID-01` — VideoThumbnailer.frame_rate is inverted
- `VID-02` — frame_count divides duration by FPS
- `HYG-01` — `message_system.py` is broken and unused
- `HYG-03` — Legacy modules remain unused

### Highest-value single-source findings

These are the strongest reasons the reports do not substitute for one another. Each is reported as a full finding by only one audit and should be verified against source before remediation:

- `CFG-06` — the default trash directory is scanned into the library (D) — adjudicated as not a bug.
- `CFG-01` — a failed config load can later overwrite the file with defaults (D).
- `SES-02` — `apply_for()` clobbers unsaved title/actor/tag edits (G).
- `FLT-09` — the count column sorts lexicographically (M).
- `FMT-03` — `clock_format` leaves microseconds when `decimals=0` (G) — fixed.
- `SES-03` — single-file thumbnail generation is never persisted (D).
- `FLT-12` / `FLT-13` — unvalidated thumbnail inputs and overlapping grid cells (G).
- `DIA-04` — the scrubber blocks the Tk thread and queues stale loads (D).

### What the reports agree is healthy

- Clear layering from entry point through domain services to Tk widgets, with dependencies pointing in the right direction.
- Typed signal/state contracts (`UiState`, `Signal[T]`, `AppActions`) and a thread-safe `UiDispatcher`/`BackgroundJobs` path.
- Restricted unpickling (`_RestrictedUnpickler`) for sidecar data, which is a meaningful security posture for this genre of app.
- The test suite passes (174 tests, reported consistently by two audits), though the static-analysis baseline is not clean.

## Findings

Findings are ordered by coalesced severity, then by theme. Each entry lists the coalesced severity, the original per-audit labels and finding IDs, a reported location, and a suggested fix. `Trace` links back to the normalized comparison matrix. A ✅ after a finding title marks it as fixed in the working tree; the entry's `Status` line records the change. An item marked "not a bug" has been adjudicated as intended behavior by the maintainer; its `Status` line records the disposition.

### HIGH (20 issues)

| ID | Finding | Theme | Reporters |
|---|---|---|---|
| `FLT-01` | Actor filtering fails for mixed-case actor names | Filtering & UI data flow | Gem4Argon, GLM 5.3, GLM 5.3 Flash (partial), DeepSeek 4.1 Flash |
| `FLT-02` | OR filter behaves like AND when actor and tag are both selected | Filtering & UI data flow | Gem4Argon |
| `FLT-03` | Filters are cumulative; previously hidden rows are not reset | Filtering & UI data flow | Gem4Argon, DeepSeek 4.1 Flash |
| `FLT-04` | Empty actor/tag cell splits to [''] ✅ | Filtering & UI data flow | Gem4Argon |
| `FLT-05` | Treeview display strings are used as filter/highlight state ✅ | Filtering & UI data flow | Gem4Argon, GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `FLT-06` | Commas in bulk-entered actor/tag values corrupt matching ✅ | Filtering & UI data flow | Gem4Argon (partial), GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `FLT-08` | Numeric-looking Tk values can break `.split()` ✅ | Filtering & UI data flow | DeepSeek 4.1 Flash |
| `FLT-09` | Count column sorts lexicographically | Filtering & UI data flow | GLM 5.3 |
| `SES-02` | `apply_for()` clobbers unsaved title/actor/tag edits | Session & persistence | Gem4Argon |
| `SES-06` | Malformed thumbnail entries crash UI paths | Session & persistence | DeepSeek 4.1 Flash |
| `CFG-01` | A failed config load can later overwrite the file with defaults | Config & library | GLM 5.3 Flash (partial), DeepSeek 4.1 Flash |
| `CFG-03` | Config save drops unknown and comment keys — not a bug | Config & library | GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `CFG-06` | The default trash directory is scanned into the library — not a bug | Config & library | DeepSeek 4.1 Flash |
| `CFG-07` | Extension matching is case-sensitive ✅ | Config & library | GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `VID-03` | extract_frames computes wrong per-thumbnail frame numbers ✅ | Video processing | Gem4Argon, DeepSeek 4.1 Flash |
| `VID-04` | extract_frames double-applies time_base and initializes seek incorrectly ✅ | Video processing | Gem4Argon |
| `VID-05` | Init probe crashes on None PTS or empty demux ✅ | Video processing | Gem4Argon, GLM 5.3 |
| `VID-06` | `VideoReader.duration` raises TypeError when PTS/time_base is None ✅ | Video processing | Gem4Argon, GLM 5.3 |
| `VID-08` | Container handles leak when setup or extraction fails ✅ | Video processing | Gem4Argon, DeepSeek 4.1 Flash |
| `FMT-03` | `clock_format` leaves microseconds when decimals=0 and seconds is a float ✅ | Formatting | Gem4Argon |

#### FLT-01 — Actor filtering fails for mixed-case actor names

- **Coalesced severity:** HIGH (majority rule, 3 of 3 full reporters)
- **Reported as:** Gem4Argon HIGH (HI01); GLM 5.3 HIGH (HI 1); GLM 5.3 Flash partial mention (Evaluation); DeepSeek 4.1 Flash HIGH (HI-3)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/ui/file_meta_treeview.py:255-282`; `browser/metadata.py:334-341`; `browser/ui/filter_frame.py:72-88`
- **Trace:** matrix ID `F01`; report finding IDs above

**Issue.** G, M and D agree that FilterFrame is built from lowercased counts while stored actors keep their case; the filter comparison is case-sensitive, so selecting a capitalized actor hides matching files. Highlights are case-insensitive. F only warns generally about case and has no filter finding.

**Suggested fix.** Normalize actors/tags consistently at write time or compare case-folded sets in both filter and highlight; preferably filter from an iid-to-metadata map rather than display strings.

#### FLT-02 — OR filter behaves like AND when actor and tag are both selected

- **Coalesced severity:** HIGH (single-source)
- **Reported as:** Gem4Argon HIGH (HI01)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/ui/file_meta_treeview.py:275-278`
- **Trace:** matrix ID `F02`; report finding IDs above

**Issue.** Only G analyzes the OR branch: with both criteria selected, a row is hidden if it lacks a matching actor or lacks a matching tag, so it must match both. No other audit reports this.

**Suggested fix.** In OR mode, keep a row if it matches any selected criterion: `(actors and item_actors & actors) or (tags and item_tags & tags)`; use AND only in AND mode.

#### FLT-03 — Filters are cumulative; previously hidden rows are not reset

- **Coalesced severity:** HIGH (majority rule, 2 of 2 full reporters)
- **Reported as:** Gem4Argon HIGH (HI01); DeepSeek 4.1 Flash HIGH (HI-3)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/ui/file_meta_treeview.py:255-282`
- **Trace:** matrix ID `F03`; report finding IDs above

**Issue.** G and D both note that apply_filters walks only attached rows and never calls unhide_all first, so filter B intersects with filter A until Clear Filters is pressed.

**Suggested fix.** Call `unhide_all()` before applying each filter; a new filter should replace the previous one.

#### FLT-04 — Empty actor/tag cell splits to [''] ✅

- **Coalesced severity:** HIGH (single-source)
- **Reported as:** Gem4Argon HIGH (HI01)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/ui/file_meta_treeview.py:255-282`
- **Trace:** matrix ID `F04`; report finding IDs above

**Issue.** G: `''.split(', ')` yields `['']`, creating a phantom empty entry in set comparisons. No peer corroborates this detail.

**Suggested fix.** Drop empty strings when splitting (`{s for s in value.split(', ') if s}`) or stop parsing display values.

- **Status:** Fixed 2026-11-10 — `_split_cell()` in `browser/ui/file_meta_treeview.py` dropped empty values in both `apply_filters()` and `highlight_by_metadata()`; regression tests added in `tests/browser/ui/test_file_meta_treeview.py`. The display-string parsing was later removed entirely by the `FLT-05` metadata-map refactor (`00e28b0`), which subsumes this fix.

#### FLT-05 — Treeview display strings are used as filter/highlight state ✅

- **Coalesced severity:** HIGH (majority rule, 3 of 4 full reporters)
- **Reported as:** Gem4Argon HIGH (HI01 / Eval); GLM 5.3 HIGH (HI 1b); GLM 5.3 Flash MEDIUM (MED-3); DeepSeek 4.1 Flash HIGH (HI-3)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/ui/file_meta_treeview.py:237-321`; `browser/app.py:171-191`
- **Trace:** matrix ID `F05`; report finding IDs above

**Issue.** All four identify the widget -> string -> parse round-trip (`', '.join` then `split(', ')`). They differ mainly in severity and remedy; M and D explicitly recommend an iid -> metadata map.

**Suggested fix.** Keep an iid-to-(actors,tags) map populated from metadata signals; use the treeview for display only.

- **Status:** Fixed — `FileMetaTreeviewFrame` in `browser/ui/file_meta_treeview.py` now keeps an iid -> (actors, tags) map written in `update_item_cols()` from the stored/staged metadata signals and pruned on removal and tree refresh; `apply_filters()` and `highlight_by_metadata()` read the map, making the treeview cells display-only. The parse helper `_split_cell()` was removed with the parse path. Regression tests added in `tests/browser/ui/test_file_meta_treeview.py`.

#### FLT-06 — Commas in bulk-entered actor/tag values corrupt matching ✅

- **Coalesced severity:** HIGH (majority rule, 2 of 3 full reporters)
- **Reported as:** Gem4Argon partial mention (Evaluation); GLM 5.3 HIGH (HI 1b); GLM 5.3 Flash MEDIUM (MED-3); DeepSeek 4.1 Flash HIGH (HI-3)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/app.py:171-191`; `browser/ui/file_meta_treeview.py:237-321`; `browser/metadata.py:185-214`
- **Trace:** matrix ID `F06`; report finding IDs above

**Issue.** M, F and D note that the bulk-edit path does not strip commas, unlike the per-video editor, so one value becomes two on display and during filtering. G covers the display round-trip but not the comma-specific path.

**Suggested fix.** Strip or reject commas in every actor/tag entry path; store structured lists so commas cannot corrupt the model.

- **Status:** Fixed — `App.edit_metadata()` in `browser/app.py` and `apply_bulk_edit()` in `browser/metadata.py` normalize values with `replace(",", "").strip()` and reject inputs that are empty after stripping; regression test added in `tests/browser/test_metadata.py`.

#### FLT-08 — Numeric-looking Tk values can break `.split()` ✅

- **Coalesced severity:** HIGH (single-source)
- **Reported as:** DeepSeek 4.1 Flash HIGH (HI-3)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/ui/file_meta_treeview.py:255-282`
- **Trace:** matrix ID `F08`; report finding IDs above

**Issue.** D warns that Tk can return numeric-looking cell values as `int`, making `.split()` raise. No other audit mentions this failure mode.

**Suggested fix.** Coerce treeview values to `str` before splitting, or remove display-string parsing entirely.

- **Status:** Fixed — resolved by the `FLT-05` metadata-map refactor: no code reads treeview values back, so Tk's int coercion of numeric-looking cells can no longer reach matching. Covered by `test_filter_and_highlight_tolerate_numeric_looking_names` in `tests/browser/ui/test_file_meta_treeview.py`.

#### FLT-09 — Count column sorts lexicographically

- **Coalesced severity:** HIGH (single-source)
- **Reported as:** GLM 5.3 HIGH (HI 2)
- **Theme:** Filtering & UI data flow
- **Location:** `ui/better_treeview.py:56-66`
- **Trace:** matrix ID `F09`; report finding IDs above

**Issue.** `SortableTreeview` sorts every column as text, so the '#' count column orders 1, 10, 11, 2. Only M reports it.

**Suggested fix.** Use a numeric-aware sort key per column (try int/float coercion) or configure column types.

#### SES-02 — `apply_for()` clobbers unsaved title/actor/tag edits

- **Coalesced severity:** HIGH (single-source)
- **Reported as:** Gem4Argon HIGH (HI02)
- **Theme:** Session & persistence
- **Location:** `browser/session.py:110-120, 155-178`
- **Trace:** matrix ID `S02`; report finding IDs above

**Issue.** G: after single-file thumbnail generation, apply_for merges results and calls `_show()`, overwriting unsaved form fields even when generation returned no metadata. Unique.

**Suggested fix.** Do not call `_show()` from `apply_for()`; update only generated fields, or sync current Tk values into `_metadata` before refreshing.

#### SES-06 — Malformed thumbnail entries crash UI paths

- **Coalesced severity:** HIGH (single-source)
- **Reported as:** DeepSeek 4.1 Flash HIGH (HI-4)
- **Theme:** Session & persistence
- **Location:** `browser/session.py:155-178`; `browser/ui/file_meta_treeview.py:137-145, 237-243`; `browser/ui/video_info_frame.py:75-79`
- **Trace:** matrix ID `S06`; report finding IDs above

**Issue.** D lists bad JPEG bytes and malformed thumbnail tuples as part of the sidecar-schema crash paths. Not separately reported by the others.

**Suggested fix.** Validate thumbnail tuples and decode JPEG bytes defensively; skip bad entries instead of raising.

#### CFG-01 — A failed config load can later overwrite the file with defaults

- **Coalesced severity:** HIGH (single-source)
- **Reported as:** GLM 5.3 Flash partial mention (MED-1); DeepSeek 4.1 Flash HIGH (HI-2)
- **Theme:** Config & library
- **Location:** `browser/config.py:46-70, 76-100`; `browser/app.py:264-266`
- **Trace:** matrix ID `C01`; report finding IDs above

**Issue.** D: `_path` is assigned before JSON parsing; after a parse failure, a later column-toggle save writes defaults over the user's file. D also recommends an atomic temp-file-plus-replace write. F identifies the same save-from-memory risk but not the failed-parse scenario.

**Suggested fix.** Mark config as not loaded when parsing fails and make `save()` a no-op or refuse; preserve the file and write atomically (temp file plus replace).

#### CFG-03 — Config save drops unknown and comment keys — not a bug

- **Coalesced severity:** HIGH (no majority; highest assigned)
- **Reported as:** GLM 5.3 Flash MEDIUM (MED-1); DeepSeek 4.1 Flash HIGH (HI-2)
- **Theme:** Config & library
- **Location:** `browser/config.py:76-100`; `vidcat.cfg.json.sample`
- **Trace:** matrix ID `C03`; report finding IDs above

**Issue.** F: sample `*_comment` keys are discarded on first save. D: unknown/user keys are dropped when defaults are rewritten. Same root cause, different examples.

**Suggested fix.** Preserve unknown keys on save (load raw dict, update known fields) or stop shipping comment keys in the sample.

- **Status:** Not a bug — maintainer adjudication (2026-11-23): intended behavior, no fix planned.

#### CFG-06 — The default trash directory is scanned into the library — not a bug

- **Coalesced severity:** HIGH (single-source)
- **Reported as:** DeepSeek 4.1 Flash HIGH (HI-1)
- **Theme:** Config & library
- **Location:** `browser/library.py:21-23`; `util/file/tree.py:142-143`; `browser/config.py:9`
- **Trace:** matrix ID `C06`; report finding IDs above

**Issue.** D: `.trash` sits inside the scanned tree; trashed files reappear under `.trash` and can be trashed again. Unique and potentially high-impact.

**Suggested fix.** Pass the resolved trash path into `VideoLibrary`/`PathTree` and exclude that subtree; add a trash-then-rescan test.

- **Status:** Not a bug — maintainer adjudication (2026-11-23): intended behavior, no fix planned.

#### CFG-07 — Extension matching is case-sensitive ✅

- **Coalesced severity:** HIGH (majority rule, 2 of 2 full reporters)
- **Reported as:** GLM 5.3 Flash HIGH (HI-1); DeepSeek 4.1 Flash HIGH (HI-6)
- **Theme:** Config & library
- **Location:** `util/file/tree.py:142-143`; `browser/config.py:11-22`; `browser/library.py:21-23`
- **Trace:** matrix ID `C07`; report finding IDs above

**Issue.** F and D: `p.suffix in extensions` hides `CLIP.MP4` / `MOVIE.MKV` when the configured defaults are lowercase. G and M miss it entirely.

**Suggested fix.** Lowercase configured extensions and compare `p.suffix.lower()`; add a mixed-case extension test.

- **Status:** Fixed — `path_extension_filter()` in `util/file/tree.py` normalizes extensions to a lowercased set and compares `p.suffix.lower()`; regression tests added in `tests/util/file/test_tree.py` and `tests/browser/test_library.py`.

#### VID-03 — extract_frames computes wrong per-thumbnail frame numbers ✅

- **Coalesced severity:** HIGH (no majority; highest assigned)
- **Reported as:** Gem4Argon HIGH (HI03); DeepSeek 4.1 Flash MEDIUM (MED-6)
- **Theme:** Video processing
- **Location:** `util/video.py:107-117`
- **Trace:** matrix ID `V03`; report finding IDs above

**Issue.** G and D both derive the correct value from `pts * time_base * rate`; M and F discuss only the unused properties and miss the frameno math.

**Suggested fix.** Compute `round(frame.pts * time_base * rate)`.

- **Status:** Fixed in `62e5077` — `frameno` is now derived from the timestamp, `round(frame.pts * time_base * rate)`, instead of the thumbnail index `frame.pts / interval * rate`, matching the bookmark path's convention. Regression tests in `tests/util/test_video.py`.

#### VID-04 — extract_frames double-applies time_base and initializes seek incorrectly ✅

- **Coalesced severity:** HIGH (single-source)
- **Reported as:** Gem4Argon HIGH (HI03)
- **Theme:** Video processing
- **Location:** `util/video.py:99-107`
- **Trace:** matrix ID `V04`; report finding IDs above

**Issue.** G additionally flags `round(duration * time_base)` double-converting and `seek = 1 * time_base` truncating to zero. No peer reports these details.

**Suggested fix.** Convert time_base once, log `round(duration)`, and initialize `seek` in the same units as demux timestamps.

- **Status:** Fixed in `9066d1d` — the log line derives from the once-converted `duration` (`int(duration * rate)` frames, `round(duration)` seconds) instead of double-applying `time_base` and dividing by the rate, and `seek` starts at demux tick 1 instead of `1 * time_base` (which truncated to 0 for fractional time bases). Regression tests in `tests/util/test_video.py`.

#### VID-05 — Init probe crashes on None PTS or empty demux ✅

- **Coalesced severity:** HIGH (no majority; highest assigned)
- **Reported as:** Gem4Argon HIGH (HI04); GLM 5.3 MEDIUM (MED 8)
- **Theme:** Video processing
- **Location:** `util/video.py:40-43, 83-91, 204-206`
- **Trace:** matrix ID `V05`; report finding IDs above

**Issue.** G and M: the seek-to-end probe lacks the None-PTS fallback used by extract_frames. G adds the StopIteration/no-packet case and cleanup gap; M focuses on `_last_pts=None`.

**Suggested fix.** Extract a shared `_probe_last_pts()` with the `vs.duration` fallback and a `StopIteration` guard; close the container on failure.

- **Status:** Fixed in `6da9c86` — both init probes use `next(demux, None)` and fall back to `vs.duration` when the last packet carries no PTS, so packetless streams no longer raise `StopIteration` and PTS-less containers report real durations. A container reporting neither keeps `_last_pts=None`; guarding `duration` for that case was `VID-06`, since fixed, and the shared-probe dedup is `VID-07`, since fixed in `3744307`. Regression tests in `tests/util/test_video.py`.

#### VID-06 — `VideoReader.duration` raises TypeError when PTS/time_base is None ✅

- **Coalesced severity:** HIGH (no majority; highest assigned)
- **Reported as:** Gem4Argon HIGH (HI04); GLM 5.3 MEDIUM (MED 8)
- **Theme:** Video processing
- **Location:** `util/video.py:204-215`
- **Trace:** matrix ID `V06`; report finding IDs above

**Issue.** Both: the annotation is `float | None`, but the body multiplies unconditionally.

**Suggested fix.** Return `None` when `_last_pts` or `time_base` is `None`, or raise a documented, handled error.

- **Status:** Fixed in `a71aa2b` — `duration` now returns `None` when `_last_pts` or `time_base` is `None`, the exact guard the sibling `VideoThumbnailer.duration` already used. No calling-code changes were needed: `frame_at`'s existing `None` branch goes live (frames decode unclamped) and the scrub UI was already built for the promised contract (`_apply_loaded` annotates `float | None` and degrades to first-frame-shown, seek-bar-disabled rather than an opaque load failure). Regressions in `tests/util/test_video.py` (`DurationlessStream`, `NoTimeBaseStream` doubles). This closes the last open slice of Gem4Argon's HI04 — the probe crash was VID-05, the cleanup VID-08.

#### VID-08 — Container handles leak when setup or extraction fails ✅

- **Coalesced severity:** HIGH (no majority; highest assigned)
- **Reported as:** Gem4Argon HIGH (HI04); DeepSeek 4.1 Flash MEDIUM (MED-5)
- **Theme:** Video processing
- **Location:** `util/video.py:28-43, 77-125, 197-206`
- **Trace:** matrix ID `V08`; report finding IDs above

**Issue.** G: init paths do not close the container on exception. D expands this into a resource-leak finding with Windows file-move consequences.

**Suggested fix.** Use `try/finally` or a small context manager to close every container on setup or extraction failure.

- **Status:** Fixed — `VideoThumbnailer.__init__` and `extract_frames()` in `util/video.py` close the container via `try/finally` on every path, and `VideoReader.__init__` closes before re-raising setup failures while keeping the scrubbing container open on success. Regression tests added in `tests/util/test_video.py`. The crash findings themselves have since been fixed (`VID-05`, `VID-06`).

#### FMT-03 — `clock_format` leaves microseconds when decimals=0 and seconds is a float ✅

- **Coalesced severity:** HIGH (single-source)
- **Reported as:** Gem4Argon HIGH (HI05)
- **Theme:** Formatting
- **Location:** `util/format.py:22-36`; call site `browser/ui/file_meta_treeview.py:243`
- **Trace:** matrix ID `T03`; report finding IDs above

**Issue.** G: `str(timedelta(seconds=125.43))` is `0:02:05.430000`; because decimals=0 never splits on '.', the 50 px Time column shows six microsecond digits. Unique.

**Suggested fix.** When `decimals <= 0`, strip the fractional part (`s.split('.')[0]`).

- **Status:** Fixed in `f4933f0` — `clock_format` now formats arithmetically instead of via `str(timedelta())`: `decimals=0` never emits the fractional part (`125.43` renders `2:05` rather than `02:05.430000`), and the clock uses a media-player shape with a new `omit_zero` flag for the fully padded form. Regression tests in `tests/util/test_format.py`.

### MEDIUM (25 issues)

| ID | Finding | Theme | Reporters |
|---|---|---|---|
| `FLT-12` | Thumbnail interval and height inputs are unvalidated | Filtering & UI data flow | Gem4Argon |
| `FLT-13` | Save button and ThumbGen frame share the same grid cell | Filtering & UI data flow | Gem4Argon |
| `SES-01` | `_show()` assumes a complete metadata schema | Session & persistence | GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `SES-03` | Single-file thumbnail generation is never persisted | Session & persistence | DeepSeek 4.1 Flash |
| `SES-04` | Session save refreshes the UI before the disk write | Session & persistence | Gem4Argon, DeepSeek 4.1 Flash |
| `SES-05` | EditableList accepts duplicate and unnormalized entries | Session & persistence | Gem4Argon, DeepSeek 4.1 Flash (partial) |
| `SES-07` | Unreadable sidecars are hidden and can be overwritten later | Session & persistence | DeepSeek 4.1 Flash |
| `CFG-02` | `vid_player` is dropped when unavailable, then erased on save ✅ | Config & library | GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `CFG-04` | Scalar config types are not validated | Config & library | Gem4Argon, GLM 5.3 |
| `CFG-05` | `VideoLibrary.scan()` appends duplicates on rescan ✅ | Config & library | DeepSeek 4.1 Flash |
| `CFG-09` | aggregate_files performs redundant sidecar filesystem checks | Config & library | Gem4Argon |
| `VID-01` | VideoThumbnailer.frame_rate is inverted ✅ | Video processing | Gem4Argon, GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `VID-02` | frame_count divides duration by FPS ✅ | Video processing | Gem4Argon, GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `VID-07` | Seek-to-end probe is duplicated three times ✅ | Video processing | Gem4Argon (partial), GLM 5.3 |
| `VID-09` | LANCZOS resize runs on the Tk thread during scrubbing ✅ | Video processing | Gem4Argon |
| `FMT-01` | `nice_duration` raises IndexError at 60+ hours ✅ | Formatting | Gem4Argon, GLM 5.3, DeepSeek 4.1 Flash |
| `FMT-02` | `nice_duration` has other unguarded edge cases ✅ | Formatting | Gem4Argon, DeepSeek 4.1 Flash |
| `LNCH-01` | `reveal()` opens the file instead of showing it in the file manager ✅ | Launcher | Gem4Argon, GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `LNCH-02` | `play()` blocks the UI and uses non-portable `os.spawnv` quoting | Launcher | Gem4Argon |
| `DIA-01` | Diagnostics are print-only and invisible in a .pyw app | Diagnostics & threading | GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `DIA-03` | Bulk metadata edits and trash moves run on the Tk thread | Diagnostics & threading | DeepSeek 4.1 Flash |
| `DIA-04` | Scrubber blocks up to two seconds and queues stale loads | Diagnostics & threading | DeepSeek 4.1 Flash |
| `HYG-01` | `message_system.py` is broken and unused ✅ | Dead code & hygiene | Gem4Argon, GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `HYG-02` | `FileTreeviewFrame.unhide()` is broken | Dead code & hygiene | Gem4Argon, GLM 5.3, GLM 5.3 Flash (partial), DeepSeek 4.1 Flash |
| `HYG-04` | `MagicSidecar` repeats platform matching and dead hasattr guards | Dead code & hygiene | Gem4Argon, GLM 5.3 |

#### FLT-12 — Thumbnail interval and height inputs are unvalidated

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** Gem4Argon MEDIUM (MED05)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/app.py:155-169, 200-220`; `browser/ui/video_info_frame.py:59-60`
- **Trace:** matrix ID `F12`; report finding IDs above

**Issue.** G: free-form StringVars are passed as raw strings; `float(thumb_interval)` / `int(thumb_height)` are parsed inside the worker loop after opening each video. Empty, non-numeric, zero or negative input makes every file fail with an unhandled ValueError. Unique.

**Suggested fix.** Validate interval (`float`, non-zero) and height (`int`, greater than zero) on the Tk thread before launching the job; type the worker parameters.

#### FLT-13 — Save button and ThumbGen frame share the same grid cell

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** Gem4Argon MEDIUM (MED05)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/ui/video_info_frame.py:59-60`
- **Trace:** matrix ID `F13`; report finding IDs above

**Issue.** G: `generate` (sticky EW) and `save` (sticky E) are both placed at row 3, column 0 of VideoInfoFrame, so Save overlaps the ThumbGen frame when the pane is narrow. Unique.

**Suggested fix.** Give Save its own grid cell or column, or move it inside the ThumbGen frame; do not share row 3, column 0.

#### SES-01 — `_show()` assumes a complete metadata schema

- **Coalesced severity:** MEDIUM (majority rule, 2 of 3 full reporters)
- **Reported as:** GLM 5.3 MEDIUM (MED 2); GLM 5.3 Flash MEDIUM (MED-4); DeepSeek 4.1 Flash HIGH (HI-4)
- **Theme:** Session & persistence
- **Location:** `browser/session.py:155-178`; `browser/metadata.py:113-123`; related UI paths: `browser/ui/file_meta_treeview.py:137-145, 237-243`, `browser/ui/video_info_frame.py:75-79`
- **Trace:** matrix ID `S01`; report finding IDs above

**Issue.** M, F and D agree that direct indexing of video_properties/title/actors/tags/thumbnails crashes on legacy or hand-edited sidecars. D adds malformed JPEG and join failures and rates it HIGH; G misses the schema issue.

**Suggested fix.** Normalize sidecar data at the store boundary: merge over `empty_metadata()`, validate and coerce fields, and drop malformed thumbnail entries.

#### SES-03 — Single-file thumbnail generation is never persisted

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** DeepSeek 4.1 Flash MEDIUM (MED-2)
- **Theme:** Session & persistence
- **Location:** `browser/app.py:150-169, 193-220`; `browser/session.py:110-120`
- **Trace:** matrix ID `S03`; report finding IDs above

**Issue.** D: generate_thumbnails only merges in memory via apply_for, while bulk generation writes immediately. Closing loses the generated thumbnails. Complementary to S02, not contradictory.

**Suggested fix.** After successful generation, write merged metadata and emit a stored update, or mark the session dirty and require/confirm save.

#### SES-04 — Session save refreshes the UI before the disk write

- **Coalesced severity:** MEDIUM (majority rule, 2 of 2 full reporters)
- **Reported as:** Gem4Argon MEDIUM (MED06); DeepSeek 4.1 Flash MEDIUM (MED-1)
- **Theme:** Session & persistence
- **Location:** `browser/session.py:65-84`
- **Trace:** matrix ID `S04`; report finding IDs above

**Issue.** G and D both note that `_show()` runs before `MetadataStore.write()`, so a failed write leaves the row looking saved and edits can be lost on close. G focuses on the false saved state; D on the data loss.

**Suggested fix.** Write first and update the UI only after success; return a success result and keep edits dirty on failure.

#### SES-05 — EditableList accepts duplicate and unnormalized entries

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** Gem4Argon MEDIUM (MED06); DeepSeek 4.1 Flash partial mention (LOW-1)
- **Theme:** Session & persistence
- **Location:** `ui/better_widgets.py:126-136`; `browser/ui/video_info_frame.py:128-152`; `browser/metadata.py:185-214`
- **Trace:** matrix ID `S05`; report finding IDs above

**Issue.** G: the per-video EditableList allows duplicates and does not lowercase tags, unlike bulk edit. D notes actor/tag normalization inconsistency but not duplicate entries.

**Suggested fix.** Deduplicate entries in `EditableList.add_items()` and apply one actor/tag normalization policy.

#### SES-07 — Unreadable sidecars are hidden and can be overwritten later

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** DeepSeek 4.1 Flash MEDIUM (MED-1)
- **Theme:** Session & persistence
- **Location:** `browser/metadata.py:113-123`
- **Trace:** matrix ID `S07`; report finding IDs above

**Issue.** D: `read_or_empty()` treats an unreadable pickle as empty with no warning; a later save can overwrite the unreadable sidecar. Only D calls out this data-loss path.

**Suggested fix.** Distinguish missing from corrupt sidecars; warn on corruption and refuse to overwrite without confirmation.

#### CFG-02 — `vid_player` is dropped when unavailable, then erased on save ✅

- **Coalesced severity:** MEDIUM (majority rule, 2 of 3 full reporters)
- **Reported as:** GLM 5.3 MEDIUM (MED 3); GLM 5.3 Flash MEDIUM (MED-1); DeepSeek 4.1 Flash HIGH (HI-2)
- **Theme:** Config & library
- **Location:** `browser/config.py:57-58, 76-100`
- **Trace:** matrix ID `C02`; report finding IDs above

**Issue.** M, F and D agree: load sets `_vid_player=None` when the executable is missing; the next save omits the key permanently. D rates HIGH; M and F MEDIUM. G misses it.

**Suggested fix.** Persist the configured player path even when missing; resolve and validate it at use time in `Launcher`.

- **Status:** Fixed in `72bde19` — `load()` no longer touches the filesystem for `vid_player`: any non-empty string is persisted (isinstance guard matching the file's other optional keys), and validation stays at use time in `Launcher`, which already checked `is_file()` and falls back to the OS default. A column-toggle save now round-trips the key, and a malformed non-string value is skipped without aborting the rest of the load. One existing test's directory case was intentionally inverted with the fix (kept for use-time validation); regressions in `tests/browser/test_config.py` cover the unmounted-drive round-trip and the malformed-value skip.

#### CFG-04 — Scalar config types are not validated

- **Coalesced severity:** MEDIUM (majority rule, 2 of 2 full reporters)
- **Reported as:** Gem4Argon MEDIUM (MED07); GLM 5.3 MEDIUM (MED 3)
- **Theme:** Config & library
- **Location:** `browser/config.py:52-58`
- **Trace:** matrix ID `C04`; report finding IDs above

**Issue.** G and M: `metadata_key`, `thumb_height`, `thumb_interval` and `trash_dir` are assigned without isinstance checks; bad JSON can abort loading or leave non-numeric values. F separately notes that `vid_player_args` elements are not type-checked.

**Suggested fix.** Validate scalar types on load (`str`, `int`, `float`, `Path`); ignore invalid values with a warning.

#### CFG-05 — `VideoLibrary.scan()` appends duplicates on rescan ✅

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** DeepSeek 4.1 Flash MEDIUM (MED-8)
- **Theme:** Config & library
- **Location:** `browser/library.py:21-23`; `util/file/tree.py:123-139`
- **Trace:** matrix ID `C05`; report finding IDs above

**Issue.** D: the method claims to rescan but never clears PathTree; a second call duplicates iids and can raise 'item already exists'. Unique.

**Suggested fix.** Clear `PathTree` before rescanning, or split `scan()` into init-only and `rescan_all()`; add an idempotence test.

- **Status:** Fixed in `dc30fc3` — `scan()` now clears the tree before rescanning, the same clear-then-scan pattern `rescan()` already used on subtrees, making it truly idempotent: no duplicate root-level files (and no duplicate-iid Tk failure on a re-emit), and root-level disk changes are picked up instead of lingering. Idempotence and refresh regressions in `tests/browser/test_library.py`.

#### CFG-09 — aggregate_files performs redundant sidecar filesystem checks

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** Gem4Argon MEDIUM (MED08)
- **Theme:** Config & library
- **Location:** `browser/metadata.py:347-355`; `util/file/sidecar.py` (`MagicSidecar` construction)
- **Trace:** matrix ID `C09`; report finding IDs above

**Issue.** G: a full metadata scan calls `path.is_file()`, then `store.exists()` (which constructs a MagicSidecar and checks the file and sidecar), then `store.read()` (which constructs a second MagicSidecar and repeats both checks). That is roughly five stats per file. Unique.

**Suggested fix.** Call `store.read(path)` directly and catch `FileNotFoundError`; avoid constructing two `MagicSidecar`s per file.

#### VID-01 — VideoThumbnailer.frame_rate is inverted ✅

- **Coalesced severity:** MEDIUM (majority rule, 2 of 4 full reporters)
- **Reported as:** Gem4Argon HIGH (HI03); GLM 5.3 MEDIUM (MED 4); GLM 5.3 Flash LOW (LOW-1); DeepSeek 4.1 Flash MEDIUM (MED-6)
- **Theme:** Video processing
- **Location:** `util/video.py:55-65`
- **Trace:** matrix ID `V01`; report finding IDs above

**Issue.** All four agree it returns seconds-per-frame (`1 / average_rate`) while VideoReader returns FPS. Severity: G HIGH, M/D MEDIUM, F LOW; M/F call the property dead.

**Suggested fix.** Return `float(self._average_rate)` and document the unit.

- **Status:** Fixed in `8fb8f7a` — both properties had no callers, so they are removed rather than corrected: `VideoThumbnailer.frame_rate` and `frame_count` are deleted along with the write-only `_average_rate` field and the unused `_DEFAULT_FPS` constant, and the live `VideoReader.frame_rate` is renamed `fps` so the name states the unit (`browser/ui/scrub_frame.py` follows the rename). Regression test in `tests/util/test_video.py`. The live arithmetic inside `extract_frames` (`VID-03`, `V04`) has since been fixed as well.

#### VID-02 — frame_count divides duration by FPS ✅

- **Coalesced severity:** MEDIUM (majority rule, 2 of 4 full reporters)
- **Reported as:** Gem4Argon HIGH (HI03); GLM 5.3 MEDIUM (MED 4); GLM 5.3 Flash LOW (LOW-1); DeepSeek 4.1 Flash MEDIUM (MED-6)
- **Theme:** Video processing
- **Location:** `util/video.py:55-65`
- **Trace:** matrix ID `V02`; report finding IDs above

**Issue.** All four identify the inverted operation. Same severity split as V01: G treats it as a live math bug; M/F treat the properties as unused.

**Suggested fix.** Compute `int(last_pts * time_base * average_rate)`; document the unit.

- **Status:** Fixed in `8fb8f7a` — removed with its sibling `frame_rate` as dead code; see `VID-01`.

#### VID-07 — Seek-to-end probe is duplicated three times ✅

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** Gem4Argon partial mention (MED08); GLM 5.3 MEDIUM (MED 8)
- **Theme:** Video processing
- **Location:** `util/video.py:40-42, 83-87, 204-206`
- **Trace:** matrix ID `V07`; report finding IDs above

**Issue.** M counts three copies with divergent robustness. G only notes the duplicate re-probe inside VideoThumbnailer.

**Suggested fix.** Reuse one probe helper/result across `__init__` and `extract_frames`; document the `1 << 48` sentinel.

- **Status:** Fixed in `3744307` — one `_probe_last_pts` helper (M's prescribed name) carries the sentinel seek, packetless guard and duration fallback for both `__init__`s, and `extract_frames` samples up to the end probed at construction instead of re-probing it — G's reuse prescription — so every thumbnail run pays the end seek + demux probe once instead of twice. The sentinel is the named, commented `_FAR_PTS` (M's magic-number complaint). The copies' `any_frame` disagreement resolved onto `True`, the thumbnailer init's flag and the semantics already feeding stored metadata: the probe now reaches the true last frame rather than the last keyframe, so extract's sampling bound and the reader's scrub range cover the trailing GOP while `duration` semantics are unchanged. Killing the re-probe also killed the bare `next()` VID-05 left in copy 2: a packetless end-seek with a stream duration now completes the whole generate flow instead of raising `StopIteration` mid-generation, and `extract_frames` fails fast on a duration-less file before opening a second container. The helper's comments follow the repo commenting guidelines — the docstring keeps the unit and fallback contract, the `any_frame` rationale sits at the seek line. Regression tests in `tests/util/test_video.py`: the old `StopIteration` pin flipped to the survival path, a probe-once pin asserts init seeks the sentinel and extract never does, and a fail-fast pin covers the duration-less case.

#### VID-09 — LANCZOS resize runs on the Tk thread during scrubbing ✅

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** Gem4Argon MEDIUM (MED08)
- **Theme:** Video processing
- **Location:** `browser/ui/scrub_frame.py:341`
- **Trace:** matrix ID `V09`; report finding IDs above

**Issue.** G: full-resolution frames are LANCZOS-resized synchronously every 50 ms; BILINEAR or worker-thread resize would be lighter. Unique.

**Suggested fix.** Use BILINEAR during interactive scrubbing or resize on the worker thread.

- **Status:** Fixed in `511cd5c` — the worker-thread option of the audit's two, per user decision: the scrub worker fit-sizes every decoded frame before shipping it, and the Tk side only creates the `PhotoImage` and swaps the canvas item — the only work that must run there — so the 50 ms drag path no longer runs LANCZOS pixel math inside the Tk callback. G's unitemized second path is covered too: window/pane resizes queue a new `RESIZE` request that refits the worker's cached decode with no re-seek or re-decode, replacing the Tk-thread re-render on Configure. `RESIZE` results carry the file era and drop on mismatch — the same guard pattern `_apply_loaded` already used — so a resize left over from a cleared or replaced file cannot repaint the old frame over the reset canvas; `CLOSE` also releases the worker's frame cache. The cache keeps the raw decode rather than the fitted image, so `RESIZE` always refits from the source; a failed seek keeps the cache as the canvas keeps its last image, while a new load takes ownership unconditionally. LANCZOS quality is unchanged — the fix moves the cost, it does not trade filter quality. Regression tests in `tests/browser/ui/test_scrub_frame.py`: LOAD and SEEK ship fit-sized frames at LANCZOS, a canvas resize refits from the cache with `frame_at` called once, the Tk render path receives a bare object that fails loudly on any resize attempt, stale-era resizes are dropped while current-era ones render, the unmapped-canvas blank behavior is pinned, and `_fit_frame` gets direct unit pins. A follow-up user-requested conversion of the worker dispatch to a `match` statement landed separately in `913b6ba`, outside the finding's scope.

#### FMT-01 — `nice_duration` raises IndexError at 60+ hours ✅

- **Coalesced severity:** MEDIUM (majority rule, 2 of 3 full reporters)
- **Reported as:** Gem4Argon MEDIUM (MED04); GLM 5.3 MEDIUM (MED 1); DeepSeek 4.1 Flash LOW (LOW-4)
- **Theme:** Formatting
- **Location:** `util/format.py:5-19`
- **Trace:** matrix ID `T01`; report finding IDs above

**Issue.** G, M and D: popping from `['h','m','s']` exhausts after 60 h. M adds that `_show` calls it on every selection, so selection rendering breaks; D rates it LOW.

**Suggested fix.** Clamp the unit loop or use `timedelta`; support 60+ hours without exhausting the unit list.

- **Status:** Fixed — `nice_duration()` in `util/format.py` stops dividing by 60 once the final `"h"` unit is popped so 60+ hour values stay in hours; regression tests added in `tests/util/test_format.py`.

#### FMT-02 — `nice_duration` has other unguarded edge cases ✅

- **Coalesced severity:** MEDIUM (no majority; highest assigned)
- **Reported as:** Gem4Argon MEDIUM (MED04); DeepSeek 4.1 Flash LOW (LOW-4)
- **Theme:** Formatting
- **Location:** `util/format.py:5-19`
- **Trace:** matrix ID `T02`; report finding IDs above

**Issue.** G: negative durations and an `int` annotation with float callers. D: `int(None)` raises TypeError. The two reports are complementary.

**Suggested fix.** Accept `float | int`, guard `None` and negative values, and correct the annotation and callers.

- **Status:** Fixed — `nice_duration()` in `util/format.py` is typed `seconds: float`, formats negative inputs with a leading `"-"`, and catches `TypeError` and `OverflowError` alongside `ValueError` to return `"???"`; regression tests added in `tests/util/test_format.py`.

#### LNCH-01 — `reveal()` opens the file instead of showing it in the file manager ✅

- **Coalesced severity:** MEDIUM (majority rule, 2 of 3 full reporters)
- **Reported as:** Gem4Argon MEDIUM (MED01); GLM 5.3 Flash MEDIUM (MED-2); DeepSeek 4.1 Flash HIGH (HI-5)
- **Theme:** Launcher
- **Location:** `browser/launcher.py:18-33`; `browser/ui/file_meta_treeview.py:92-94`
- **Trace:** matrix ID `L01`; report finding IDs above

**Issue.** G, F and D: `os.startfile` / `open` / `xdg-open` on a file launches the video. D rates HIGH; G and F MEDIUM. M misses it entirely.

**Suggested fix.** Windows: `explorer /select,<abs path>`; macOS: `open -R`; Linux: open the parent directory; use `Popen`.

- **Status:** Fixed in `11d9bde` — adjudicated: opening the file is the intended behavior, so the defect is inverted — the name and docstring promised file-manager semantics that no platform branch implements, which is exactly what tripped three audits into filing the behavior as a bug. Fixed by rename: `Launcher.reveal` → `Launcher.open_path` with honest docstrings (file → associated program, directory → file manager), the `App.show_in_explorer` wrapper → `App.open_path`, plus the `AppActions` protocol entry, the context-menu call site, and the launcher tests (behavior pins unchanged, new directory-case regression). The audits' prescribed behavior change (`explorer /select`, `open -R`, parent directory) is rejected. The two `AppActions` test stubs missing `set_highlights` (HYG-08 stub drift) were completed in the same commit.

#### LNCH-02 — `play()` blocks the UI and uses non-portable `os.spawnv` quoting

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** Gem4Argon MEDIUM (MED01)
- **Theme:** Launcher
- **Location:** `browser/launcher.py:18-63`
- **Trace:** matrix ID `L02`; report finding IDs above

**Issue.** G: `subprocess.call` blocks the Tk loop on macOS/Linux; `os.spawnv` with embedded quotes breaks on POSIX. No other audit examines play().

**Suggested fix.** Use `subprocess.Popen` with argument lists on every platform; do not block the Tk loop; catch `FileNotFoundError`.

#### DIA-01 — Diagnostics are print-only and invisible in a .pyw app

- **Coalesced severity:** MEDIUM (majority rule, 3 of 3 full reporters)
- **Reported as:** GLM 5.3 MEDIUM (MED 5); GLM 5.3 Flash MEDIUM (MED-5); DeepSeek 4.1 Flash MEDIUM (MED-1)
- **Theme:** Diagnostics & threading
- **Location:** Cross-cutting examples: `browser/config.py:68-69, 99-100`; `browser/library.py:72, 106`; `browser/app.py:213-215`; `browser/metadata.py:118-122`; `browser/ui/tasks.py:36-38`; `util/video.py:100-123`
- **Trace:** matrix ID `D01`; report finding IDs above

**Issue.** M, F and D: no console under pythonw, so config, trash, sidecar and worker failures are silent. G never raises this systemic issue.

**Suggested fix.** Adopt `logging` with a rotating file handler and surface user-initiated failures in the UI; remove print progress.

#### DIA-03 — Bulk metadata edits and trash moves run on the Tk thread

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** DeepSeek 4.1 Flash MEDIUM (MED-3)
- **Theme:** Diagnostics & threading
- **Location:** `browser/app.py:104-120, 146-148, 171-191`
- **Trace:** matrix ID `D03`; report finding IDs above

**Issue.** D: `edit_files` / `delete_metadata` / `Trash.send` are synchronous; large selections freeze the UI. Unique.

**Suggested fix.** Route bulk edits, deletes and trash moves through `BackgroundJobs` with progress and path snapshots; post results back to Tk.

#### DIA-04 — Scrubber blocks up to two seconds and queues stale loads

- **Coalesced severity:** MEDIUM (single-source)
- **Reported as:** DeepSeek 4.1 Flash MEDIUM (MED-4)
- **Theme:** Diagnostics & threading
- **Location:** `browser/ui/scrub_frame.py:106-112, 136-157, 176-217`
- **Trace:** matrix ID `D04`; report finding IDs above

**Issue.** D: `clear(wait=True)` blocks the Tk thread; LOAD results are FIFO with no sequence cancellation. Directly conflicts with M's evaluation claim that stale load/seek results are already dropped.

**Suggested fix.** Make close/load asynchronous and use sequence tokens to drop stale LOAD results; never block Tk on the worker.

#### HYG-01 — `message_system.py` is broken and unused ✅

- **Coalesced severity:** MEDIUM (majority rule, 2 of 4 full reporters)
- **Reported as:** Gem4Argon MEDIUM (MED02); GLM 5.3 HIGH (HI 3); GLM 5.3 Flash LOW (LOW-1); DeepSeek 4.1 Flash MEDIUM (MED-7)
- **Theme:** Dead code & hygiene
- **Location:** `ui/message_system.py:34-41`; `vidcat.pyw:8, 44`
- **Trace:** matrix ID `H01`; report finding IDs above

**Issue.** All four agree: undefined EventWindow, typo'd method, builtin `callable` annotation, unused MessageSystem; MessageWindow is needlessly the root window. Severity: M HIGH, G/D MEDIUM, F LOW.

**Suggested fix.** Replace `MessageWindow()` with `tk.Tk()` and delete `ui/message_system.py`.

- **Status:** Fixed in `39e34d3` — exactly as suggested: `vidcat.pyw` now instantiates a plain `tk.Tk()` and `ui/message_system.py` is deleted. The pub/sub machinery had no callers (the app's observer mechanism is `Signal` in `browser/ui/state.py`), and the repo's ruff baseline is now fully green (the two F821s) along with the module's seven pyright errors. The remaining legacy dead code — `HYG-03`, all in `util/` rather than `ui/` — has since been removed.

#### HYG-02 — `FileTreeviewFrame.unhide()` is broken

- **Coalesced severity:** MEDIUM (majority rule, 2 of 3 full reporters)
- **Reported as:** Gem4Argon MEDIUM (MED03); GLM 5.3 MEDIUM (MED 6); GLM 5.3 Flash partial mention (LOW-1); DeepSeek 4.1 Flash LOW (LOW-2)
- **Theme:** Dead code & hygiene
- **Location:** `ui/better_treeview.py:181-189`
- **Trace:** matrix ID `H02`; report finding IDs above

**Issue.** All four flag it as dead/broken, but the failure modes differ: G says sorts-before-all never moves; M says wrong insertion position; D says sorts-after-all never moves; F only notes comment/body mismatch. The common claim is strong; the details need source verification.

**Suggested fix.** Remove `unhide()` if unused; otherwise fix the insertion index and always `move()` before deleting from `_hidden_items`.

#### HYG-04 — `MagicSidecar` repeats platform matching and dead hasattr guards

- **Coalesced severity:** MEDIUM (no majority; highest assigned)
- **Reported as:** Gem4Argon LOW (LOW02); GLM 5.3 MEDIUM (MED 7)
- **Theme:** Dead code & hygiene
- **Location:** `util/file/sidecar.py:36-97`
- **Trace:** matrix ID `H04`; report finding IDs above

**Issue.** G and M: the platform is fixed in `__init__`, so per-method match/hasattr checks are dead. M adds the platform-consistency observation versus the launcher.

**Suggested fix.** Resolve the platform once in `__init__`; remove per-method `match` and `hasattr` guards.

### LOW (14 issues)

| ID | Finding | Theme | Reporters |
|---|---|---|---|
| `FLT-07` | Bulk edits validate stripped values but store the originals | Filtering & UI data flow | GLM 5.3 (partial), DeepSeek 4.1 Flash |
| `FLT-10` | Clear Filters leaves selections and highlights stale ✅ | Filtering & UI data flow | DeepSeek 4.1 Flash |
| `FLT-11` | Filter/highlight operations re-parse every tree row | Filtering & UI data flow | GLM 5.3 Flash |
| `CFG-08` | PathTree.scan silently truncates at depth 32 | Config & library | GLM 5.3 |
| `FMT-04` | `clock_format` uses the 'N day(s)' form beyond 24 hours ✅ | Formatting | DeepSeek 4.1 Flash |
| `DIA-02` | Free-running 30 ms polling timers | Diagnostics & threading | GLM 5.3 (partial), GLM 5.3 Flash |
| `DIA-07` | Sidecar writes are unsynchronized between Tk and worker threads | Diagnostics & threading | GLM 5.3 Flash |
| `HYG-03` | Legacy modules remain unused ✅ | Dead code & hygiene | Gem4Argon, GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `HYG-05` | Misc unused members (audits list different sets) ✅ | Dead code & hygiene | Gem4Argon, GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash (partial) |
| `HYG-06` | Widget/style quirks (scrollable, treeview, naming) ✅ | Dead code & hygiene | Gem4Argon, GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash (partial) |
| `HYG-07` | Duplicated near-identical logic ✅ | Dead code & hygiene | GLM 5.3 |
| `HYG-08` | Test stubs duplicated and drifted from AppActions ✅ | Dead code & hygiene | GLM 5.3, DeepSeek 4.1 Flash (partial) |
| `HYG-09` | Typos, stale comments and inconsistent error prefixes ✅ | Dead code & hygiene | Gem4Argon (partial), GLM 5.3, GLM 5.3 Flash, DeepSeek 4.1 Flash |
| `HYG-10` | Other unique style/consistency nits ✅ | Dead code & hygiene | Gem4Argon, GLM 5.3, GLM 5.3 Flash |

#### FLT-07 — Bulk edits validate stripped values but store the originals

- **Coalesced severity:** LOW (single-source)
- **Reported as:** GLM 5.3 partial mention (HI 1b); DeepSeek 4.1 Flash LOW (LOW-1)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/app.py:186-190`; `browser/metadata.py:185-214`
- **Trace:** matrix ID `F07`; report finding IDs above

**Issue.** D: `' Alice '` passes the non-empty check and is stored with surrounding whitespace. M mentions `val.strip()` only in the comma discussion, not as a storage defect.

**Suggested fix.** Normalize once (`value.strip()`) and pass the normalized value into `edit_files()`; reject empty strings after stripping.

#### FLT-10 — Clear Filters leaves selections and highlights stale ✅

- **Coalesced severity:** LOW (single-source)
- **Reported as:** DeepSeek 4.1 Flash LOW (LOW-5)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/ui/filter_frame.py:51, 90-96`
- **Trace:** matrix ID `F10`; report finding IDs above

**Issue.** D: clear emits an empty FiltersChanged but leaves the filter tree selections and highlights, so the UI shows stale state and can reapply the old selection.

**Suggested fix.** Clear both filter treeview selections and highlights when clearing filters; keep filter and highlight state in one owner.

- **Status:** Fixed — the Clear Filters button now routes through `_handle_clear()` in `browser/ui/filter_frame.py`, which clears both pane selections first; the `<<TreeviewSelect>>` handlers then emit an empty HighlightsChanged so the filetree drops its highlight tags, before `clear_filters()` resets the hidden rows. Regression tests added in `tests/browser/ui/test_filter_frame.py`.

#### FLT-11 — Filter/highlight operations re-parse every tree row

- **Coalesced severity:** LOW (single-source)
- **Reported as:** GLM 5.3 Flash LOW (LOW-3)
- **Theme:** Filtering & UI data flow
- **Location:** `browser/ui/file_meta_treeview.py:255-321`
- **Trace:** matrix ID `F11`; report finding IDs above

**Issue.** F: every click walks the tree and calls `item()`/`tag_has()` per row; fine for small libraries, slow for thousands. Suggests an iid -> metadata cache.

**Suggested fix.** Cache iid-to-metadata and reuse it for filter/highlight/collapse instead of per-row Tk lookups.

#### CFG-08 — PathTree.scan silently truncates at depth 32

- **Coalesced severity:** LOW (single-source)
- **Reported as:** GLM 5.3 LOW (LOW-8)
- **Theme:** Config & library
- **Location:** `util/file/tree.py:123-127`; `browser/library.py:23`
- **Trace:** matrix ID `C08`; report finding IDs above

**Issue.** M: files nested deeper than 32 levels are never listed, with no warning. Unique.

**Suggested fix.** Log or warn when the 32-level cap is hit; consider making the limit configurable.

#### FMT-04 — `clock_format` uses the 'N day(s)' form beyond 24 hours ✅

- **Coalesced severity:** LOW (single-source)
- **Reported as:** DeepSeek 4.1 Flash LOW (LOW-4)
- **Theme:** Formatting
- **Location:** `util/format.py:22-36`
- **Trace:** matrix ID `T04`; report finding IDs above

**Issue.** D: timedelta's day form is not a clock string. Unique; does not mention G's microsecond bug.

**Suggested fix.** Decide whether values beyond 24 hours should use days or a clock string; format consistently.

- **Status:** Fixed in `f4933f0` — same rewrite: hours keep counting as a clock string (`24:00:00`, `25:01:01`) instead of timedelta's `N day(s)` form.

#### DIA-02 — Free-running 30 ms polling timers

- **Coalesced severity:** LOW (single-source)
- **Reported as:** GLM 5.3 partial mention (Evaluation); GLM 5.3 Flash LOW (LOW-2)
- **Theme:** Diagnostics & threading
- **Location:** `browser/ui/tasks.py:20-41`; `browser/ui/scrub_frame.py:221-234`
- **Trace:** matrix ID `D02`; report finding IDs above

**Issue.** F: UiDispatcher and the scrub result poll wake forever. M mentions it only as a minor evaluation note.

**Suggested fix.** Use posted callbacks/`after(0)` or event-driven wakeups instead of permanent 30 ms polls.

#### DIA-07 — Sidecar writes are unsynchronized between Tk and worker threads

- **Coalesced severity:** LOW (single-source)
- **Reported as:** GLM 5.3 Flash LOW (LOW-4)
- **Theme:** Diagnostics & threading
- **Location:** `browser/session.py:65-83`; `browser/metadata.py:125-129`; `browser/ui/tasks.py:78-127`
- **Trace:** matrix ID `D07`; report finding IDs above

**Issue.** F: VideoSession.save and the worker generate/edit paths can write the same sidecar concurrently; last-writer-wins. Unique.

**Suggested fix.** Serialize sidecar writes through one lock/queue or explicitly document last-writer-wins; avoid truncation races.

#### HYG-03 — Legacy modules remain unused ✅

- **Coalesced severity:** LOW (majority rule, 3 of 4 full reporters)
- **Reported as:** Gem4Argon LOW (LOW01); GLM 5.3 MEDIUM (MED 6); GLM 5.3 Flash LOW (LOW-1); DeepSeek 4.1 Flash LOW (LOW-2)
- **Theme:** Dead code & hygiene
- **Location:** `util/typing.py:8-55`; `util/file/alternate_data_streams.py:1-85`; `util/file/tree.py:146-168`
- **Trace:** matrix ID `H03`; report finding IDs above

**Issue.** All four identify the same three dead modules/functions: `util/typing.py`, `alternate_data_streams.py`, and `build_dir_tree_dict()`. G and M add details about their defects.

**Suggested fix.** Delete `util/typing.py`, `alternate_data_streams.py`, and `build_dir_tree_dict()` (and test-only references).

- **Status:** Fixed in `b884dd5` — all three targets deleted with their self-tests: `util/typing.py` + `tests/util/test_typing.py`, `util/file/alternate_data_streams.py`, and `build_dir_tree_dict()` with the orphaned `PathTreeDict` alias and its one test. The live `StringListy` alias (the audits' 8-55 range deliberately excluded line 5) moved to its only consumer, `browser/ui/file_meta_treeview.py`, beside the existing `_MetaLists` alias — nothing matching its shape existed elsewhere to consolidate under it. The dead ADS module was the repo's only `win32file` importer, so `pywin32` is dropped from `pyproject.toml` and the lockfile. Committed as `refactor(util)`: no reachable defect repaired, no behavior change — the suite drops only the 7 dead-code tests (222 passed).

#### HYG-05 — Misc unused members (audits list different sets) ✅

- **Coalesced severity:** LOW (majority rule, 2 of 3 full reporters)
- **Reported as:** Gem4Argon LOW (LOW01); GLM 5.3 MEDIUM (MED 6); GLM 5.3 Flash LOW (LOW-1); DeepSeek 4.1 Flash partial mention (LOW-2)
- **Theme:** Dead code & hygiene
- **Location:** `browser/ui/video_info_frame.py:32, 154-169`; `ui/better_widgets.py:47-52`; `util/video.py:19`; `browser/ui/mainframe.py:58-59`; `browser/ui/state.py:25-27`
- **Trace:** matrix ID `H05`; report finding IDs above

**Issue.** G: ActorTagPane props, `_play_from_ms`, `_DEFAULT_FPS`, mainframe configure. M: ActorTagPane props, LabeledEntry entry_set/get. F: `_play_from_ms`, Signal.disconnect. D: vague 'several widget accessors'. The inventories do not agree.

**Suggested fix.** Remove unused members or mark them test-only; reconcile the differing inventories.

- **Status:** Fixed in `ea8432b` — the inventories were reconciled first: several listed members were already dispatched by earlier fixes (`_DEFAULT_FPS` went with VID-01/02 `8fb8f7a`, the HYG-03 bundle `b884dd5`, `message_system.py` with HYG-01 `39e34d3`; `unhide()` is HYG-02, separately adjudicated). The remaining confirmed-dead set is deleted: `_play_from_ms` (set, never read), `ActorTagPane`'s four properties (whose "listbox" names returned the `EditableList` wrapper — G's defect), `LabeledEntry.entry_set`/`entry_get`, the knock-on `EditableList.items` (its only callers were the dying properties), and MainFrame's inert `columnconfigure`/`rowconfigure` (its only child is pack-managed). `Signal.disconnect` was adjudicated the other way and is kept: unused today, but natural observer-API surface on the app's pub/sub mechanism, not dead code. No test referenced any of it — the suite is unchanged (222 passed). Committed as `refactor(ui)`: no behavior change.

#### HYG-06 — Widget/style quirks (scrollable, treeview, naming) ✅

- **Coalesced severity:** LOW (majority rule, 3 of 3 full reporters)
- **Reported as:** Gem4Argon LOW (LOW03/04); GLM 5.3 LOW (LOW1/3/4/5/6); GLM 5.3 Flash LOW (LOW-5); DeepSeek 4.1 Flash partial mention (Baseline)
- **Theme:** Dead code & hygiene
- **Location:** `ui/scrollable.py:6, 21, 38, 47-53`; `ui/better_treeview.py:92`; `browser/ui/file_meta_treeview.py:192-199`; `browser/ui/filter_frame.py:57, 79`; `util/file/tree.py:73`; `ui/better_widgets.py:39-45, 55, 71`; `ui/better_frames.py:64-68`
- **Trace:** matrix ID `H06`; report finding IDs above

**Issue.** Covered at different depths: mutable default, triple-quoted comments, `scroll_step - 1` math, menu indices, `.child`/`.treeview` duality, `not iid in`, `pt == None`, id/sorted shadowing, untyped constructors, `any_in_list`/`_thumbs` naming. G and M are much more detailed than F; D only mentions the scrollable generics in its Pyright baseline.

**Suggested fix.** Standardize accessors, fix mutable defaults/wheel math/menu indices/naming, and tighten constructor typing.

- **Status:** Fixed across six granular commits — `ff58ff8` (scrollable: `tk.Entry` dropped from the union so the repo's pyright baseline is now zero, wheel `* scroll_step`, `Mapping[str, Any] | None`, typing), `caa1c90` (ImagesFrame: `/60`→`/120`, the latent `Event.state` `str & int` crash, stale NOTE/TODO/phantom comment, `img_id`), `a631bdc` (treeview frames: `.treeview` standardization, dynamic menu-index capture via `_menu_last_index`, cast-free highlight, `_any_in_set`, `not in`), `8a8a5ae` (`PathTree.dig` identity comparison), `04f15c6` (`VideoInfoFrame` typing; `_thumbs`' comment-carried type was itself wrong — a sequence of triples, not a flat tuple), `8723d42` (LabeledEntry ONE_LINE weight, `EditableList(ttk.Frame)`, `is_sorted`). Decision record: the union drops only `tk.Entry` (Canvas/Listbox stay as valid scrollables), both wheel corrections applied (treeview 2→3 units/notch, ImagesFrame 2→1, breaking the old coincidence where both scrolled 2), accessors standardized on `.treeview` (the base `.child` stays for the bookmark frame and tests). D's pyright baseline of 12 is fully retired (7 with HYG-01, 2 with LNCH-01's stub completion, the last 3 here). `_any_in_set` is module-private per the naming follow-up. The only user-visible changes are the two approved wheel speeds; the suite is unchanged at 222. M's typo sweep remains under HYG-09.

#### HYG-07 — Duplicated near-identical logic ✅

- **Coalesced severity:** LOW (single-source)
- **Reported as:** GLM 5.3 LOW (LOW 2/3)
- **Theme:** Dead code & hygiene
- **Location:** `browser/ui/scrub_frame.py:119-131, 137-149`; `browser/app.py:172-184`; `browser/ui/filter_frame.py:78-88, 90-96`
- **Trace:** matrix ID `H07`; report finding IDs above

**Issue.** M: ScrubFrame reset block, FilterFrame setters/select handlers, and the four-case `App.edit_metadata` match. Unique.

**Suggested fix.** Extract helpers or table-driven code for the reset block, filter setters, and metadata-edit cases.

- **Status:** Fixed across three domain commits — `e8fa634` (ScrubFrame: the 12-line reset block shared by `load`/`clear` extracted into `_reset_player(path)`; a regression test pins that both entry points leave identical state apart from the path), `b9de7fd` (FilterFrame: `_set_actors`/`_set_tags` delegate to `_refill_counts`, the two literally identical select handlers merged into one `_handle_select` bound with named `sequence=`/`func=` parameters per the follow-up; a new test pins the previously uncovered tag-side binding), `57d933c` (`App.edit_metadata`: the four-case match replaced by the module-level `_BULK_ACTION_PROMPTS` table, with a completeness test). Adjudication: the table trades the match for a dict, which is the better failure mode — pyright's `reportMatchNotExhaustive` is off by default, so an unlisted action previously fell through to whatever title the previous dialog left behind, while the table raises `KeyError` at first use.

#### HYG-08 — Test stubs duplicated and drifted from AppActions ✅

- **Coalesced severity:** LOW (single-source)
- **Reported as:** GLM 5.3 LOW (LOW 7); DeepSeek 4.1 Flash partial mention (Baseline)
- **Theme:** Dead code & hygiene
- **Location:** `tests/browser/ui/test_scrub_frame.py:13-33`; `tests/browser/ui/test_file_meta_treeview.py:13`; `browser/ui/actions.py` (`AppActions`)
- **Trace:** matrix ID `H08`; report finding IDs above

**Issue.** M: two hand-copied StubActions both miss `set_highlights`. D reports the same as 2 of its 12 baseline Pyright errors but does not turn it into a finding.

**Suggested fix.** Use one shared stub or derive it from `AppActions`; add the missing `set_highlights`.

- **Status:** Fixed in `5f20edd` — the drift half (both stubs missing `set_highlights`) was already repaired by LNCH-01's `11d9bde`; this fixes the duplication half. The audit undercounted: three hand-copied stubs existed (`tests/browser/ui/test_filter_frame.py` was missed by both M and D). All three now share `tests/browser/ui/stub_actions.py`, with the file-meta and filter tests subclassing it as `RecordingActions`. `AppActions` is now `@runtime_checkable`, and `test_stub_actions.py` fails the suite the moment a protocol member is missing from the stub — pyright is no longer the only guard, which is how the original gap went unnoticed. The derive-from-protocol option was tried first and rejected: pyright's `reportAbstractUsage` keeps inherited protocol members abstract in a concrete subclass, so the shared re-declared copy is the shape.

#### HYG-09 — Typos, stale comments and inconsistent error prefixes ✅

- **Coalesced severity:** LOW (majority rule, 3 of 3 full reporters)
- **Reported as:** Gem4Argon partial mention (LOW02); GLM 5.3 LOW (LOW 6); GLM 5.3 Flash LOW (LOW-5); DeepSeek 4.1 Flash LOW (LOW-3)
- **Theme:** Dead code & hygiene
- **Location:** `util/file/sidecar.py:26, 77`; `util/video.py:19, 136`; `util/format.py:42`; `browser/ui/file_meta_treeview.py:62`; `ui/scrollable.py:52`; `browser/library.py:79`
- **Trace:** matrix ID `H09`; report finding IDs above

**Issue.** All mention examples; M, F and D provide broader inventories. G only notes 'sidecare' in passing.

**Suggested fix.** Correct typos and stale comments; standardize error prefixes.

- **Status:** Fixed across two domain commits — `6e5de31` (util: the `write()` guard's `sidecare` aligned with the correctly-spelled `_sidecar_check` twin, plus the `the the`/`paramters`/`dimentions` doc typos; a new guard test manufactures the broken invariant — `del _sidecar`, the only way to reach it — to pin the corrected message), `946e360` (browser: `error:trash` gains the space, joining the 17-site `error: ` convention — the existing regression test had pinned the typo'd text and was failing the moment the message was corrected; the stale `config does a trash path check` claim was verified false — `browser/config.py` only stores the path, the real guard is the `is_dir` branch below the comment — and rewritten to say so; the `propogation` comment). Two of the eight cited locations were already dead: scrollable's `the even may` died with HYG-06 (`ff58ff8`) and `util/video.py:19`'s `incase` comment died with `8fb8f7a`'s dead-attribute removal. M's typo sweep, deferred from HYG-06, is complete here. Adjacents adjudicated out of scope: `globtag.py:46`'s unflagged `error reading` prefix (pre-existing-drift file), `sidecar.py:27`'s odd period, and the unparenthesized `except` clauses in `util/format.py` — legal PEP 758 syntax on this repo's Python 3.14.

#### HYG-10 — Other unique style/consistency nits ✅

- **Coalesced severity:** LOW (majority rule, 3 of 3 full reporters)
- **Reported as:** Gem4Argon LOW (LOW04); GLM 5.3 LOW (LOW 5); GLM 5.3 Flash LOW (LOW-5)
- **Theme:** Dead code & hygiene
- **Location:** `pyproject.toml:2`; `vidcat.pyw:29-31`; `browser/ui/input_window.py:68-78`; `browser/config.py:44`; `browser/metadata.py:308, 344, 385`; `ui/better_frames.py:9, 62`; `ui/better_widgets.py:39-45`
- **Trace:** matrix ID `H10`; report finding IDs above

**Issue.** G: tk.Frame vs ttk.Frame, tag cast mutation, LabeledEntry column weights, PathTree.dig path semantics. M: project name 'tagger', SystemExit code 0, property setters returning values, progress-label bases, import style. F: implicit Tk 9 busy_hold dependency. D: none beyond H09.

**Suggested fix.** Apply the individual style/consistency fixes and document the Tk 9 requirement.

- **Status:** Fixed across nine granular commits — `20c5276` (M's SystemExit: `parser.error` per M's own raw-report prescription — the bare `raise SystemExit` exited 0 on a hard user error; a subprocess test pins return code 2), `d2a1901` (M's `tagger` → `vidcat`, with the uv.lock entry following and a tomllib pin), `3e99a91` (M's progress labels: aggregate joins the 1-based spaced `[i / N]` convention — the existing test had pinned the 0-based `[0/N]`; generate's exclusive coarse fraction kept deliberately and documented, since it resumes exactly where the fine `on_fraction` channel leaves the shared bar, so inclusive-everywhere would bounce the bar backwards), `c06b597` (M's setters: dead returns dropped, `-> None` added), `74c46b1` (config.py:44, confirmed from M's raw report as the inline-annotation claim — `_path` joins its eight siblings in the class annotation block), `54bc991` (M's import style, located via the raw report: file_meta_treeview was the lone absolute importer of its own package while ten siblings use relative — `browser/ui/__init__.py` deliberately untouched; scrub_frame's queue unified to the from-import), `b55841b` (thumbnailer's double pathlib import — user-approved adjacent), `228da15` (G's dig claim: the dig/dig_and_remove normalization asymmetry documented as deliberate — absolute-outside-root returns None in dig but mixed absoluteness raises in dig_and_remove — and dig_and_remove's stale NOTE, which described absolute()/resolve() calls that do not exist in the function, now states the real contract; cwd-dependence and root-returns-None covered, pinned tests untouched), `68664ce` (F's Tk 9 requirement documented: README Compatibility line plus the `_handle_busy` comment; no fallback guard, per decision). Three of G's four claims were already dead in HYG-06: tk.Frame-vs-ttk.Frame and the LabeledEntry weights via `8723d42`, the tag cast mutation — literally `cast(list, itemconfig["tags"]).remove(...)` in highlight_by_metadata — via `a631bdc`. The Location union's `ui/better_frames.py:9, 62` was the stale NOTE/TODO comment pair, dead via `caa1c90`, and it mis-filed F's busy_hold, which lived at mainframe.py:63 at base (verified against the raw per-audit reports in `.plans/`).

### Evaluation-only observations (2)

These were mentioned in an audit's evaluation but were not raised as findings. They are recorded here for completeness and are not included in the severity counts.

#### DIA-05 — Initial library scan runs synchronously before the mainloop

- **Source:** GLM 5.3 partial mention (Evaluation)
- **Theme:** Diagnostics & threading
- **Location:** `App.__init__` initial `VideoLibrary.scan` (exact location not given; inferred)

**Observation.** M: the window cannot appear until the initial scan finishes. Evaluation note, not a formal finding.

**Suggested follow-up.** Move the initial scan to a background job and show the window first.

#### DIA-06 — `Signal.emit` lacks per-handler error isolation

- **Source:** GLM 5.3 partial mention (Evaluation)
- **Theme:** Diagnostics & threading
- **Location:** `Signal.emit` in `browser/ui/state.py` (inferred; exact location not given)

**Observation.** M: one raising handler aborts the remaining render chain, unlike `UiDispatcher._drain`. Evaluation note, not a formal finding.

**Suggested follow-up.** Isolate handler exceptions per callback (catch/log and continue), as `UiDispatcher._drain` does.

## Cross-report disagreements

The reports are not merely different in coverage; several make incompatible claims or describe the same defect differently. These are report-level conflicts, not source-verified conclusions.

1. **`unhide()` failure mode.** All four call it dead or broken, but G says an item that sorts before all siblings never moves; M says it inserts after the wrong sibling; D says an item that sorts after every sibling never moves; F only notes that the comment and body disagree. The common claim is strong; the exact defect is not.
2. **Scrubber stale-load handling.** M's evaluation says sequence-number invalidation already drops stale load and seek results. D's `DIA-04` says only seeks have sequence tokens, while LOAD results are FIFO with no cancellation. These cannot both be right.
3. **Frame-rate math impact.** All four agree `frame_rate` and `frame_count` are inverted. G rates them HIGH as functional bugs; M and F call the properties dead or latent; D rates them MEDIUM and separately catches the live `frameno` bug that M and F miss. The arithmetic is agreed; reachability is not.
4. **Config data-loss scope.** D's HIGH finding is the broadest: a failed JSON parse leaves `_path` set, and a later save writes defaults over the user's file. F and M describe the narrower `vid_player` drop/erase path at MEDIUM. G only reports missing scalar type checks.
5. **`reveal()` severity and coverage.** G, F, and D agree that revealing a file launches it instead. D rates it HIGH; G and F rate it MEDIUM; M does not report it at all.
6. **`message_system.py` severity.** All four agree it is broken and unused. M rates it HIGH because it is the main lint/type failure; G and D rate it MEDIUM; F rates it LOW.
7. **Report artifacts.** M and F end with a dismissed `Tool: question` payload; D is a full session transcript; G is a clean audit document. This does not change the findings, but it makes the source reports uneven as deliverables.

## Blind spots by audit

### Gem4Argon

- Missed the config data-loss family: failed-load overwrite, permanent `vid_player` loss, and unknown-key stripping. It only reports scalar type validation.
- Missed case-sensitive extension matching, the trash-directory scan, duplicate rescans, and the depth-32 cap.
- Missed the systemic print-only diagnostics problem, count-column sorting, Clear Filters state, single-file persistence, bulk-thread blocking, scrubber stalls, and timer polling.
- No corpus-wide pytest/ruff/pyright baseline.

### GLM 5.3

- Missed `reveal()` entirely, despite three other reports finding it.
- Missed case-sensitive extensions, trash scanning, duplicate rescans, `apply_for()` clobbering, `clock_format` microseconds, overlapping grid cells, and thumb-field validation.
- Missed single-file thumbnail persistence, bulk/trash threading, scrubber blocking, container leaks, and LANCZOS resizing.
- Rates the frame-rate/count properties as dead and misses the live `frameno` calculation that G and D flag.

### GLM 5.3 Flash

- Missed `nice_duration` entirely, even though three other reports find the 60-hour crash.
- Actor-filter case is only an evaluation-level warning; OR logic, cumulative filtering, empty-string splitting, and numeric-value splitting are absent.
- Missed count-column sorting, Clear Filters state, save-before-write, overlapping grid cells, thumb validation, container leaks, probe duplication, MagicSidecar, scrubber stalls, bulk threading, trash scanning, duplicate rescans, and the depth-32 cap.
- No lint/pyright baseline; `message_system` is only LOW despite being the main static-analysis failure.

### DeepSeek 4.1 Flash

- Missed OR filtering, empty-string splitting, count-column sorting, filter O(n) re-parsing, `apply_for()` clobbering, `clock_format` microseconds, overlapping grid cells, thumb-field validation, and `Launcher.play()`.
- Missed MagicSidecar, LANCZOS resizing, free-running timers, unsynchronized sidecar writes, and most duplication/style detail.
- Dead-code coverage is broad but vague in places (`several widget accessors`).
- Several unique HIGH claims (trash scanning, parse-failure overwrite) are single-source and should be verified.

## Recommended remediation order

1. **Data integrity and persistence.** `CFG-01`, `CFG-02`, `CFG-03`, `CFG-05`, `CFG-06`; `SES-01`, `SES-02`, `SES-03`, `SES-04`, `SES-07`. These prevent silent loss or corruption. (`CFG-02` and `CFG-05` have since been fixed; `CFG-03` and `CFG-06` have since been adjudicated as not bugs.)
2. **User-visible correctness.** `FLT-01`, `FLT-02`, `FLT-03`, `FLT-05`, `FLT-06`, `FLT-08`, `FLT-09`, `FLT-10`; `CFG-07`; `LNCH-01`; `VID-01`, `VID-02`, `VID-03`; `FMT-01` through `FMT-04`.
3. **Crashes and resource pressure.** `VID-05`, `VID-06`, `VID-08`; `SES-06`.
4. **Diagnostics and responsiveness.** `DIA-01`, `DIA-02`, `DIA-03`, `DIA-04`, `DIA-07`.
5. **Cleanup and hygiene.** `HYG-01`, `HYG-02`, `HYG-03`, `HYG-04`, `HYG-05`, `HYG-06`, `HYG-07`, `HYG-08`, `HYG-09`, `HYG-10`; `LNCH-02`.
6. **Verify single-source high claims before committing.** Start with `CFG-01`, `SES-02`, `FLT-09`, `SES-03`, and `DIA-04` (`CFG-06` has been adjudicated as not a bug; `FMT-03` has been fixed).

## Method and limits

- **Inputs:** `feb18b4-code-audit_gem4argon.md`, `feb18b4-code-audit_glm5.3.md`, `feb18b4-code-audit_glm5.3flash.md`, and `feb18b4-code-audit_deepseek4.1flash.md`.
- **Normalization:** 67 raw bullets became 61 distinct issues after splitting bundled defects and merging duplicates. Raw counts are not directly comparable across reports because bundling differs.
- **Severity:** coalesced using the majority rule described above; per-audit labels and finding IDs are preserved on every finding.
- **Locations:** as reported by the source audits. Where a report only named a symbol, the location is marked as inferred. Line numbers may drift and were not checked against the current tree.
- **No source verification:** this report does not independently confirm that any finding is present, reproducible, or correctly diagnosed. Several claims are single-source, and several conflict.

---

Generated 6 November 2026 from the four `feb18b4` audit reports. This is a synthesis, not a source-verified audit.
