# Omni-Workspace Memory

*Last Updated: 2026-11-15 (v5.313.0 — Protocol #304)*

## Operational Facts & Standing Guardrails

- **Always-Deploy Rule (2026-11-13+):** Every Executive Protocol close-out verifies `build.bat` (`4 OK, 0 failed`), preserves all compiled `.exe` binaries (never clean/purge), updates `VERSION`, `VERSION.current`, `VERSION.md`, `build.bat`, `start.bat`, `CHANGELOG.md`, `HANDOFF.md`, `TODO.md`, `ROADMAP.md`, regenerates `STRUCTURAL_MAP.md` & `SUBMODULE_DASHBOARD.md`, and pushes root `0/0` vs `origin/main`.
- **Published-Only Pincheck Guard:** Never stage a submodule pointer in root unless `git branch -r --contains <HEAD>` succeeds inside that submodule (`pincheck == 0` unpublished mandatory).
- **Working Git Binary on Windows (`PINK`/`BOBPC`):** System `C:\Program Files\Git\mingw64\bin\git.exe` lacks `git-remote-https`. Prepend GitHub Desktop's git (`C:\Users\hyper\AppData\Local\GitHubDesktop\app-3.6.11\resources\app\git\cmd`) to `PATH`.
- **GitHub Auth Hygiene:** The OS-level `GITHUB_TOKEN` env var is a burned token that breaks HTTPS pushes on `Maestro`, `bobmani/ksm-v2`, `electricsheep`, and `neverball`. Unset `GITHUB_TOKEN` (to fall back to Windows Git Credential Manager) or load the valid `robertpelloni` token per-shell from gitignored root `.env` without ever printing or committing it.
- **Disk & Build Cache Hygiene:** Keep Go build caches on `D:\agent-cache` (`GOCACHE=D:\agent-cache\go-build`, `GOTMPDIR=D:\agent-cache\go-tmp`) and run background builds/daemons at `BelowNormal` CPU priority so interactive desktop work is never starved.
- **Sibling Submodule Lanes:** Respect active sibling agent lanes (`HyperNexus`, `HyperNexus2old`, `unitedbeats_site`, `fwber`, `realestatecrm`, `marketing_agent`, etc.). Leader sync fetches/monitors `HyperNexus` without modifying its shared working tree.

## Infrastructure & Control Plane Ports

- **`:2999` — Consolidated Workspace Control Center** (`research/workspace-orchestrator`, `start.bat dashboard` / `start.bat tray` / `start_dashboard_tray.bat`): Single-page monitoring & process orchestrator + native `.NET NotifyIcon` Windows system tray controller (`tray_controller.ps1`).
- **`:7778` / `:7779` — HyperNexus Engine & Web UI**: Go control plane API, supervisor, and cross-session memory/scratchpad bus (`node HyperNexus/addons/shared/session-bus.mjs`).
- **`:8082` / `:3006` — Jules Autopilot API & UI**: Fleet session dispatcher and PR monitor.
- **`:9222` — MS Edge CDP Bridge**: Browser session coordination (`node HyperNexus/addons/shared/cdp-bridge.mjs`) linking Bobbi (`muse.ai`), Gemini, and ChatGPT web threads.

## Organization & Production Deployments

- **GitHub Org Migrations:** `fwber` -> `FWBerLLC/fwber`; `unitedbeats_site` -> `UnitedBeatsLLC/unitedbeats_site`; new B2B GTM repo `robertpelloni/unitedbeats_hypernexus_gtm` (`v0.1.0`).
- **United Beats Production (`unitedbeats.org` on Hetzner `/var/www/unitedbeats`):** WordPress (`PHP 8.4-FPM` + MySQL `unitedbeats_wp`) running custom `UnitedBeats Legacy` theme (`v1.4.0`), preserving the verbatim 100vh legacy memorial & star/nebula canvas (`79 souls`, `Kourlos` spelling fixed) above 10 live B2B/project pages (adult properties kept off public menu to protect Google AdSense & enterprise B2B conversion).

- **2026-12-07 — AngelAgent R-3 complete (v0.43.13): tenant teardown + a systemic 500 fix.** `POST /api/tenants/teardown` (the recorded spec's exact route) does the delete-by-registry clear; the audit entry survives the clear (deletion without a trail = tampering). Testing it exposed a REAL pre-existing bug: `tenantOf()` returned `null` for unknown `?tenant=` with the comment "handlers 404", but 12+ handlers dereferenced `t.id` directly → any unknown tenant id was a **500**. Central fix: `tenantOf` throws its established 404 status-error, healing all 34 callers at once. **Lesson: a contract comment ("handlers 404") is not a contract unless callers are swept — one null-returning helper used by 34 handlers needed exactly one central throw.** Gotchas: the tenant registry seeds a `demo` tenant (emptyDb is empty but the boot seeds), so "last tenant" rails must be seed-aware (assert the invariant, not a count); ssh to the box is via the `hetzner` alias in ~/.ssh/config (bare root@unitedbeats.net fails host-key check). Live loop proven on production: create [QA-AUDIT-TEST] tenant via open signup → tear down → clean 404. Zero junk persists. Next: R-4 (agent-key capture field in onboarding).

- **2026-12-07 — AngelAgent pre-customer roadmap COMPLETE (R-1/R-3/R-4), v0.43.14.** R-4 landed a browser-side key-custody vault (localStorage `angelagent:keycustody:<tenantId>`): signup key rows capture inline, Admin → tenants → Key custody panel lists/copies/exports/re-imports. Architectural rule confirmed by the code: **the server keeps ONLY public halves (`registerAgent` takes `publicKeyPem`); private keys never touch the server** — the custody test fail-closed-scans the module for any api()/fetch() carrying key material. Gotcha: a doc merge dropped R-5/R-6 from ONBOARDING's gap list mid-sentence (caught + repaired) — when closing one gap in a numbered list, re-read the whole list. Remaining gaps (post-customer): R-2 disconnect warnings, R-5 service-account-address capture, R-6 stakeholder import.

- **2026-12-07 — AngelAgent P1 tenant-isolation bug found+fixed (v0.43.16) + a store-race ops lesson.** The heartbeat pre-warm automation's channel-membership gate exposed that `provision.js` + the connector-claim registered agents WITHOUT `tenantId` → `registerAgent`'s "default" fallback put every provisioned agent outside its tenant → cross-tenant send gating was comparing "default"!=="default" (customers could message each other) AND R-3's teardown sweep silently missed every agent. Fixed at both call sites; 4 test suites had encoded the bug (unscoped coordinators vs tenant-pinned pairings) and now assert the real contract. **Ops lesson: out-of-band edits to a live store file are clobbered — the running process holds the db in memory and save()s its stale snapshot over external changes (deleted orphans reappeared!). Data repair = pm2 stop → edit → pm2 start.** Production cleanup done: re-scoped 3 unitedbeats agents, tore down 2 lingering QA tenants via R-3, deleted 11 orphans (25→14 agents). Pre-warm itself: two-leg self-closing ([QA] warm dispatch + Gate-3 reject-notice via engineered post-formation visibility drift — formation blocks unsafe topics outright).

- **2026-12-07 — AngelAgent version-numbering collision (multi-lane) + R-2 bureau notice (v0.43.22).** Two lanes bumped the shared VERSION.md series concurrently: the memory-backend lane documented 0.43.13–0.43.19 in CHANGELOG.md while the R-series commits carried the SAME labels (0.43.13–17) with no entries, and R-1's commits claimed 0.43.20 — three numbering series, one file, and I echo-bumped without reading the current value. **Lesson (repeat of the cross-lane stomping class): VERSION.md is a shared mutable file — ALWAYS read it before bumping; the CHANGELOG is the arbiter of what shipped; reconcile by documenting (never rewrite commit history).** Reconciled: 0.43.20 (R-1 entry) + 0.43.21 (R-series consolidated, collision noted) + 0.43.22 (R-2). Also: `node --test` multi-file runs hit transient `spawn UNKNOWN` under workstation pressure — retry before believing a file-level failure (23/23 on retry). R-2: the staleness flag existed server-side but the UI buried it as "(stale)" text — the bureau notice now names disconnected integrations + since when at workspace level (anti-silent rule applied to liveness).

## bobfilez tray + server lifecycle verified (2026-12-08, v6.5.167 cycle)
- `bobui_web/tray.py` (147 lines, pystray + tkinter fallback) audited and run
  live: controls = open unified/React UI, status notify, restart, logs, quit
  (`/api/quit` + port-free wait). Stop→down→start→up lifecycle test passed.
  Duplicate-spawn guard verified against an externally started server (log
  unchanged; the 4 historical EADDRINUSE entries predate the guard).
- Host quirk: `powershell Start-Process` fails with "Item has already been
  added. Key in dictionary: 'Home' ... 'HOME'" when the env has both cases —
  launch background processes from bash or cmd on this host.
