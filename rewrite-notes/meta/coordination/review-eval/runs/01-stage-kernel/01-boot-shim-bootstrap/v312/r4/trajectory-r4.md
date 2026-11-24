TRAJECTORY-REVIEW R4
DOC: 01-boot-shim-bootstrap.md
VERDICT: PASS

## Evidence

### Check 1 — 63/63 units frozen, no pending, no reopened/stale

- `python3 -I tools/review-units.py check rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md`
  output: `units=63 frozen=63 chapters=6`, `review-units check: OK`.
- `python3 -I tools/review-units.py stats rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md`
  output: `t1_pending=0 t2_pending=0 reopened=0 stale=0`.
- Direct YAML parse: `units=63`, `frozen_false=[]`, `pending=[]`, `reopened=[]`, `stale=[]`;
  the document sha256 is
  `5fc84ca33d8a1c6930778aea87fff8d2ca22567e65da16440d69ed489889a80d`.

### Check 2 — full-round R4 evidence covers every unit exactly once

- `sha256sum rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r4/full-r4.md`
  = `b8c357f818db6449307420e6cf05c3b435b6c4635102c64568cee8e462bfb6a6`, equal to
  `full_rounds[n=4].evidence_sha` in the state.
- The first two lines are `FULL-ROUND R4` and `DOC: 01-boot-shim-bootstrap.md`.
- `grep -c '^UNIT ' .../full-r4.md` = 63; the 63 IDs are unique and set-equal to the 63 state
  unit IDs (`missing=[]`, `extra=[]`).

### Check 3 — 63 unit evidence files are individually bound and replayable

- `unit-evidence/` contains 63 files, one per state unit ID (`missing_files=[]`, `extra_files=[]`).
- Every file has exactly one `^UNIT <id>:` line, with `<id>` equal to the file stem, one `^DOC:`
  line naming `01-boot-shim-bootstrap.md`, and one `grep` replay token.
- All 63 embedded grep commands were executed from the repository root; every one exits 0 and
  prints the referenced `UNIT` line (`bad=[]`).

### Check 4 — R4 events cover the full round and all chapters, unit events fresh

- Exactly one completed `full` event in R4: `REV-20261125-2B7AAE8E`, seq 268, 63 unique units,
  report `r4/full-r4.md`, `report_sha=b8c357f8...` matching the file.
- Six completed `T1-chapter` events, one per chapter:
  `REV-20261125-D17B8BA5` (1), `8D6C1128` (2), `494A6737` (3), `E8525F77` (4), `D7A2A432` (5),
  `18934273` (6).
- Six completed `T2-section` events, one per chapter:
  `REV-20261125-5B667F63` (1.0–1.6), `E0A80A39` (2.0–2.8), `7778C38E` (3.0–3.8),
  `3D1F0AD6` (4.0–4.12), `1EDB3D3D` (5.0–5.9), `C24298A9` (6.0–6.8).
- Per-unit `event_fresh()` evaluation over all 63 units reports
  `units missing fresh event: []`; the full, T1, and T2 events satisfy the current unit
  fingerprints and the `a09a84a75e96b5f43dcf363642b311324a8b4526` ancestor check.

### Check 5 — zero open ledger findings

- `python3 -I tools/review-units.py audit rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md`
  prints `open=0` for every one of the 63 units and ends with
  `review-units audit: OK（全部单元 open=0）`.
- `ledger_open_by_unit(defect-ledger.md)` returns `({}, [])`; no row uses disposition `②/⑤/⑥`
  and no `①` row has an empty verification cell.

### Check 6 — rewrite-exception reset is present in the state account

- `rewrite_exception = {'id': 'D-122', 'at': '2026-11-25T01:43:29',
  'scope': 'controlled rewrite', 'total_before': 3, 'full_round': 4}`.
- `full_rounds` contains n=1,2,3,4; n=4 points at `r4/full-r4.md` with sha `b8c357f8...`.
- `confirmation = {'active': False, 'completed': False, 'round': 4, 'fixes': 0}`.
- `trajectory_reviews` rounds are `[1, 2, 3]`; there is no round-4 record, so the pre-reset R4
  trajectory is cleared from the account before this review.
- `total_modification_rounds = 4`; the exception is the D-122 controlled rewrite recorded in
  `DECISIONS.md`.

## Residuals (outside the six checks)

- The global `python3 -I tools/review-units.py event verify ... --fresh` exits 1 with 16 errors,
  all against pre-reset `REV-20261124-*` `chapter-freeze` rows: duplicate `report_sha` values and
  `report_sha` mismatches against the current `CHAPTER-FREEZE.md`. There are 0 freshness errors,
  and none of the R4 `full`/`T1-chapter`/`T2-section` unit events is named in the failures. Those
  unit events are fresh for all 63 units, which is the check-4 assertion.
- The pre-reset 48-unit `trajectory-r4-register.md` remains as a historical index; the state
  account has no R4 trajectory entry, and the pre-reset 48-unit `trajectory-r4.md` is replaced by
  this report.

## Replay

```sh
python3 -I tools/review-units.py check rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md
python3 -I tools/review-units.py audit rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md
python3 -I tools/review-units.py stats rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md
sha256sum rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r4/full-r4.md
grep -c '^UNIT ' rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r4/full-r4.md
python3 -I tools/review-units.py event verify rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md --fresh
```
