# Parity Layer — System Architecture

> Cross-product customer-facing presentation layer for **FWBer**, **UnitedBeats**, and **HyperNexus**.
> Status: **design proposal, not yet approved.** No product code until sign-off.

---

## 1. Thesis

Every customer-facing surface in the family renders in one of two presentations:

| Presentation | Default? | What it shows |
|---|---|---|
| **Parity** | ✅ yes | Exactly what the named competing product shows, in the same order, with the same affordances and the same function. Nothing missing, nothing extra. |
| **Enhanced** | opt-in | Parity **plus** everything we do better and everything unique to us. |

Both presentations are live, first-class, and continuously developed. Neither is a demo.

This gives us four things at once:

1. **A demonstrable claim.** "We can do everything they do" stops being marketing copy and becomes a switch anyone can flip in front of a customer, an investor, or a reviewer.
2. **A design laboratory.** Building the same element in two idioms forces us to learn which ordering, emphasis, and grouping is actually most intuitive — and gives us a safe, reversible way to run layout experiments.
3. **An organizing principle for evolution.** New work lands in a defined lane with a defined disposition, instead of accreting into an ever-fatter default UI.
4. **An efficiency ratchet.** Ordering and prioritization become measurable and comparable, so layout converges on what users actually reach for first.

### The single most important rule

> **No capability is ever deleted or unwritten to achieve parity. It is only ever *hidden*.**

Hidden means: absent from the default render, present in the codebase, covered by tests, reachable through the switch, and carried forward into every future iteration. The enhanced lane is the product's real roadmap. Parity is a *view* of it.

---

## 2. Product surface inventory

What the layer sits over. This is the scope the spec has to cover.

### 2.1 FWBer — privacy-first social & dating

`~/workspace/fwber` — live at `fwber.online` / `fwber.me`. Next.js 16 frontend (`fwber-frontend`), Express 5 + Prisma backend (`fwber-backend-ts`, `:4003`), Rust H3 spatial sidecar (`fwber-geo`, `:8081`).

Customer-facing surfaces:
- **Web client** — discovery, matching, messaging, chatrooms, boards, profile, wallet, safety.
- **Mobile app** — to be delivered either as a wrapper over the web client **or** with native controls. The spec covers both.
- **White-labelled branded pages** — same product presented under an operator's brand.

Distinctive capabilities that must survive hiding (they are the product's reason to exist): AI avatar mode until reveal, fuzzy/proximity location instead of exact GPS, value-based compatibility matching, ghost mode, ZK proximity proofs, geo-spoof detection.

### 2.2 UnitedBeats — music collective + white-label

`~/workspace/unitedbeats`, `unitedbeats_site`, `unitedbeats_hypernexus_gtm`. Live across `unitedbeats.org` (primary, Cloudflare), `.net`, `.site`. Sub-properties: `dance`, `hyperbeat`, `masterbeat`, `unitedcore`, `dashboard`, `websites`, plus a `wordpress-theme`.

Customer-facing surfaces:
- **Web portal** — the celestial/visual single-page experience and Operations Hub.
- **Creator/listener surfaces** — `hyperbeat`, `masterbeat`, `dance`.
- **White-labelled branded pages** — this is the primary surface here. It already has multi-domain mirroring and a WordPress theme, so brand-token propagation is an existing concern, not a new one.

### 2.3 HyperNexus — AI control plane

`~/workspace/HyperNexus`. Go kernel on `:7778`, dashboard (`hypernexus-dashboard`), web client.

Customer-facing surfaces:
- **Dashboard / web client** — memory, tool catalog, sessions, knowledge graph, billing, observability, harness management.

Note on scope: much of HyperNexus is operator/developer-facing rather than consumer-facing. Parity pressure applies most to the **account, billing, onboarding, and shared-navigation** surfaces — the parts a paying customer or a white-label tenant sees. We should not force parity onto an internal debug console. This distinction is carried in the element registry (§6).

---

## 3. Vocabulary

These six words carry the whole design. Keep them precise.

| Term | Definition |
|---|---|
| **Surface** | A customer-facing screen or page class. e.g. `discovery`, `profile-detail`, `match-list`, `chat`, `paywall`, `safety-centre`. |
| **Element** | A single rendered unit within a surface with a *meaning and a purpose* — not a DOM node. e.g. "the pass action on a discovery card", "the distance readout on a profile". |
| **Reference** | A named competing product used as the parity target for one or more surfaces. |
| **Presentation** | `parity` \| `enhanced`. The global mode. |
| **Variant** | A complete structural interpretation of a surface. Ship 2: `parity` (matching the reference) and `ours` (our best). The architecture supports N. |
| **Capability** | A piece of product behaviour behind the UI. Each has a **parity disposition** (§6). |

Two words that are deliberately **not** in the vocabulary:

- **Theme** is *not* variant. Theme is the white-label axis (colour, type, logo, voice). It composes with everything and changes no structure. Conflating the two is the classic way this kind of system rots.
- **Flag** is not presentation. Flags gate *whether a capability exists*. Presentation decides *how it is arranged*.

---

## 4. The three-axis model

The renderer resolves every element against three orthogonal axes.

```mermaid
flowchart LR
    subgraph AXES["Three orthogonal axes"]
        P["Presentation<br/>parity | enhanced"]
        V["Variant<br/>parity | ours | ref-N…"]
        T["Theme / Brand<br/>white-label token set"]
    end

    P --> R[("Resolved<br/>Element")]
    V --> R
    T --> R

    R --> WEB["Web client"]
    R --> MW["Mobile wrapper"]
    R --> MN["Mobile native"]
    R --> WL["White-label pages"]
```

**Resolution rule:** structure comes from `Presentation × Variant`; appearance comes from `Theme`. Theme never touches structure. Variant never touches brand.

| Axis | Controls | Changes structure? | Changes appearance? |
|---|---|---|---|
| Presentation | what exists in the default render | ✅ | — |
| Variant | how elements are ordered, grouped, and emphasised | ✅ | — |
| Theme | colour, type, logo, radius, copy voice, email/brand surfaces | — | ✅ |

Why this split matters for white-labelling: an operator's brand must be able to sit on **either** presentation without ever pulling our branding through. And our own enhanced features must be hideable without the brand layer knowing anything about it.

---

## 5. Render pipeline

```mermaid
flowchart TD
    A[Request for Surface S] --> B[Resolve Theme<br/>from tenant / brand / default]
    B --> C[Resolve Presentation<br/>parity unless explicitly enhanced]
    C --> D{Capability filter}
    D -->|"disposition: parity-core"| E[Always render]
    D -->|"parity-extended"| F{Presentation?}
    F -->|parity| G[Render reference-shaped version]
    F -->|enhanced| H[Render our version]
    D -->|"enhanced-only"| I{Presentation?}
    I -->|parity| J["Suppress (still built, still tested)"]
    I -->|enhanced| K[Render]
    D -->|"restricted"| L["Always render — never suppressible"]
    E --> M[Order & rank by Variant]
    G --> M
    H --> M
    K --> M
    L --> M
    M --> N[Apply Theme tokens]
    N --> O[Render on surface<br/>web / wrapper / native / white-label]
```

The critical branch is the **restricted** path at the bottom. It exists so that parity can never be used to strip something that must always be present.

---

## 6. Capability model — the parity disposition

**Every capability declares its disposition at definition time.** This is the rule that keeps the whole system honest, and the one most likely to be skipped under deadline pressure. CI must block a capability from landing without one.

| Disposition | Meaning | In parity | In enhanced |
|---|---|---|---|
| `parity-core` | The reference has it; we have an equivalent | Rendered, matching the reference's shape and function | Rendered, our shape |
| `parity-extended` | The reference has it; **we do it better** | Rendered in the **reference's** form (diminished on purpose) | Rendered in our superior form |
| `enhanced-only` | Unique to us | **Hidden** | Rendered |
| `restricted` | Safety / consent / legal / accessibility | **Always rendered** | **Always rendered** |

### 6.1 `restricted` is non-negotiable

Parity is a marketing and design instrument. It is never a reason to make the product less safe than the reference. These are `restricted` by default across all products:

- Block, report, and abuse escalation
- Consent and permission controls, including identity/reveal consent
- Data export and deletion (GDPR/CCPA)
- Accessibility affordances and any assistive-technology affordance
- Age verification and minor-safety controls
- Payment disclosure and cancellation
- White-label tenant's own legal links and terms

Two practical consequences:

1. If a reference product **lacks** a restricted control that we have, we render ours in parity mode anyway. Parity means "we can do what they do", not "we will do what they omit".
2. If a reference product has a control we consider unsafe (an exact-location readout, an unmoderated DM), we do **not** reproduce it in parity. We reproduce its *slot and purpose* with our safe behaviour. This is called a **safe-equivalent** and is recorded in the element registry with a note.

The Gummble 2026 dating-app guidance states the same constraint directly: layout should make the next action obvious "without hiding identity, reporting, or consent controls". We adopt that as a hard floor.

### 6.2 Worked example — FWBer discovery card

| Element | Reference (Tinder-shaped) | Parity render | Enhanced render | Disposition |
|---|---|---|---|---|
| Main photo | Full-bleed photo card | AI avatar, full-bleed, same crop and chrome | AI avatar with reveal control | `parity-core` (safe-equivalent: we never show a real photo pre-reveal) |
| Name + age | Overlay, bottom-left, dark fade | Identical position and treatment | Same | `parity-core` |
| Distance | "3 km away" text | "Nearby" / fuzzy band | Fuzzy band + ZK proximity proof badge | `parity-extended` |
| Action bar | Rewind / Nope / Super Like / Like / Boost | Identical five-button bar, same order, same glyphs' *roles* | Same bar + our extra actions in the overflow | `parity-core` |
| Undo (rewind) | Premium-gated | Premium-gated, same gate copy | Same | `parity-core` |
| Boost | Premium-gated | Same | Same | `parity-core` |
| Compatibility score | *absent in reference* | **Hidden** | Prominent | `enhanced-only` |
| Geo-spoof trust signal | *absent in reference* | **Hidden** | Shown on profile detail | `enhanced-only` |
| Block / report | Present in Safety Toolkit | Present, at least as reachable | Same or better | `restricted` |

Note the discipline in row 1: our AI-avatar privacy model is the product's core differentiator, but the *slot* is the reference's photo slot. Parity mode shows the reference's layout with our safe behaviour filling it. That is what "same ability and equivalent appearance and functionality" has to mean when the competitor's version would violate our own privacy promise.

---

## 7. Variant system — the design lab

Ship exactly **two** variants now, per the decision:

```mermaid
flowchart TD
    V["Variant registry"]
    V --> P["<b>parity</b><br/>Reference-shaped<br/>Same elements, same order,<br/>same prominence, same function"]
    V --> O["<b>ours</b><br/>Our best ordering & emphasis<br/>All capabilities visible"]
    V -.->|future| X["ref-hinge<br/>ref-bumble<br/>ref-soundcloud<br/>…"]
```

Each variant carries a **layout rank** per element — a declared order of prominence. That rank is data, not hard-coded DOM order, which is what makes the lab possible.

```yaml
# element registry entry (illustrative)

surface: discovery
element: action_bar
meaning: "The set of decisions a user can make about the current profile."
purpose: "Make the next action obvious without leaving the card."
disposition: parity-core
variants:
  parity:
    rank: 1
    anatomy: [rewind, pass, super_like, like, boost]
    behavior: "binary decision per card, tap alternatives to swipe"
  ours:
    rank: 1
    anatomy: [rewind, pass, super_like, like, boost, overflow]
    behavior: "binary decision per card + discoverable extras"
theme_binding: "radius, glyph weight, accent colour only"
mobile_parity:
  wrapper: "inherits by construction"
  native: "contract-verified (§9)"
```

### Why two now and N later

Two variants prove the mechanism and the claim at a cost we can actually maintain. The registry is designed so a third variant is a *data addition plus one more render shape*, not an architectural change. The genuinely valuable third variant is not "another competitor" but **an ordering experiment**: same capability set, different prioritisation — which is exactly how §10 gets validated.

---

## 8. White-label propagation

```mermaid
flowchart LR
    subgraph Tenant resolution
        H["Host / domain<br/>unitedbeats.org | operator.com"]
        AC["Account or org"]
        DF["Default"]
        H --> RES[("Theme resolution")]
        AC --> RES
        DF --> RES
    end

    RES --> TK["Theme token set<br/>logo · colour · type · radius<br/>voice · email · legal · favicon"]
    TK --> W1["Web client"]
    TK --> W2["White-label pages"]
    TK --> W3["Emails & notifications"]
    TK --> W4["Statements & PDFs"]
    TK --> W5["Login / signup"]
```

Requirements derived from how the white-label market actually works (ToneGrid, Revelator, Move Music, Dharell, Labelcamp — see the shortlist doc):

| Requirement | Why |
|---|---|
| Custom domain + auto-SSL | Every competitor offers it; it is table stakes, not a feature |
| Logo, colour, typography, favicon | Same |
| Branded login / signup layouts (centred, left-hero, right-hero) | Move/Dharell expose layout choice; parity needs it |
| Branded transactional email with SPF/DKIM/DMARC | Customers see the operator's name in their inbox |
| Branded statements / invoices / royalty PDFs | Same |
| Custom legal & policy links | Also a `restricted` element — must always render |
| Multi-language | 19 languages is the market benchmark |
| Per-tenant feature toggles | Directly expressible as the capability matrix — **our architecture already gives competitors' best feature for free** |
| No vendor branding anywhere in parity | The whole promise is "zero trace of us" |
| SEO/OG/verification per tenant | WBBT exposes title/description/social-image/site-verification per portal |

That second-to-last row deserves emphasis: **per-tenant feature toggling is a feature our capability matrix produces as a side effect.** We get the white-label market's most-requested capability out of the same mechanism that gives us parity. That is an example of the "improved beyond our competition or unique to us" bucket — we build it, and in parity mode we present it the way the reference presents its own feature toggles.

---

## 9. Mobile: wrapper and native

The user requirement covers mobile "whether a wrapper over the web client or using native controls." These have different parity mechanics and both are specified.

```mermaid
flowchart TD
    subgraph "Wrapper path"
        W1["Web client (same render pipeline)"] --> W2["Native shell<br/>navigation, gestures, safe areas"]
        W2 --> W3["Parity by construction<br/>identical DOM = identical UI"]
    end
    subgraph "Native path"
        N1["Shared element registry<br/>+ parity contract"] --> N2["Native components"]
        N2 --> N3["Parity by verification<br/>visual + behavioural contract tests"]
    end
    W1 -.->|"registry is the shared source"| N1
```

- **Wrapper**: parity is free. It is the same renderer. The shell only owns platform chrome (tab bar, gestures, safe areas, back behaviour, push notifications). Parity work is limited to matching the *reference mobile app's* navigation model in the shell.
- **Native**: parity is a **contract**, not shared code. The element registry specifies, per element: inventory, order, prominence, gesture model, and function. Native implementations are verified against that contract with visual regression and behavioural tests.

Deliberate consequence: we can ship the wrapper first and gain parity immediately, then move surfaces to native incrementally **without ever losing parity**, because the contract is stable across both. That sequencing is worth stating explicitly to stakeholders.

---

## 10. Efficiency: ordering, prioritisation, and the ratchet

The stated end goal is *maximise efficiency by ordering layout in sensible, rational, intuitive ways and prioritising the most important or most-used elements*. That needs measurement or it is just taste.

**Instrumentation per surface:**
- Time-to-first-meaningful-action
- Element activation frequency (rank correlation against declared `rank`)
- Task completion rate and abandonment point
- Mis-tap / undo rate (a strong signal of poor placement)
- Accessibility task completion

**The ratchet:**
1. Declare a `rank` order in each variant.
2. Measure actual activation order.
3. Compute rank correlation between declared and actual.
4. Re-order the variant that underperforms; keep both variants live.
5. Because two variants of the same surface run side by side over the same data, the comparison is controlled — which is precisely the "learn from one another by implementing the same elements in multiple ways" outcome.

Nothing here requires user-visible A/B infrastructure in v1. The two variants are enough to generate the signal internally.

---

## 11. Governance — keeping parity from rotting

Parity decays silently. The enhanced lane moves fast and the parity lane becomes a stale port. These controls exist to stop that.

**1. Disposition is mandatory.** A capability cannot merge without a declared disposition. The registry entry is required, not optional.

**2. Parity diff in CI.** For each surface, CI compares the parity render's element inventory and order against the recorded reference contract and fails on divergence. Structural, not pixel-only.

**3. Visual regression against reference captures.** Screenshots of the reference product are stored as contracts (with the capture date, since competitors change). Parity renders are compared. Drift opens an issue rather than silently passing.

**4. The flip test.** Automated: toggle presentation on every surface and assert that (a) enhanced-only elements appear/disappear as declared, (b) `restricted` elements never change, (c) no layout shift breaks the parity frame in parity mode.

**5. White-label leak test.** In parity mode under any tenant, assert our brand never appears — in UI, emails, PDFs, or metadata.

**6. Reference drift register.** Competitors ship. Every reference has a recorded version and a review cadence. A changed reference is a scheduled work item, not a surprise.

**7. No orphaned enhancement.** An enhanced-only feature may not ship without either (a) a parity disposition of `enhanced-only` and confirmed suppression in parity, or (b) a deliberate decision to make it `restricted`. Silent extras break the claim.

---

## 12. Risks and open questions

| # | Risk / question | Notes |
|---|---|---|
| 1 | **Parity is legally sensitive.** "Visually identical" to a competitor raises trade-dress and copyright questions. | This is the biggest real risk in the request and I want it on the table early. Parity of *layout order and function* is far safer than parity of *visual identity*. We must not copy logos, icon artwork, typefaces, colour systems, or copy. Parity should mean "same elements, same positions, same behaviours" — not "same pixels". See §6.1's safe-equivalent concept. I'd want a legal read before anything ships publicly. |
| 2 | Reference products change without notice. | Covered by §11.6, but it is ongoing maintenance cost, not a one-time build. |
| 3 | Two lanes double the surface area of any new feature. | Mitigated by the mandatory disposition (§11.1) and by keeping `ours` the single real implementation wherever possible — parity is a *shape*, not a fork. |
| 4 | Which reference per surface? | Open — this is what the shortlist doc is for. |
| 5 | Does HyperNexus dashboard need parity at all, or only its account/billing/tenant surfaces? | Open. My recommendation: only the customer-visible subset (§2.3). |
| 6 | Mobile delivery order — wrapper first or native first? | Recommendation in §9: wrapper first, native later, contract stable across both. |
| 7 | Where does the switch live, and who can flip it? | Needs a decision: per-user setting, per-tenant, demo-only, or public. Affects whether parity is a sales tool or a user-facing mode. |

---

## 13. What this does *not* prescribe

To be explicit about boundaries:

- No framework or component-library choice is made here. The registry is platform-agnostic; it can be realised in Next.js (FWBer), a WordPress theme (UnitedBeats), and the HyperNexus dashboard independently from one shared spec.
- No decision is made about whether the mobile app is wrapper or native first (recommendation given, decision open).
- No competitor is locked in. The shortlist is a separate, sign-off-gated deliverable.
- No product code is written.

---

## 14. Related documents

- `../requirements/PARITY_LAYER_REQUIREMENTS.md` — problem statement and requirements
- `COMPETITOR_SHORTLIST.md` — researched parity targets, **awaiting your sign-off**
- `../planning/PARITY_LAYER_PLAN.md` — task breakdown and phasing
