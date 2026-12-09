# TODO — Parity Layer

Immediate tasks and bug fixes. Long-term milestones live in `ROADMAP.md`.

## Blocking

- [ ] **Muse.ai login required** — `https://muse.ai` is behind an auth wall (no chat input, only "Log in / Continue"). Master Directive §2 multi-model consensus cannot post until an account is authenticated. User action required; agent will not create accounts or set passwords.
- [ ] **Competitor shortlist sign-off** — `docs/ai/design/COMPETITOR_SHORTLIST.md` §4. Gates all parity work.

## Tools

- [x] `tools/cdp_audit.py` — route-load crawler + defect collector (Runtime/Log/Network listeners before navigation, own tab, read-only, below-normal priority).
- [x] `tools/affordance_audit.py` — interaction-level: dead links, stub/noop controls, unlabelled icon buttons, disabled-with-no-reason, edge input (`[QA-AUDIT-TEST]`, cleared after).
- [x] `tools/muse_probe.py` — read-only Muse.ai DOM probe.
- [ ] Fix the 385 `disabled_no_reason` + 33 unlabelled/stub controls (§3A Zero-Ambiguity Affordances).
- [ ] Surface or delete the 37 orphaned dashboard routes.
- [ ] Remove dead `src/components/Sidebar.tsx` (32KB, never imported).

## Verification state (2026-12-09)

- HyperNexus dashboard `:7779` — **103/103 routes clean on load**, 0 console errors, 0 uncaught exceptions, 0 hydration mismatches, 0 4xx/5xx, 0 broken assets.
- **Interaction-level audit** (`tools/affordance_audit.py`) — 103 routes, 0 console errors during interaction, but **451 affordance defects** against §3A:
  - `disabled_no_reason` **385** — disabled controls that just grey out with no `title`/`aria-describedby` explaining *why* or *how to enable*. Worst: `/dashboard/memory` (33), the 21 MCP pages (11 each).
  - `unlabelled_icon` **33** — icon-only buttons with no accessible name at all.
  - `stub_noop` **33** — visible buttons with no accessible name.
  - `dead_links` **0** — the 12 in the first run were logo/home self-links.
- Known crawler false positive, now fixed: `Document: net::ERR_ABORTED` was inflating 89/103 routes to "fail".

### Detectors lie — validate before reporting

Five counts this session were wrong on first read. The affordance probe needed a
real **accessible-name** resolver (`aria-labelledby` > `aria-label` > `title` >
innerText/textContent incl. `.sr-only` > `img[alt]` > `svg<title>`). Without it,
147 of 180 `stub_noop` were false positives and 12 dead links were logo links.
The corrected run *raised* `disabled_no_reason` from 173 to 385 — a broken
detector does not only over-report.

### Gap extraction (§1.4)

- **37 of 87 dashboard pages are referenced nowhere in `src/`** — true orphans,
  including 10 of the 21 MCP pages. Reachable only by typing the URL.
- `src/components/Sidebar.tsx` is **32KB of dead code** — never imported by
  anything. Only "Sidebar" hits elsewhere are comments inside views.
- `src/app/dashboard/layout.tsx` is 15 lines with **no navigation at all**.
- 87 `/dashboard/*` pages with heavy overlap: 8 observability, 4 memory,
  4 session pages all answering the same questions.
- Note: `mcp-sidebar-nav.tsx` named by pi-lens does **not exist** in `apps/web`,
  and `layout.tsx` has no line 16. Those findings were stale.

## Portfolio hygiene

- [ ] 5 detached-HEAD repos with uncommitted work need inspection before any checkout: `HyperNexus2old-rewritten` (19 dirty), `odcnn` (19), `ksm-v2` (12), `jules-autopilot` (2), `bobsgameonlinejava`. Names suggest backup clones — verify before touching.
- [ ] Complete the 36-repo git sweep (previous run timed out at 300s).
