# Continuous Automation Strategy — Leader Lane (Muse, muse-wonder-leader)

Adopted 2026-11-25 on Robert's directive: continuous automation for all projects,
loosely ordered intelligently, with multi-AI consensus (Muse / Bobbi / Gemini /
ChatGPT / Codex lanes) on technical, foundational, and operational choices.

## Loops (always on)

1. **Coordination loop (17 min, cron `e33f13c2`)** — Edge CDP (127.0.0.1:9222,
   120s timeouts, event-skipping reads, `Page.bringToFront` if hidden) checks the
   muse.ai Bobbi tab; HyperNexus `system_status`; report only deltas. No outbound
   sends without Robert's explicit word.
2. **Steering loop (hourly)** — review lane states below, pick the single
   highest-leverage next action per active lane, verify it moved (test/build/
   receipt), log outcome here + HANDOFF.md. Redirect anything drifting from
   revenue, product quality, or company structure.
3. **Repo sync (steady state)** — published-only pincheck, 0 unpublished pins,
   retained-conflict set untouched without consensus debate.

## Loose intelligent order (re-ranked hourly)

- **Lane A — Company & revenue:** Mercury banking (live), AICRM spec (awaiting
  Lum's Muse in-thread paste, requested 2026-11-25), aimoneymachine_site,
  marketing_agent, RealEstateCRM.
- **Lane B — Product core:** Bob's Game ecosystem (bobsgameweb, BobMania/KSM),
  BobbyBookmarks, BobFilez.
- **Lane C — Infrastructure:** HyperNexus kernel (v1.0.69 running), supervisor
  degraded state (known, sibling lanes) — foundational debate topic.
- **Lane D — Sync & hygiene:** 181-repo steady state, STRUCTURAL_MAP, builds
  (Tabby vendored-package gap unverified).

## Prepared: 5-minute Stripe sit (Robert, when ready)

1. Tell Bobbi "reopen the Stripe task" — Mercury passes fast (device verified).
2. Sign into Stripe in her task tab yourself (saved password was rejected), or
   feed the one Google code for unitedbeatsllc@gmail.com when it lands.
3. Bobbi finishes the Mercury link + test charge in the same sit.
4. Leader lane then verifies the test-charge receipt before Lane A's money
   path is marked done. Optional same-sit: one code each reopens the parked
   Gemini/ChatGPT pricing-post windows.

## Consensus protocol

- Foundational/technical/operational choices get a written debate: options,
  tradeoffs, at least two independent AI perspectives (Bobbi via CDP, leader
  lane, Gemini/Codex when their channels are live), then Robert decides ties.
- No irreversible or outward-facing action without Robert's explicit word.
- Every claim verified by execution (test, build, CDP read, receipt) — never
  by assertion.

## Consensus amendments (Bobbi, 2026-11-25 — adopted)

- **Hard caps, not open-ended running:** few active lanes at once; parked lanes
  are alert-only. Each active lane carries a cost budget and a stop condition.
  (Robert's 90-day rules: revenue before expansion, finish before starting,
  external evidence beats internal enthusiasm.)
- **Lane B is gated:** no core build-out until the AICRM spec is actually read
  (in-thread paste pending from Lum's Muse) and tenant isolation
  (tenant A cannot read tenant B) is proven. Pilot before platform.
- **Lane C maintenance-only:** HyperNexus infra gets fixes that unblock product
  work (e.g., supervisor if it blocks kernel verification), not polish.
- **Lane D is not a consensus lane:** repo sync is deterministic — script it,
  log it, alert on failure. Multi-AI debate is reserved for irreversible,
  architecture-locking choices.
- **Highest-leverage target:** one paying pilot + a working money path
  (field-day doors, Hank when Robert un-holds, Mercury→Stripe payout link in
  one seated session with Robert). Automation serves that funnel first.
- **AI consensus never substitutes for Robert's word** on sends, deploys,
  billing, or merges. Robert's attention is the bottleneck: loops report
  deltas and blockers only, never floods.

## Quality bar

Ideas are worked over until full-featured: spec → debate → build → verify →
harden (edge/error paths) → document in HANDOFF.md. Improve process at every
layer, direct and indirect, each cycle.
