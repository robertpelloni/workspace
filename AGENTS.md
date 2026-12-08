<!-- [HYPERNEXUS_AUTO_INJECTED] -->
> [!IMPORTANT]
> You are running within the HyperNexus environment. You MUST use your available tools frequently and proactively for researching, editing, executing, and validating your work. Always prioritize tool execution.

<!-- [TORMENTNEXUS_AUTO_INJECTED] -->
> [!IMPORTANT]
> You are running within the TormentNexus environment. You MUST use your available tools frequently and proactively for researching, editing, executing, and validating your work. Always prioritize tool execution.

# Agents Protocol

> **CRITICAL: ALL AGENTS MUST READ `docs/UNIVERSAL_LLM_INSTRUCTIONS.md` BEFORE PROCEEDING.**


This file serves as a reference point for multi-agent workflows (Claude -> Gemini -> GPT).








1.  **Handoffs:** Agents communicate primarily through `HANDOFF.md`. When your turn finishes, document exactly what you did, what failed, and what the next agent must do.
2.  **Specializations:**
    *   **Gemini:** Speed, recursive scripts, massive context processing, repo maintenance.
    *   **Claude:** Deep implementation, UI/UX perfection, documentation, styling.
    *   **GPT:** Architecture, systemic debugging, strict type enforcement.
3.  **Iteration Cycle:** Read -> Strategize -> Execute -> Validate -> Commit -> Handoff. Never stop the party.


## Brain — Agent Memory

This project uses Brain for agent memory management.

**Start here when orienting:** Read `.memory/main.md` for the project roadmap, key decisions, and open problems.
Read `.memory/AGENTS.md` for the full Brain protocol reference.
Tools: memory_commit, memory_branch (create/switch/merge)

## Protocol Sync Guardrail (added 2026-12-07 after two repo wipes)
The `sync_protocol_*` scripts forward-merged branch lists blindly; twice an empty-tree marker branch (or a broken "track" commit that reported file counts while committing nothing) was merged over a full project (ddc #277, Simply-Love-SM5 #336). Rules for ANY agent doing Protocol-style sync merges:
1. **Never merge a branch whose tree is empty or below half of the target branch top-level entries.** `backup/*-docs-delete` style branches are deletion markers, not features.
2. **After a merge, before pushing: tree-check the result.** If top-level entries dropped below half versus the merge first parent, abort the push and investigate (see `unitedbeats/tools/check-pins.mjs` treeHealth for the reference check).
3. The `run()` in all `sync_protocol_*` scripts now enforces rules 1 and 2 automatically (2026-12-07: `patch_protocol_merge_guard.py` blocks empty/shrunk merge sources, `patch_protocol_push_guard.py` blocks pushes of merge results whose tree shrank past half - note both probes use parent SHAs, never `HEAD^1`, since caret is the cmd.exe escape character). Copy BOTH guards into any NEW sync tooling.

## Live-Lane Operation Guardrail (added 2026-12-07 after check-pins kept flagging an active rename as "drift")
`tools/check-pins.mjs`'s "pin drift - pin bump safe once verified" verdict is a HYPOTHESIS, not authorization. Before bumping any pin or pulling any submodule: (1) `git status` the submodule AND its superproject — a staged rename (`R  aicrm -> coreconsole`), modified `.gitmodules`, or any uncommitted operation means **another lane is mid-flight: hands-off**; (2) watch for movement across checks (checkout advancing between runs = active lane, not stale drift); (3) re-check later rather than forcing convergence. Racing a live operation corrupts their work and the pin chain both. Observed 2026-12-07: the UnitedCore aicrm->coreconsole rename stayed staged across 3+ hourly cycles while its checkouts advanced steadily — every "drift" report in that window was the lane working, exactly as designed.
