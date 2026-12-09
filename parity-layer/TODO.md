# TODO — Parity Layer

Immediate tasks and bug fixes. Long-term milestones live in `ROADMAP.md`.

## Blocking

- [ ] **Muse.ai login required** — `https://muse.ai` is behind an auth wall (no chat input, only "Log in / Continue"). Master Directive §2 multi-model consensus cannot post until an account is authenticated. User action required; agent will not create accounts or set passwords.
- [ ] **Competitor shortlist sign-off** — `docs/ai/design/COMPETITOR_SHORTLIST.md` §4. Gates all parity work.

## Tools

- [x] `tools/cdp_audit.py` — route crawler + defect collector (Runtime/Log/Network listeners before navigation, own tab, read-only, below-normal priority).
- [x] `tools/muse_probe.py` — read-only Muse.ai DOM probe.
- [ ] Add interaction-level testing to `cdp_audit.py` (controls, forms, MCP calls, WS/SSE). Route-load coverage is complete; interaction coverage is not.

## Verification state (2026-12-09)

- HyperNexus dashboard `:7779` — **103/103 routes pass**, 0 console errors, 0 uncaught exceptions, 0 hydration mismatches, 0 4xx/5xx, 0 broken assets. Covers route *load* only.
- Known crawler false positive, now fixed: `Document: net::ERR_ABORTED` was inflating 89/103 routes to "fail". Filtered via `canceled` / `ERR_ABORTED`.

## Gap extraction (§1.4)

- 87 `/dashboard/*` pages with heavy overlap: 8 observability pages, 4 memory pages, 4 session pages all answering the same questions. Consolidation target documented.
- Check for **orphaned routes** — pages not linked from the nav shell. Not yet determined.

## Portfolio hygiene

- [ ] 5 detached-HEAD repos with uncommitted work need inspection before any checkout: `HyperNexus2old-rewritten` (19 dirty), `odcnn` (19), `ksm-v2` (12), `jules-autopilot` (2), `bobsgameonlinejava`. Names suggest backup clones — verify before touching.
- [ ] Complete the 36-repo git sweep (previous run timed out at 300s).
