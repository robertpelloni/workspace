# Parity Layer — Planning & Task Breakdown

> Phasing for the work in `../design/PARITY_LAYER_ARCHITECTURE.md`.
> **Nothing below starts until the competitor shortlist is signed off.**

---

## Dependency gate

```mermaid
flowchart TD
    A["Shortlist sign-off<br/>COMPETITOR_SHORTLIST.md"] --> B["Legal read<br/>trade dress & copyright"]
    A --> C["Phase 1 — Foundations"]
    B --> D["Phase 3 — Public launch"]
    C --> E["Phase 2 — Parity surfaces"]
    E --> F["Phase 4 — Design lab & ratchet"]
    F --> D
```

Two hard gates: **sign-off before Phase 1**, **legal read before anything ships publicly**. Phase 1–2 are internal and can proceed under the safe-equivalent rules once sign-off lands.

---

## Phase 0 — Decisions still needed from you

| # | Decision | Recommendation |
|---|---|---|
| 1 | Confirm the four competitor pairings | See shortlist §4 |
| 2 | Accept safe-equivalents (avatar fills photo slot, fuzzy location fills distance slot) | Accept — they protect the product's core promise |
| 3 | Where does the switch live? Per-user setting, per-tenant, demo-only, or public | **Start demo-only**, widen later. Lowest risk, still proves the claim |
| 4 | Mobile delivery order | Wrapper first, native later |
| 5 | Does HyperNexus dashboard parity cover only customer-visible surfaces? | Yes |
| 6 | Legal read commissioned | Before Phase 3 |
| 7 | Which product leads? | Recommend **FWBer** — clearest references, strongest parity story, live product |

---

## Phase 1 — Foundations (no visible change)

**Goal:** the registry, the dispositions, and the switch — without altering any shipped UI.

| # | Task | Done when |
|---|---|---|
| 1.1 | Define the element registry schema (surface, element, meaning, purpose, disposition, per-variant rank + anatomy + behaviour, theme binding, mobile parity) | Schema committed and documented |
| 1.2 | Implement the capability disposition enum and enforce it in the merge path | CI fails on a capability without a disposition |
| 1.3 | Build the presentation resolver (presentation × variant → element set + order) | Unit tests pass; no UI wired yet |
| 1.4 | Build the theme/brand resolver as an orthogonal axis | Theme change alters no structure |
| 1.5 | Implement the switch (per decision 3) | Toggling changes presentation only |
| 1.6 | Classify existing capabilities in the lead product with dispositions | Full inventory classified; `restricted` set agreed |
| 1.7 | Wire the flip test | CI: presentation change touches only declared elements |
| 1.8 | Wire the white-label leak test | CI: no vendor branding in parity under any tenant |

## Phase 2 — Parity surfaces on the lead product

**Goal:** parity mode is real and demonstrable on every customer-facing surface.

| # | Task | Done when |
|---|---|---|
| 2.1 | Full element-by-element audit of each confirmed reference (meaning, purpose, appearance, description, function) | Registry populated per surface |
| 2.2 | Capture dated reference screenshots as regression contracts | Contracts stored with capture dates |
| 2.3 | Implement the `parity` variant surface by surface | Element inventory + order matches contract |
| 2.4 | Implement safe-equivalents where required | Recorded in registry, behaviour tests pass |
| 2.5 | Confirm `enhanced-only` suppression across all parity renders | No leaks |
| 2.6 | Element inventory + order diff in CI | Divergence fails the build |
| 2.7 | Visual regression against reference captures | Drift raises issues |
| 2.8 | Accessibility verification on parity renders (status as icon + word, meters with value text, focus trapping, keyboard paths) | A11y checks pass |

## Phase 3 — White-label + mobile

| # | Task | Done when |
|---|---|---|
| 3.1 | Theme token completeness per shortlist §2b | Full market-standard surface set themed |
| 3.2 | Branded login/signup layouts (centred, left-hero, right-hero) | Layouts selectable per tenant |
| 3.3 | Branded email, statements, PDFs with SPF/DKIM/DMARC | No vendor branding in any artefact |
| 3.4 | Per-tenant SEO/OG/site-verification metadata | Configurable per portal |
| 3.5 | Multi-language | Target the market benchmark |
| 3.6 | Mobile wrapper parity (same renderer + shell chrome matching reference nav model) | Parity by construction, verified |
| 3.7 | Native element contract + parity verification | Surfaces can move wrapper → native without losing parity |
| 3.8 | **Legal read completed and acted on** | Gate cleared for Phase 4 |

## Phase 4 — Design lab, efficiency ratchet, and the second product

| # | Task | Done when |
|---|---|---|
| 4.1 | Instrument surfaces (activation frequency, time-to-first-action, completion, mis-tap/undo, a11y completion) | Data flowing |
| 4.2 | Rank-correlation analysis: declared order vs measured order | Report produced |
| 4.3 | Re-order variants on evidence | Measurable improvement |
| 4.4 | Add an ordering-experiment variant (same capabilities, different prioritisation) | Third variant live without architectural change — validates R9 |
| 4.5 | Reference drift register + review cadence | Per-reference versions and review dates tracked |
| 4.6 | Extend the layer to the second and third product | R19 demonstrated across Next.js, WordPress theme, and dashboard |
| 4.7 | Publish the competitive claim as a reproducible demo | Flipping the switch in front of a customer works end to end |

---

## Suggested sequencing note

Phase 2.1 (the element-by-element audit) is the biggest single body of work and is pure research. It can run ahead of 1.1–1.8 in parallel, since it populates the registry rather than depending on the machinery. If you want momentum early, start there.

---

## Effort shape (indicative, not a commitment)

- Phase 1 is small and mostly plumbing + classification.
- Phase 2 is the large one — the audit plus per-surface parity work times the number of surfaces.
- Phase 3 is broad but shallow: a long checklist of well-understood white-label items.
- Phase 4 is open-ended by design; it is the part that never stops.

I'm not giving hour estimates — I'd rather size each task once Phase 1.1 pins the registry schema and we can count actual surfaces per product.
