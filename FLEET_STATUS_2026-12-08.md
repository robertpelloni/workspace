# Fleet & Product-Line Status — 2026-12-08 (pi lane: Omnifeed cycle + portfolio sweep)

Compiled from live checks today. Scope: Tier-1 Omnifeed (`newz`) release cycle through **v1.0.20**, plus the Tier-3 portfolio warming slice across the workspace repos. Everything below is from commands run today; nothing second-hand.

## Workspace & priority map (activity-tiered, verified today)

- **Tier 1 — Core:** `newz` (Omnifeed) — v1.0.7→v1.0.20 released today across 14 pushes; backend + frontend live and healthy; desktop installers (NSIS + MSI) building.
- **Tier 2 — Active supporting (commits ≤ 7 days, several dirty = lanes mid-flight — untouched by this sweep):** AngelAgent, HyperNexus2old-slim (dirty 52), bobsgameonlinejava_fix (dirty 7), element-web, freellm (dirty 19), hax, ios_transfer, mcpenetes, metamcp, multimousergy, superdawmcp, unitedbeats (dirty 12), unitedcore, warp, claude-mem, hermes-agent, marketing_agent, antigravity-autopilot, HyperNexus2old-rewritten (dirty 19), mcp-video-editor-plugins.
- **Tier 3 — Long-horizon (November-stale; warmed today):** timidity, odcnn, bobzilla, bobmani, bobsgameonlinejava, ksm-v2, jules-autopilot, unitedbeats_hypernexus_gtm, unitedbeats_site, dance, hyperbeat, masterbeat, bobsaver_fix, bobsaver_light.

## Tier-3 warming slice (baseline effort — read-mostly, non-destructive)

- **"Tons of unmerged feature branches" verdict:** the branch inventory says otherwise — every feature branch checked (`cvs`, `feat/polygon-lasso-*`, `fix/stale-lib-submodules`, `port-cpp-puzzle-logic-*`, `sdvx-ex-score-ars-*`, `consolidated-dashboard-system-tray-*`) has **0 unique commits** vs its main line. They are already merged or ancestor-equal. Nothing to forward-merge; nothing lost.
- **The real drift cause was detached HEAD:** 6 clean repos were sitting detached and are now re-anchored to their primary branch (bobzilla, bobmani, dance, hyperbeat, masterbeat, unitedbeats_hypernexus_gtm → main; timidity → cvs). All re-anchored repos verify in sync with origin (`behind:0 ahead:0`).
- **Dirty detached repos left untouched** (other lanes' in-flight work): odcnn (19 files), ksm-v2 (12), bobsgameonlinejava (7), jules-autopilot (2), unitedbeats_site (1). They need their owning lane to finish/commit before re-anchoring.
- **bobmani (umbrella meta-repo: Simply-Love-SM5, arrowvortex, beatoraja, bobmania, ksm-v2 submodules):** top-level submodules repaired and clean via `submodule update --init --recursive`. One deep vendored pin is unfetchable: `ksm-v2/kshootmania/ThirdParty/SQLiteCpp/googletest` @ `063de7e…` no longer exists upstream. Needs a deliberate pin bump in that chain — NOT a blind re-pin. Documented here as the open dependency item.

## Omnifeed / newz lane (Tier 1) — today's releases

- **v1.0.7–v1.0.20** (14 pushed releases): fetch parallelism + pubDate parsing; the blank-dashboard failure family (4 root causes, all closed, one-check diagnostic in MEMORY.md); Dashboard decomposition (2183→~1830 lines, 3 feature hooks); mobile styling + responsive tests; system-tray lifecycle fixes (inoperable menu, silent kill failure, launch-vs-ready); real pystray tray icon + below-normal priority for spawned services; Windows installer bundling wired (NSIS + MSI); full tooltip coverage (28 controls); toolbar value-ranking (Sync Ingestion leads the control bar).
- **Live health (checked today):** backend v1.0.20 `healthy` (268 articles / 132 topics), frontend serving, API sweep 19 calls / 0 non-2xx, full tray stop→start lifecycle green.
- **Process hardening in place:** bash `nohup` for service survival across turns, chunk-hash-vs-disk stale-server diagnostic, eslint build-output ignores, advisory-tier lint noise documented so successors don't chase it.

## Open items

1. **Edge CDP :9222 audit** — needs an Edge relaunch that touches Robert's tabs; awaiting go/no-go. Harness (`scripts/qa_cdp_audit.py`) is ready.
2. **Muse.ai dual-agent audit + multi-model consensus** — parked on Robert's channel decision (direct browser dispatch publishes chat content publicly; the SEND_EMAIL-only lane stays private to robertpelloni.com).
3. **googletest vendored pin** in bobmani→ksm-v2→SQLiteCpp chain (above).
4. **Dirty Tier-3 worktrees** need their owning lanes to commit before detached-HEAD re-anchoring.
