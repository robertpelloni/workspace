# Dashboard Consolidation & Parity-First Mapping

> Master Directive §3A deliverable. Grounded in a real route manifest extracted from
> `HyperNexus/apps/web/src/app` (`@hypernexus/web` v1.0.116, Next.js 16.2.6, React 19.2.3),
> not from guesswork.

---

## 1. The measured problem

| Metric | Value |
|---|---|
| Total UI routes (`page.tsx`) | **103** |
| Routes under `/dashboard/` | **87** |
| MCP sub-pages alone | **21** |
| Distinct top-level dashboard sections | 60 singletons + 1 cluster of 21 |

A customer-facing control plane exposing **87 separate dashboard pages** is not a feature
set, it is an unbounded information architecture. This is exactly what §3A calls
"fragmented dashboard views" — and it is why the 26 duplicate browser tabs on the identical
`/dashboard` route are not user error. Users cannot find the page they want, so they keep
several open.

## 2. Semantic clusters (from route names)

| Cluster | Count | Routes |
|---|---|---|
| **MCP / tooling** | 21 | `mcp` + `agent`, `ai-tools`, `always-on`, `api-keys`, `audit`, `catalog`, `docs`, `endpoints`, `inspector`, `namespaces`, `nexus`, `observability`, `policies`, `registry`, `scripts`, `search`, `settings`, `system`, `tool-sets`, `tools` |
| **Observability / health** | 8 | `observability`, `metrics`, `logs-metrics`, `pulse`, `health`, `health/connectivity`, `runtime`, `events` |
| **Memory** | 4 | `memory`, `memory-analytics`, `memory-search`, `memory/hydration` |
| **Session** | 4 | `session`, `sessions/import`, `session-observatory`, `session-replay` |
| **Cloud / orchestration** | 7 | `cloud-dev`, `cloud-orchestrator`, `director`, `council`, `squads`, `swarm`, `workflows` |
| **Experimental / advanced** | 9 | `healer`, `deerflow`, `tool-karma`, `chronicle`, `evolution`, `workshop`, `brain`, `reader`, `research` |
| **Account / admin / billing** | 8 | `account`, `api-keys`, `billing`, `commercial`, `security`, `settings`, `operator-apis`, `license`-adjacent |
| **Knowledge / content** | 6 | `knowledge`, `library`, `prompts`, `plans`, `manual`, `code`, `code/sandbox` |
| **Integrations / market** | 5 | `integrations`, `marketplace`, `outreach`, `imports`, `submodules` |
| **Harness / runtime** | 5 | `cli-harnesses`, `tests`, `mesh`, `browser`, `browser-extension`, `claude-chrome` |
| **Root** | 1 | `/dashboard` itself |

**Overlap is the real defect.** Eight pages report on the same operational reality
(`observability` / `metrics` / `logs-metrics` / `pulse` / `health` / `health/connectivity` /
`runtime` / `events`). Four pages search and inspect the same memory store. Four pages show
session history. That is not depth, it is four competing answers to one question.

## 3. Parity-first mapping

The competitor research (`COMPETITOR_SHORTLIST.md` §3) establishes the expected shape for an
agent-ops console: **Langfuse's** nested trace tree with cost beside behaviour, plus **Dify's**
usage/billing model, plus the **MCP-servers block** conventions for tool management. That is
roughly **six to eight panels**, not eighty-seven.

| `standard` view (parity) | Backed by these existing pages | Reference |
|---|---|---|
| Overview / health | `health`, `health/connectivity`, `runtime`, `pulse`, `metrics` | Dify analysis dashboard |
| Traces & runs | `observability`, `logs-metrics`, `events`, `session-replay` | Langfuse nested trace tree |
| Sessions / threads | `session`, `sessions/import`, `session-observatory` | Langfuse sessions |
| Cost & billing | `billing`, `commercial`, `account` | Dify token/cost model |
| Tools & MCP servers | all 21 `mcp/*` | Arc UI / MCP-Manager block |
| Memory & knowledge | `memory`, `memory-analytics`, `memory-search`, `memory/hydration`, `knowledge`, `library` | — |
| Settings & keys | `settings`, `api-keys`, `security`, `operator-apis` | Move Music / ToneGrid admin |
| Alerts / outreach | `outreach`, `plans`, `workflows` | Langfuse Pulse + alerting |

| `advanced` view (ours, preserved) | Content |
|---|---|
| Everything experimental | `healer`, `deerflow`, `tool-karma`, `chronicle`, `evolution`, `workshop`, `brain`, `reader`, `research` |
| Power orchestration | `director`, `council`, `squads`, `swarm`, `cloud-orchestrator`, `cloud-dev` |
| Deep MCP surfaces | the remaining `mcp/*` detail pages (as drawers inside the consolidated panel) |
| Harness internals | `cli-harnesses`, `mesh`, `submodules`, `tests`, `browser-extension`, `claude-chrome` |

**Nothing is deleted.** Per the parity-layer architecture (R2), every one of the 87 pages
remains built, tested and reachable. The `standard` view is a consolidated presentation over
them; the `advanced` view is the existing surface unchanged.

## 4. Ordering principle (§3A)

Within the `standard` view, rank strictly by **frequency of use × task criticality**:

1. **Primary focal zone** — Overview/health, Traces, Tools (the three things an operator opens most).
2. **Secondary zone** — Sessions, Cost, Memory.
3. **Tertiary drawer** — Settings, keys, security, admin.
4. **Advanced drawer** — all experimental and orchestration surfaces.

This ordering is *declared as data* per element (parity-layer architecture §7), so it can be
re-ranked on measured activation frequency rather than by taste — which is the §3A "order
strictly by frequency of use" requirement made testable.

## 5. Zero-ambiguity affordances (§3A)

Applies to the consolidated panels and is worth stating as a rule for the implementation pass:

- No dead links or silent no-ops. Every control executes truthfully.
- Action labels name the object and the verb (`Export CSV`, not `Process`).
- Every icon button carries a tooltip.
- Disabled states explain **why** and **how to enable**, never just grey out.
- Advanced toggles state what they unlock.

## 6. Immediate next steps

1. Extract nav/sidebar source to confirm which of the 87 are actually linked from the shell
   versus orphaned — an orphaned route is a hidden gap (§1.4).
2. Build the consolidated `standard` shell as a presentation over the existing pages
   (parity-layer architecture §5 render pipeline).
3. Wire `standard` / `advanced` toggle behind the presentation resolver.
4. Re-run `tools/cdp_audit.py` against both modes and diff the matrices.