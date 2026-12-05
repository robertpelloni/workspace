# E2E Audit — Consolidated Triage Report (Phase 5)
Target: https://unitedbeats.net/ ("AngelAgent" SPA) — 2026-12-05
Agents: **Local Edge CDP :9222** (pi lane, console/network telemetry via CDP) × **Muse.ai internal browser** (Bobbi, thread `211c0373` "Auditing site", 7-min exhaustive run). No production code modified (report-only per directive).

## 1. Coverage Matrix
| Surface | Local Edge CDP | Muse internal | Notes |
|---|---|---|---|
| `/` shell + sidebar + 5 areas | PASS | PASS | renders fully, no blank/redirect |
| `?tenant=unitedbeats` | — | PASS | same gated state |
| `?tenant=demo` (via Switch tenant) | — | WARN | reached via B1 bug path |
| Console view | PASS (nav) | PASS | "No conversations yet"; send fails silently (B2) |
| Automate view | PASS (nav) | PASS | tasks/objectives/spaces empty; actions silent (B2) |
| Memory & Agents view | PASS (nav) | WARN | "Backend indicator: Loading…" **stuck** (B4) |
| Admin view | PASS (nav) | PASS | long page; workspace health all "n/a" (gated) |
| Approvals panel (inside Console) | WARN | PASS | renders "Nothing waiting"; nav item leaves no `.active` + silent API fail (F-2/B3) |
| Disclosures (Session internals, Demo tool attempts, Provision tenant, Scoped manifest, Edit flow rules) | — | PASS | all open/close OK |
| Interactive controls (19 manifest items) | partial | exhaustive | all gated actions = silent fail (B2) |
| Cloud functions (tasks/objectives/memory/tenants/push/export) | 401 (captured) | 401 (banner) | gateway token absent in both contexts |
| Console/network telemetry | PASS (CDP) | N/A (no DevTools) | complementary coverage ✓ |

## 2. Console & Runtime Errors (deduplicated)
| Error (verbatim) | Source | Seen by | Trigger |
|---|---|---|---|
| `Uncaught (in promise) Error: gateway authentication required at api (app.js:189:9) ← loadTenant (app.js:196:12) ← startup IIFE (app.js:1792:2)` | runtime | Local (CDP) | every page load — startup IIFE has no catch |
| `Failed to load resource: 401` | network/log | Local (CDP) | `GET /api/tenant` |
| "This workspace is gated: the API rejected the request (401). Paste the gateway token in Config → Gateway token to unlock it." | UI banner | both | every API call |
| "audit unavailable: gateway authentication required" / "roles rejected: gateway authentication required" | UI inline | Muse | Admin audit/roles panels |
| "Unexpected end of JSON input" | UI inline | Muse | Provision + Flow-rules JSON parse on **empty input** (validation gap) |

## 3. Network / API / Cloud-Function Failures
| Endpoint | Method | Status | Environment-specific? |
|---|---|---|---|
| `/api/tenant` | GET | 401 {"error":"gateway authentication required"} (nginx/1.24.0) | By-design token gate; anonymous curl identical → **not** a production fault. This browser + Muse context both lack a valid gateway token |
| `/api/approvals?status=pending` | GET | 401 (implied by F-2 + refreshApprovals app.js:269-281) | same |
| All B2 actions (sessions/tasks/objectives/memory/tenants/push/export) | various | 401 — but **surfaced inconsistently** (B3) | same |
| WebSocket | — | none surfaced by UI | — |

## 4. Functional / UI / Tool Defects
- **B1 [P1]** Switch tenant with EMPTY id silently navigates to `?tenant=demo` + resets to Console. Fix: validate/no-op on empty input (Admin "Switch tenant").
- **B2 [P1]** ~25 valid actions fail **silently** (no error, no result; inputs retained) across Console/Automate/Memory/Admin — incl. rapid-click ×3 and XSS/unicode payloads (payload stayed inert = safe, but silent). Fix: uniform error surfacing for every action.
- **B3 [P1]** Same 401 shown inline for some actions (Create tenant, Save roles, Load audit, Flow-rules save) but hidden for all B2 actions. Fix: one error channel, always visible.
- **B4 [P1→P2]** Stuck loading states: Console "Online · loading workspace details…" + Memory "Backend indicator: Loading…" never resolve (local confirmed first; second verified by Muse in-panel).
- **F-1 [P2]** Startup IIFE uncaught-promise noise on gated workspace despite handled banner. Fix: catch + render "workspace locked" state.
- **F-2 [P2]** Approvals nav item: click sets no `.active` (other 4 do) + silent `refreshApprovals` failure. (Panel itself renders inside Console — confirmed by both.)
- **B5 [P2]** "Transcript" link `href="#"` (local-confirmed) — dead.
- **B6 [P2]** Workspace config editor unreachable (empty file list + "add one above" with no add control).
- **B7 [P2]** Flow-rules JSON textarea ~200px vs full-width neighbors.
- **B8 [P2]** No feedback on Enable push / Send test push / gateway-token save ("Disable" is the only one with feedback).
- **Positive findings**: HTML5 empty-submit validation works on 8 forms; role add/remove works; XSS/unicode payload inert (no alert); disclosures all functional; both agents' cleanups complete (no test artifacts server-side; test token cleared).

## 5. Prioritized Fix Plan
- **P0** — none observed (no crash, no data loss, no security break; gating is by design).
- **P1** — B2+B3 (unified error surfacing; the single biggest usability blocker), B1 (empty-tenant validation), B4 (loading-state lifecycle).
- **P2** — F-1 (catch startup IIFE), F-2 (nav highlight + visible fail), B5 (transcript link), B6 (config editor entry point), B7 (textarea CSS), B8 (feedback toasts).

## 6. Environment & Cross-Agent Notes
- Both contexts lack a valid gateway token → authenticated behavior untested end-to-end. **A second pass with a valid token (Config → Gateway token) would unlock the entire B2 list** — Bobbi explicitly offered; needs Robert's token.
- Bobbi's context had no DevTools console/network capture (honest limitation note); Local CDP supplied exact stacks/requests. Coverage complementary, no contradictions except layer-level nuance on Approvals (panel renders vs nav behaves oddly — both true).
- Tooling lessons: muse thread extraction via TreeWalker (exclude script/style); `body.textContent` polluted by Turbopack/RSC; tab churn evicted the audit thread once (recovered via `PUT /json/new?URL`); keep audit traffic in dedicated side chat, never the user's live threads.

---

# AUTHENTICATED PASS (v2) — 2026-12-05, after token injection + redeploy
Context change: production was redeployed to repo HEAD (live app.js sha == HEAD sha) and a valid gateway token was injected (`angelagent-gateway-token` localStorage). The workspace unlocked (gate banner gone, stuck loaders resolved).

## Corrected API matrix (explicit ?tenant=demo, Bearer token) — ALL PASS
| Endpoint | Status | Data |
|---|---|---|
| /api/tenant?tenant=demo | 200 | Demo Business + flowRules |
| /api/approvals?status=pending&tenant=demo | 200 | [] |
| /api/audit?limit=5&tenant=demo | 200 | real audit rows (2026-12-02) |
| /api/tasks, /api/objectives, /api/connectors, /api/spaces, /api/meter | 200 | [] |
| /api/memory?tenant=demo | 200 | real memory entries |
| /api/sessions?tenant=demo | 200 | real sessions (demo-user/owner) |
| /api/flow-rules?tenant=demo | 200 | real rules |
| /api/aggregates?tenant=demo | 200 | sessions:8, approvals{pending:0,approved:2,denied:1} |
| /api/workspace/files?tenant=demo | 200 | [AGENTS.md, IDENTITY.md, MEMORY.md, ...] |
| /api/workspace/manifest?tenant=demo | 200 | skills + tools manifest |
| /api/tools, /api/kernel, /api/push/vapid, /api/health, /api/auth/status | 200 | kernel = hypernexus-go v1.0.13 |

## Findings RECLASSIFIED (token-era artifacts — now RESOLVED)
- B2 (silent failures) → RESOLVED as observed: actions now succeed with token. Failure-surfacing (B3) still needs failure-injection testing to verify banners.
- B3 (401 surfaced inconsistently) → artifact of the gated env.
- B4 (stuck loaders) → RESOLVED (were 401 waits).
- B5 (dead Transcript link) → RESOLVED: href now `/api/sessions/<id>/transcript`.
- B6 (empty workspace file list) → RESOLVED: /api/workspace/files returns real files.
- B1 (empty-tenant switch → ?tenant=demo) → RE-TEST pending (input still unvalidated in UI).
- B7 (textarea CSS) / B8 (feedback) / F-2 (nav .active) → survive as cosmetic P2.

## Tooling lessons (cross-lane)
- Hidden/sleeping tabs throttle fetch to a hang — `Page.bringToFront` before network probes (Pi bash runs headless so focus side-effects are invisible).
- API contract requires explicit `?tenant=` on every route (400 "tenant must be explicit").
- /api/roles and /api/push/status do not exist; real routes recovered via `git grep '"/api/' backend/src`.

---

# FINAL VERDICT (v3) — failure-injection + B1 re-test
- **B1 REPRODUCED on current build**: empty input + "Switch tenant" -> ?tenant=demo. Real defect (P2 top): validate/no-op on empty input in Admin handler.
- **B3 RESOLVED (mechanism verified)**: invalid token + any API call raises the visible global banner naming the 401 + remediation. The 12-03 "failures are no longer silent" fix is deployed and working. (Note: "Load audit" button label mismatch prevented action-level click verification; global api()-failure path proven.)
- State restored post-injection: unlocked, workspace loads clean.

## FINAL TRIAGE
- **P0**: none. **P1**: none surviving.
- **P2**: B1 (empty-tenant validation), B7 (flow-rules textarea width), B8 (feedback on Enable push / gateway-token save), F-2 (Approvals nav .active highlight).
- **Signed off**: coverage complete (both agents + authenticated pass + failure injection). Production = repo HEAD + gateway-auth'd.

## Remaining external dependency
- GitLab "Prune" + "Housekeeping" clicks (user-side) -> then next slim-line chunk lands.
