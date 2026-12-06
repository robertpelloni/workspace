# unitedbeats.net E2E Audit — Findings (cycle 2, 2026-12-05)
Local Edge CDP sweep v2 (pi-ub-sweep2.mjs) — per-view telemetry, correct `button.nav` selector.

## Confirmed working
- View navigation: Console / Automate / Memory & Agents / Admin all switch + set active nav state (3s settle, zero console/network faults during transitions).
- SPA shell renders (sidebar + 19 controls) without hydration issues.

## Findings
### F-1 [P2] Startup uncaught rejection noise on gated workspace
- `GET /api/tenant` → 401 {"error":"gateway authentication required"} (nginx/1.24.0, JSON).
- Stack: `api (app.js:189:9)` ← `loadTenant (app.js:196:12)` ← startup IIFE (app.js:1792:2).
- Classification: **by-design workspace gating** — app banner explains "paste the gateway token in Config → Gateway token to unlock it"; anonymous curl returns same 401. Environment-specific (this browser's Config lacks a valid token), NOT a production fault.
- Real (small) defect: `api()` shows the banner AND throws → the startup IIFE `(async () => { await loadTenant(); ... })()` has no catch → uncaught promise rejection every load. Fix: wrap IIFE in try/catch → render a "workspace locked" state instead of console noise. Also `loadTenant` failure silently kills `api("/api/sessions")` + session boot.
- NOTE: per directive safety gate, did NOT attempt to locate/bypass any gateway token — auth-gated by design.

### F-2 [P2] Approvals nav item leaves no active state
- Clicking `button.nav` "Approvals" registers but no nav button gets `.active` (Console/Automate/Memory & Agents/Admin all do). Not a modal/drawer. Panel-vs-sidebar detection inconclusive (sidebar text overlap). Verify in Phase 3: does the Approvals panel actually render (paused-actions list/empty state)?

## Method corrections (steer log)
- Sweep v1 clicked wrapper `div`s matching label prefixes → phantom "views don't switch" (would have been a false defect report). v2 uses `button.nav` + `button.nav.active` verification. Lesson: verify the click TARGET's tag/class, not just that a click happened.
- `body.textContent` includes <script> payloads (Turbopack/RSC) → thread extraction must use TreeWalker excluding script/style. `document.textContent` is always empty. Async IIFEs unsupported in pi-cdp-eval.mjs (use two-step sync calls).

## Cross-agent (Muse.ai) status
- Audit prompt delivered as message bubble in thread f4d3a268 (occurrences=1, verified).
- NO response after ~35 min; no typing indicator. Nudge sent (context-tagged).
- Stray unrelated line in thread ("Church run — print file v2 with door sheets") = possible cross-lane thread contamination (known shared-CDP hazard) — flagged, not mine.

## Other live-Edge observations (other lanes' scope)
- Excel Legacy CRM tab on a 404 page (`/site/agent-hank-mendez`) — defect candidate for that lane.
- Two duplicate muse.ai tabs on the same thread = churn hazard.

## Cycle 3 (2026-12-05)
- **F-2 root cause**: `refreshApprovals()` (app.js:269-281) calls `api("/api/approvals?status=pending")` → 401 under missing gateway token → nav click fails SILENTLY (no panel switch, no .active). Downstream of F-1; distinct UX defect = silent failure instead of "workspace locked" state. Fix: view routers must catch api() failure and render the gate banner + keep nav state consistent.
- **Muse.ai coordination**: dispatch MOVED out of the live covers thread (f4d3a268 — user's active session, stop posting there) into dedicated side chat `muse.ai/thread/211c0373-a0cf-409b-ae89-829f7f358124` ("Auditing site"). Bobbi ACKED + actively crawling (live logs: "Scrolling to push and token controls", "Open browser"); promised full structured report "no sampling". Tab churn evicted the thread tab once — reopened via `PUT /json/new?URL` (GET rejected).
- GitLab slim-line: staged refs cleared to make LFS unreferenced; awaiting user's "Reduce repository size" click.

## Cycle 4 (2026-12-05) — PHASE 5 COMPLETE
- Muse (Bobbi) delivered full structured report (7-min exhaustive run): bugs B1-B8 + explicit tooling limits (no DevTools in its context). Raw report: muse-report-raw.json.
- Cross-verified locally: B5 (Transcript href="#") CONFIRMED; B4a ("loading workspace details" stuck) CONFIRMED; B4b/B6 in other panels (not contradicted).
- Reconciled F-2 with Muse's model: Approvals = panel INSIDE Console (renders fine) but nav item leaves no .active + silent refreshApprovals 401 → severity P2 (nav highlight + visible fail), not dead panel.
- NEW bug from Muse: "Unexpected end of JSON input" on EMPTY input in Provision + Flow-rules JSON (validation gap) → P2.
- Consolidated deliverable: qa-audit-2026-12-05/AUDIT-REPORT.md (coverage matrix, dedup console errors, network/API table, B1-B8 + F-1/F-2 defects, P0-none/P1/P2 fix plan).
- BLOCKER for full authenticated audit: valid gateway token (Config → Gateway token). Bobbi offered second pass once supplied.

## Ops investigation (2026-12-05 late): HyperNexus L2 memory latency convoy — ROOT CAUSE
Symptom: hypernexus_add_fact/memory writes time out; system_status shows "L2 memory: ?".
Kernel healthy (hypernexus-go v1.0.95, 5h+ uptime) but memory routes bimodal:
- POST /api/memory/add: p50 47ms | p95 27.5s | max 51.4 MINUTES | avg 703s (2474 calls)
- GET /api/memory/list: p50 477ms | p95 40s | max 32.5 MINUTES
- GET /api/memory/status: max 188s; fts-search: 87 errors; cold-archive/count: 35 errors
Mechanism (convoy): summed request time >> wall-clock -> requests queue behind one long-held lock.
Code: agent_memory_local.go - `agentMemoryMu serializes in-process read-modify-write cycles on
memories.json` (44MB+ per its own comment); store path = <WorkspaceRoot>/.hypernexus/agent_memory/.
Live store FOUND: C:/Users/hyper/workspace/HyperNexus/.hypernexus/agent_memory/memories.json
(10.6MB, 29,957 entries, rewritten under the mutex INSIDE the HyperNexus repo git tree).
Contributors: git/pi-lens/AV scanning a hot 10MB JSON in an actively-committed repo; .gitignore
contradiction in workspace repo (line 22 "intentionally tracked" vs lines 188-189 ignore rules,
mid-edit by the sanitization lane).
NOT the embedder: ONNX model missing (%LOCALAPPDATA%/HyperNexus/models/all-MiniLM-L6-v2) but that
path fails fast to simpleEmbed/nil - no blocking. Side effect: vector search fully degraded (0 rows).
Handoff to HyperNexus lane (already fixing memories.json spam per code comments):
  1) move store out of the git tree (data dir), 2) shrink lock scope (append/journal instead of
  full-rewrite), 3) optionally install the ONNX model to restore vector search.
Restart not performed: launcher identity unknown (process opaque, no service wrapper), shared by
33 harnesses; start.bat is restart-safe (health-checks first) when the lane chooses to.
