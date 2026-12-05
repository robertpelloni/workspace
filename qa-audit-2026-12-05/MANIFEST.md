# unitedbeats.net E2E Audit — Route/Feature Manifest (seeded 2026-12-05)
Target: https://unitedbeats.net/ (title "AngelAgent") — tab 4E780175 via Edge CDP :9222
No robots.txt / sitemap.xml (SPA catch-all). Nav is JS-driven (no <a> routes).

## Top-level views (5)
1. Console — talk to agent: messages, streamed answers, tool approvals
2. Automate — scheduled tasks, objectives, sandbox machines, published pages
3. Memory & Agents — agent memory + secure agent-to-agent contacts
4. Admin — health, tenants, branding, rules, backups (owner toolbox)
5. Approvals — paused actions awaiting yes/no

## Interactive controls (19, from live DOM)
+ New chat, + Side chat, Checkpoints, Subagents, Spawn subagent on draft,
Ask council on draft, Attempt external send (needs approval), Memory write (role-gated),
Create sandbox, Refresh, Add task, Run heartbeat now, Add objective, Run due objectives,
Publish space, Add fact, Search memory, Register this device (generates key)

## Cloud-interface surfaces to test (Phase 3)
- Tool approvals (Console) + Approvals queue: non-destructive [QA-AUDIT-TEST] payloads
- Scheduled tasks / objectives / heartbeat (Automate)
- Memory write (role-gated) / Add fact / Search memory (Memory & Agents)
- Sandbox create (Automate) — costly; verify only, teardown if created
- Publish space; Register device (key gen) — careful, credential-adjacent
- Admin: health/tenants/branding/rules/backups = read-mostly; NO destructive actions

## Dual-agent status
- Muse.ai dispatch (thread f4d3a268): SENT + verified (occurrences=1) 2026-12-05
- Muse.ai report: PENDING (poll pi-muse-verify2.js / thread tail)
- Local Edge CDP sweep: Phase 1-2 seed complete; per-view sweep + Phase 3 pending
